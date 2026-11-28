"""Run the complete Market Basket Analysis pipeline end-to-end."""

from __future__ import annotations

import importlib
import json


def main() -> None:
    """Execute cleaning, MBA rules, SQL parity validation, and artifact generation."""
    clean_mod = importlib.import_module("01_clean_and_prepare")
    rules_mod = importlib.import_module("02_association_rules")
    val_mod = importlib.import_module("03_validate_sql_vs_python")
    art_mod = importlib.import_module("04_generate_artifacts")

    clean_log = clean_mod.build_star_schema()
    kpis = rules_mod.compute_association_rules()
    validation = val_mod.validate_sql_vs_python()
    art_mod.draw_star_schema()
    art_mod.build_notebook()

    print("=== PIPELINE COMPLETE ===")
    print(json.dumps({"cleaning": clean_log, "validation": validation, "top_lift_pair": kpis["highest_lift_pair"], "top_lift": kpis["highest_lift_value"]}, indent=2))


if __name__ == "__main__":
    main()
