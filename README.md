# Market Basket Analysis — Retail Grocery Transactions

## 1. Project Problem
Retail and grocery teams need to identify which products customers consistently purchase together in the same shopping trip rather than relying solely on raw item popularity. This project cleans raw grocery basket transactions, models them into a **Star Schema** for **Oracle SQL** and **Power BI Desktop**, computes **Support**, **Confidence**, and **Lift** in both **Python** and **SQL self-joins**, and validates **100% pair-count agreement** across both engines.

---

## 2. Key Results (Verified Outputs)
- **Dataset Scope:** `38,765` raw transaction rows cleaned to `38,006` unique basket-item lines across `14,963` baskets, `3,898` customers, `167` unique items, and `728` active transaction days (`2014-01-01` to `2015-12-30`).
- **Edge Cases Handled:**
  - `759` duplicate item lines within the same basket collapsed (`raw_occurrences` retained).
  - `205` single-item baskets (`1.37%`) retained in the support denominator (`14,963`) while contributing `0` pairs (`14,758` multi-item baskets generate pairs).
  - `13` rare items appearing in `< 10` baskets (`4` items in `< 5` baskets; `2` items in `1` basket: `kitchen utensil` and `preservation products`) flagged so noisy 1-basket pairs do not distort lift rankings.
- **Customer & Basket KPIs:** Average basket size is `2.54` unique items (`2.5907` raw lines/basket); `91.05%` of customers are repeat shoppers (`3,549 / 3,898`), averaging `3.84` baskets per customer.
- **SQL vs. Python Parity:** `6,260` distinct pairs in SQL self-join match `6,260` distinct pairs in Python with `0` count mismatches (`100%` agreement).
- **Top Positive-Lift Pair (`pair_basket_count >= 30`, non-rare items):** `curd + sausage` (`44` baskets, support `0.002941`, confidence `0.087302` / `0.048726`, **lift `1.446615`**).
- **Highest-Volume Pair (by Support):** `other vegetables + whole milk` (`222` baskets, support `0.014837`, confidence `0.121511` / `0.093948`, lift `0.769430`).

---

## 3. Folder Structure
```text
Market_Basket_Analysis_Vishal_Maurya_P13_P16_P17/
├── README.md
├── data/
│   ├── raw/
│   │   └── Groceries_dataset.csv
│   └── processed/
│       ├── fact_basket_lines.csv
│       ├── dim_baskets.csv
│       ├── dim_items.csv
│       ├── dim_customers.csv
│       ├── dim_date.csv
│       ├── item_pair_rules_all.csv
│       ├── top10_pairs_by_lift.csv
│       ├── top10_pairs_by_support.csv
│       ├── pair_counts_python.csv
│       ├── pair_counts_sql.csv
│       ├── cleaning_log.json
│       ├── kpi_summary.json
│       └── sql_python_validation.json
├── python/
│   ├── 01_clean_and_prepare.py
│   ├── 02_association_rules.py
│   ├── 03_validate_sql_vs_python.py
│   └── 04_generate_artifacts.py
├── notebooks/
│   └── market_basket_analysis.ipynb
├── sql/
│   └── oracle/
│       ├── 01_ddl_star_schema.sql
│       ├── 02_load_data.sql
│       ├── 03_mba_views.sql
│       └── 04_mba_queries.sql
├── powerbi/
│   ├── measures.dax
│   └── POWER_BI_SETUP_AND_DAX.md
└── docs/
    ├── problem_and_kpis.md
    ├── star_schema.md
    ├── star_schema_diagram.png
    ├── data_quality_report.md
    ├── insights_summary.md
    └── FINAL_REPORT.md
```

---

## 4. How to Run in 5 Steps
1. **Verify raw input data** is present at `data/raw/Groceries_dataset.csv` (`38,765` rows).
2. **Clean data and build Star Schema CSVs:** run `python python/01_clean_and_prepare.py`.
3. **Compute association rules and KPIs:** run `python python/02_association_rules.py`.
4. **Validate SQL self-join parity against Python:** run `python python/03_validate_sql_vs_python.py` (confirms `6,260 / 6,260` matches).
5. **Load Oracle SQL & Power BI:** run `sql/oracle/01_ddl_star_schema.sql` through `04_mba_queries.sql` in Oracle, then import `data/processed/*.csv` into Power BI Desktop following `powerbi/POWER_BI_SETUP_AND_DAX.md` and `powerbi/measures.dax`.

---

## 5. Data Source
- Public **Groceries Dataset** (`Groceries_dataset.csv`, columns: `Member_number`, `Date`, `itemDescription`), retrieved from the public repository mirror (`amankharwal/Website-data`, `38,765` records covering `2014-01-01` to `2015-12-30`).

## 6. Assumptions
- A shopping basket is uniquely defined by `(Member_number, Date)` (`basket_id`), as no separate transaction/receipt ID exists in the raw source.
- Duplicate item lines within the same `(Member_number, Date)` represent quantity/repeat scans of the same SKU and are collapsed to binary basket presence (`quantity = 1`, with original count stored in `raw_occurrences`) for standard unweighted association rules.
- Rare-item noise in lift rankings is controlled by requiring `pair_basket_count >= 30` (`pair_support >= 0.002005`) and excluding items with `< 10` total baskets (`is_rare_item_lt10 = 0`).
- `dim_date` spans a continuous `729`-day daily calendar (`2014-01-01` to `2015-12-30`) to satisfy Power BI's **Mark as date table** requirement even on the `1` inactive calendar day (`728` active days).

## 7. AI Usage
- AI assistance was used to structure the modular Python ETL/validation scripts, draft Oracle SQL star-schema DDL/views and Power BI DAX measures, generate documentation/diagrams, and verify consistency between SQL and Python outputs. Every reported metric was directly computed and verified from executed script outputs on `data/raw/Groceries_dataset.csv`.

## 8. GitHub Repository & Demo Link
- **GitHub Repository:** https://github.com/vishal6387447174-oss/Market_Basket_Analysis_Vishal_Maurya_P13_P16_P17.git
- **Demo Video Link:** `[Add your recorded walkthrough link here]`


