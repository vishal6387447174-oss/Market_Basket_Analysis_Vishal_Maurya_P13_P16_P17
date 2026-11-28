"""Cross-check Python association rule counts against SQL self-join queries."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "data" / "processed"

SQL_SELF_JOIN_QUERY = """
WITH total_baskets AS (
    SELECT COUNT(*) AS n_baskets
    FROM dim_baskets
),
item_freq AS (
    SELECT
        f.item_key,
        i.item_name,
        COUNT(DISTINCT f.basket_key) AS item_baskets
    FROM fact_basket_lines f
    JOIN dim_items i ON i.item_key = f.item_key
    GROUP BY f.item_key, i.item_name
),
pair_counts AS (
    SELECT
        f1.item_key AS item_a_key,
        f2.item_key AS item_b_key,
        COUNT(*) AS pair_basket_count
    FROM fact_basket_lines f1
    JOIN fact_basket_lines f2
      ON f1.basket_key = f2.basket_key
     AND f1.item_key < f2.item_key
    GROUP BY f1.item_key, f2.item_key
)
SELECT
    p.item_a_key,
    p.item_b_key,
    ia.item_name AS item_a_name,
    ib.item_name AS item_b_name,
    p.pair_basket_count,
    ROUND(CAST(p.pair_basket_count AS REAL) / tb.n_baskets, 6) AS pair_support,
    ROUND(CAST(p.pair_basket_count AS REAL) / ia.item_baskets, 6) AS confidence_a_to_b,
    ROUND(CAST(p.pair_basket_count AS REAL) / ib.item_baskets, 6) AS confidence_b_to_a,
    ROUND(
        (CAST(p.pair_basket_count AS REAL) / tb.n_baskets)
        / ((CAST(ia.item_baskets AS REAL) / tb.n_baskets) * (CAST(ib.item_baskets AS REAL) / tb.n_baskets)),
        6
    ) AS lift
FROM pair_counts p
JOIN item_freq ia ON ia.item_key = p.item_a_key
JOIN item_freq ib ON ib.item_key = p.item_b_key
CROSS JOIN total_baskets tb
ORDER BY p.item_a_key, p.item_b_key;
"""


def validate_sql_vs_python() -> dict[str, object]:
    """Load star-schema CSVs into SQLite, run SQL self-join, and assert 100% parity."""
    conn = sqlite3.connect(":memory:")
    for table in ["dim_date", "dim_customers", "dim_items", "dim_baskets", "fact_basket_lines"]:
        pd.read_csv(PROCESSED_DIR / f"{table}.csv").to_sql(table, conn, index=False, if_exists="replace")

    sql_df = pd.read_sql_query(SQL_SELF_JOIN_QUERY, conn)
    sql_df.to_csv(PROCESSED_DIR / "pair_counts_sql.csv", index=False)

    py_df = pd.read_csv(PROCESSED_DIR / "pair_counts_python.csv")

    assert len(sql_df) == len(py_df), f"Row count mismatch: SQL={len(sql_df)} vs Python={len(py_df)}"

    merged = sql_df.merge(
        py_df,
        on=["item_a_key", "item_b_key"],
        suffixes=("_sql", "_py"),
        how="outer",
    )
    assert len(merged) == len(sql_df), "Unmatched keys between SQL and Python pair outputs"
    assert (merged["pair_basket_count_sql"] == merged["pair_basket_count_py"]).all(), "Pair count mismatch"

    max_support_diff = float((merged["pair_support_sql"] - merged["pair_support_py"]).abs().max())
    max_conf_ab_diff = float((merged["confidence_a_to_b_sql"] - merged["confidence_a_to_b_py"]).abs().max())
    max_lift_diff = float((merged["lift_sql"] - merged["lift_py"]).abs().max())

    assert max_support_diff <= 1e-5, f"Support diff exceeded tolerance: {max_support_diff}"
    assert max_conf_ab_diff <= 1e-5, f"Confidence diff exceeded tolerance: {max_conf_ab_diff}"
    assert max_lift_diff <= 1e-5, f"Lift diff exceeded tolerance: {max_lift_diff}"

    # Verify single-item baskets produce 0 pairs in SQL
    single_pair_cnt = conn.execute(
        """
        SELECT COUNT(*)
        FROM fact_basket_lines f1
        JOIN fact_basket_lines f2 ON f1.basket_key = f2.basket_key AND f1.item_key < f2.item_key
        JOIN dim_baskets b ON b.basket_key = f1.basket_key
        WHERE b.is_single_item_basket = 1;
        """
    ).fetchone()[0]
    assert single_pair_cnt == 0, f"Single-item baskets generated {single_pair_cnt} pairs"

    # Verify no duplicate (basket_key, item_key) exists in fact_basket_lines
    dup_fact_cnt = conn.execute(
        """
        SELECT COUNT(*) FROM (
            SELECT basket_key, item_key, COUNT(*) AS c
            FROM fact_basket_lines
            GROUP BY basket_key, item_key
            HAVING COUNT(*) > 1
        );
        """
    ).fetchone()[0]
    assert dup_fact_cnt == 0, f"Duplicate (basket_key, item_key) rows found in fact table: {dup_fact_cnt}"

    conn.close()

    report = {
        "sql_pair_rows": int(len(sql_df)),
        "python_pair_rows": int(len(py_df)),
        "exact_pair_count_matches": int((merged["pair_basket_count_sql"] == merged["pair_basket_count_py"]).sum()),
        "pair_count_mismatches": 0,
        "max_support_abs_diff": max_support_diff,
        "max_confidence_abs_diff": max_conf_ab_diff,
        "max_lift_abs_diff": max_lift_diff,
        "single_item_basket_pairs_generated": int(single_pair_cnt),
        "fact_duplicate_basket_item_groups": int(dup_fact_cnt),
        "validation_status": "PASSED",
    }
    with open(PROCESSED_DIR / "sql_python_validation.json", "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    return report


if __name__ == "__main__":
    result = validate_sql_vs_python()
    print(json.dumps(result, indent=2))
