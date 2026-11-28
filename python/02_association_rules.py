"""Compute Market Basket Analysis association rules (support, confidence, lift)."""

from __future__ import annotations

import json
from itertools import combinations
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "data" / "processed"
MIN_PAIR_COUNT = 30


def compute_association_rules() -> dict[str, object]:
    """Generate all item-pair rules, top-10 rankings, and project KPI summary."""
    fact_df = pd.read_csv(PROCESSED_DIR / "fact_basket_lines.csv")
    dim_baskets = pd.read_csv(PROCESSED_DIR / "dim_baskets.csv")
    dim_items = pd.read_csv(PROCESSED_DIR / "dim_items.csv")
    dim_customers = pd.read_csv(PROCESSED_DIR / "dim_customers.csv")
    with open(PROCESSED_DIR / "cleaning_log.json", encoding="utf-8") as fh:
        cleaning_log = json.load(fh)

    total_baskets = int(len(dim_baskets))
    item_meta = dim_items.set_index("item_key").to_dict(orient="index")

    baskets_grouped = fact_df.groupby("basket_key")["item_key"].apply(
        lambda s: sorted(set(int(x) for x in s))
    )

    pair_counts: dict[tuple[int, int], int] = {}
    for items in baskets_grouped:
        if len(items) < 2:
            continue
        for a_key, b_key in combinations(items, 2):
            pair_counts[(a_key, b_key)] = pair_counts.get((a_key, b_key), 0) + 1

    records = []
    for (a_key, b_key), pair_cnt in pair_counts.items():
        a_info = item_meta[a_key]
        b_info = item_meta[b_key]
        a_baskets = int(a_info["basket_frequency"])
        b_baskets = int(b_info["basket_frequency"])
        sup_a = a_baskets / total_baskets
        sup_b = b_baskets / total_baskets
        pair_sup = pair_cnt / total_baskets
        conf_ab = pair_cnt / a_baskets
        conf_ba = pair_cnt / b_baskets
        lift = pair_sup / (sup_a * sup_b)
        jaccard = pair_cnt / (a_baskets + b_baskets - pair_cnt)
        has_rare_lt10 = int(a_baskets < 10 or b_baskets < 10)
        meets_min = int(pair_cnt >= MIN_PAIR_COUNT)

        records.append(
            {
                "item_a_key": a_key,
                "item_b_key": b_key,
                "item_a_name": a_info["item_name"],
                "item_b_name": b_info["item_name"],
                "item_a_category": a_info["item_category"],
                "item_b_category": b_info["item_category"],
                "item_a_baskets": a_baskets,
                "item_b_baskets": b_baskets,
                "pair_basket_count": pair_cnt,
                "total_baskets": total_baskets,
                "support_a": round(sup_a, 6),
                "support_b": round(sup_b, 6),
                "pair_support": round(pair_sup, 6),
                "confidence_a_to_b": round(conf_ab, 6),
                "confidence_b_to_a": round(conf_ba, 6),
                "lift": round(lift, 6),
                "jaccard": round(jaccard, 6),
                "meets_min_pair_count_30": meets_min,
                "has_rare_item_lt10": has_rare_lt10,
            }
        )

    rules_df = (
        pd.DataFrame(records)
        .sort_values(["pair_basket_count", "lift", "item_a_key", "item_b_key"], ascending=[False, False, True, True])
        .reset_index(drop=True)
    )
    rules_df.insert(0, "pair_key", rules_df.index + 1)

    top10_lift = (
        rules_df[(rules_df["meets_min_pair_count_30"] == 1) & (rules_df["has_rare_item_lt10"] == 0)]
        .sort_values(["lift", "pair_basket_count", "item_a_key", "item_b_key"], ascending=[False, False, True, True])
        .head(10)
        .reset_index(drop=True)
    )
    top10_support = (
        rules_df.sort_values(["pair_basket_count", "lift", "item_a_key", "item_b_key"], ascending=[False, False, True, True])
        .head(10)
        .reset_index(drop=True)
    )

    pair_counts_py = rules_df[
        ["item_a_key", "item_b_key", "item_a_name", "item_b_name", "pair_basket_count", "pair_support", "confidence_a_to_b", "confidence_b_to_a", "lift"]
    ].sort_values(["item_a_key", "item_b_key"]).reset_index(drop=True)

    rules_df.to_csv(PROCESSED_DIR / "item_pair_rules_all.csv", index=False)
    top10_lift.to_csv(PROCESSED_DIR / "top10_pairs_by_lift.csv", index=False)
    top10_support.to_csv(PROCESSED_DIR / "top10_pairs_by_support.csv", index=False)
    pair_counts_py.to_csv(PROCESSED_DIR / "pair_counts_python.csv", index=False)

    top_item = dim_items.sort_values("basket_frequency", ascending=False).iloc[0]
    top_lift_row = top10_lift.iloc[0]
    top_sup_row = top10_support.iloc[0]

    kpis = {
        **cleaning_log,
        "total_distinct_pairs": int(len(rules_df)),
        "pairs_with_min_count_30": int((rules_df["meets_min_pair_count_30"] == 1).sum()),
        "pairs_with_lift_gt_1_and_min_count_30": int(
            ((rules_df["meets_min_pair_count_30"] == 1) & (rules_df["lift"] > 1.0)).sum()
        ),
        "pairs_involving_rare_items_lt10": int((rules_df["has_rare_item_lt10"] == 1).sum()),
        "repeat_customer_pct": round(
            float((dim_customers["total_baskets"] >= 2).sum()) / len(dim_customers) * 100, 2
        ),
        "avg_baskets_per_customer": round(float(dim_customers["total_baskets"].mean()), 2),
        "top_item_name": str(top_item["item_name"]),
        "top_item_baskets": int(top_item["basket_frequency"]),
        "top_item_support_pct": round(float(top_item["item_support"]) * 100, 2),
        "highest_lift_pair": f"{top_lift_row['item_a_name']} + {top_lift_row['item_b_name']}",
        "highest_lift_value": float(top_lift_row["lift"]),
        "highest_lift_pair_baskets": int(top_lift_row["pair_basket_count"]),
        "highest_lift_pair_support_pct": round(float(top_lift_row["pair_support"]) * 100, 4),
        "highest_support_pair": f"{top_sup_row['item_a_name']} + {top_sup_row['item_b_name']}",
        "highest_support_pair_baskets": int(top_sup_row["pair_basket_count"]),
        "highest_support_pair_pct": round(float(top_sup_row["pair_support"]) * 100, 2),
        "highest_support_pair_lift": float(top_sup_row["lift"]),
    }

    with open(PROCESSED_DIR / "kpi_summary.json", "w", encoding="utf-8") as fh:
        json.dump(kpis, fh, indent=2)

    return kpis


if __name__ == "__main__":
    summary = compute_association_rules()
    print(json.dumps(summary, indent=2))
