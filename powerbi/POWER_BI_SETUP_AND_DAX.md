# Power BI Desktop Setup, Star Schema, and DAX Guide

## 1. Click-by-Click Steps to Load Clean CSVs
1. Open **Power BI Desktop** -> click **Home** -> **Get data** -> **Text/CSV**.
2. Browse to `data/processed/` and load `fact_basket_lines.csv`, clicking **Transform Data** to verify column types (`line_key`, `basket_key`, `customer_key`, `date_key`, `item_key`, `quantity`, `raw_occurrences` as **Whole Number**).
3. In the Power Query Editor, click **New Source** -> **Text/CSV** and load `dim_date.csv`, `dim_customers.csv`, `dim_items.csv`, `dim_baskets.csv`, and `item_pair_rules_all.csv`.
4. Verify **Use First Row as Headers** is applied to all 6 tables, ensure `dim_date[full_date]` and `dim_customers[first_purchase_date]` / `last_purchase_date` have data type **Date**, and ensure `item_support`, `pair_support`, `confidence_a_to_b`, `confidence_b_to_a`, `lift`, and `jaccard` are **Decimal Number**.
5. Click **Home** -> **Close & Apply** to load all tables into the semantic model.

## 2. Click-by-Click Steps to Set Star-Schema Relationships
1. Click the **Model view** icon on the left rail of Power BI Desktop.
2. Delete any incorrect auto-detected many-to-many or bi-directional relationships (check `Manage relationships` on the **Home** tab).
3. Drag `dim_date[date_key]` onto `fact_basket_lines[date_key]` -> confirm **Cardinality: One to many (1:*)**, **Cross-filter direction: Single**, **Make this relationship active: Checked** -> click **Save**.
4. Drag `dim_customers[customer_key]` onto `fact_basket_lines[customer_key]` -> **1:*** (Single) -> **Save**.
5. Drag `dim_items[item_key]` onto `fact_basket_lines[item_key]` -> **1:*** (Single) -> **Save**.
6. Drag `dim_baskets[basket_key]` onto `fact_basket_lines[basket_key]` -> **1:*** (Single) -> **Save**.
7. Keep `item_pair_rules_all` as an analytical table (or link `item_pair_rules_all[item_a_key]` -> `dim_items[item_key]` with **Many to one (*:1)** Single if slicing pairs by Item A category; leave `dim_baskets` -> `dim_date` inactive if already flowing through `fact_basket_lines` to avoid ambiguous paths).

## 3. Click-by-Click Steps to Mark the Date Table
1. Switch to **Table view** (or stay in **Model view**) and select **`dim_date`** in the **Data** pane.
2. On the top ribbon, open **Table tools** -> click **Mark as date table** -> **Mark as date table**.
3. In the dialog, choose **`full_date`** from the **Date column** dropdown (Power BI validates that `full_date` has `729` unique, non-null, continuous daily dates from `2014-01-01` to `2015-12-30`).
4. Click **Save** (or **OK**); a small calendar badge appears on `dim_date[full_date]`.

## 4. DAX Measures & One-Line Explanations
See [measures.dax](measures.dax) for the full DAX definitions.
