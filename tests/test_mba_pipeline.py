"""Automated tests for Market Basket Analysis cleaning, edge cases, and SQL parity."""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"


def test_star_schema_outputs_exist() -> None:
    expected = [
        "fact_basket_lines.csv",
        "dim_baskets.csv",
        "dim_items.csv",
        "dim_customers.csv",
        "dim_date.csv",
        "item_pair_rules_all.csv",
        "top10_pairs_by_lift.csv",
        "top10_pairs_by_support.csv",
        "pair_counts_python.csv",
        "pair_counts_sql.csv",
        "cleaning_log.json",
        "kpi_summary.json",
        "sql_python_validation.json",
    ]
    for name in expected:
        assert (PROCESSED / name).exists(), f"Missing output file: {name}"


def test_edge_cases_and_counts() -> None:
    with open(PROCESSED / "cleaning_log.json", encoding="utf-8") as fh:
        log = json.load(fh)
    assert log["raw_rows"] == 38765
    assert log["duplicate_basket_item_lines_removed"] == 759
    assert log["clean_unique_basket_lines"] == 38006
    assert log["total_baskets"] == 14963
    assert log["single_item_baskets"] == 205
    assert log["rare_items_lt_10_baskets"] == 13

    fact = pd.read_csv(PROCESSED / "fact_basket_lines.csv")
    assert fact.duplicated(subset=["basket_key", "item_key"]).sum() == 0


def test_sql_python_parity() -> None:
    with open(PROCESSED / "sql_python_validation.json", encoding="utf-8") as fh:
        val = json.load(fh)
    assert val["validation_status"] == "PASSED"
    assert val["sql_pair_rows"] == 6260
    assert val["python_pair_rows"] == 6260
    assert val["exact_pair_count_matches"] == 6260
    assert val["pair_count_mismatches"] == 0
    assert val["single_item_basket_pairs_generated"] == 0


def test_top10_pairs_present() -> None:
    top_lift = pd.read_csv(PROCESSED / "top10_pairs_by_lift.csv")
    top_sup = pd.read_csv(PROCESSED / "top10_pairs_by_support.csv")
    assert len(top_lift) == 10
    assert len(top_sup) == 10
    assert top_lift.iloc[0]["item_a_name"] == "curd"
    assert top_lift.iloc[0]["item_b_name"] == "sausage"
    assert top_sup.iloc[0]["item_a_name"] == "other vegetables"
    assert top_sup.iloc[0]["item_b_name"] == "whole milk"
