# Market Basket Analysis — Final Project Report

## Abstract
This project delivers an end-to-end Market Basket Analysis (MBA) over `38,765` retail grocery transaction lines (`14,963` unique shopping baskets across `3,898` customers and `167` items from `2014-01-01` to `2015-12-30`). After removing `759` duplicate intra-basket item lines (`38,006` clean lines remaining), handling `205` single-item baskets, and flagging `13` rare items (`< 10` baskets), the pipeline models a 5-table Star Schema (`fact_basket_lines`, `dim_baskets`, `dim_items`, `dim_customers`, `dim_date`) and computes **Support**, **Confidence**, and **Lift** across all `6,260` observed item pairs. Cross-validation between Python pair combinations and SQL self-join queries confirmed **100% agreement (`6,260 / 6,260` exact pair-count matches, `0` mismatches)**. Results separate high-volume staple pairs (`other vegetables + whole milk`: `222` baskets, support `0.014837`, lift `0.769430`) from true positive-affinity pairs (`curd + sausage`: `44` baskets, support `0.002941`, lift `1.446615`), providing concrete cross-merchandising recommendations.

---

## Problem
Grocery and retail merchandisers require evidence-based product pairing rules to design bundles, shelf adjacencies, and checkout add-on offers. Simply pairing the highest-selling SKUs (`whole milk` in `2,363` baskets / `15.79%` support; `other vegetables` in `1,827` baskets / `12.21%` support) fails to distinguish independent staple demand from true co-purchase affinity. The technical challenge is to:
1. Clean transaction edge cases (duplicate lines within a basket, single-item baskets, and rare SKUs) without distorting support denominators.
2. Build a conformed Star Schema in Oracle SQL and Power BI Desktop.
3. Prove mathematical equivalence between Python association rule mining and SQL self-join pair counting.

---

## Data and Cleaning
The raw dataset (`data/raw/Groceries_dataset.csv`) contains `38,765` lines (`Member_number`, `Date`, `itemDescription`) spanning `728` active transaction days between `2014-01-01` and `2015-12-30` (`729` continuous calendar days in `dim_date`).

| Data Quality Dimension / Edge Case | Raw Observation | Cleaning / Handling Rule | Verified Outcome |
| :--- | ---: | :--- | ---: |
| **Null / Missing Fields** | `0` nulls in `Member_number`, `Date`, `itemDescription` | Verified completeness before transformation | `0` rows dropped |
| **Date Parsing** | `38,765` `DD-MM-YYYY` strings | Parsed to ISO `YYYY-MM-DD` & `date_key` (`YYYYMMDD`) | `0` invalid dates |
| **Item Label Standardization** | `167` distinct `itemDescription` values | Trimmed whitespace & lowercased; mapped to `8` categories | `167` canonical items |
| **Duplicate Lines in a Basket** | `759` repeated `(Member_number, Date, item_name)` rows | Deduplicated to unique `(basket_key, item_key)` lines; stored repeat count in `raw_occurrences` | `38,006` clean lines (`2.54` items/basket vs `2.5907` raw) |
| **Single-Item Baskets** | `205` baskets (`1.37%` of `14,963` baskets) | Retained in `dim_baskets` (`is_single_item_basket = 1`) and denominator $N = 14,963$; excluded from pairs | `0` pairs from single-item baskets; `14,758` multi-item baskets (`98.63%`) |
| **Rare Items (`< 10` baskets)** | `13` items (`4` items `< 5` baskets; `2` items in `1` basket) | Retained in `dim_items` (`is_rare_item_lt10 = 1`); `122` rare pairs excluded from Top-10 Lift ranking via `pair_basket_count >= 30` | Prevents noisy lift spikes from `kitchen utensil` (`1`), `preservation products` (`1`), `baby cosmetics` (`3`), `bags` (`4`) |

---

## Insights and Recommendations

### 1. Top 10 Item Pairs by Lift (`pair_basket_count >= 30`, Non-Rare Items)
Of `6,260` total pairs, `204` meet the minimum co-occurrence threshold of `30` baskets, and `18` achieve `lift > 1.0`.

| Rank | Item A | Item B | Pair Baskets | Support | Conf (A → B) | Conf (B → A) | Lift |
| ---: | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| 1 | `curd` | `sausage` | `44` | `0.002941` | `0.087302` | `0.048726` | `1.446615` |
| 2 | `brown bread` | `canned beer` | `36` | `0.002406` | `0.063943` | `0.051282` | `1.362937` |
| 3 | `frozen vegetables` | `sausage` | `31` | `0.002072` | `0.073986` | `0.034330` | `1.225966` |
| 4 | `bottled beer` | `sausage` | `50` | `0.003342` | `0.073746` | `0.055371` | `1.222000` |
| 5 | `frankfurter` | `other vegetables` | `77` | `0.005146` | `0.136283` | `0.042146` | `1.116150` |
| 6 | `sausage` | `yogurt` | `86` | `0.005748` | `0.095238` | `0.066926` | `1.108986` |
| 7 | `frozen vegetables` | `root vegetables` | `32` | `0.002139` | `0.076372` | `0.030740` | `1.097751` |
| 8 | `chocolate` | `rolls/buns` | `42` | `0.002807` | `0.118980` | `0.025516` | `1.081592` |
| 9 | `frozen meals` | `other vegetables` | `32` | `0.002139` | `0.127490` | `0.017515` | `1.044134` |
| 10 | `meat` | `other vegetables` | `32` | `0.002139` | `0.126984` | `0.017515` | `1.039991` |

### 2. Top 10 Item Pairs by Support (Volume Leaders)
| Rank | Item A | Item B | Pair Baskets | Support | Conf (A → B) | Conf (B → A) | Lift |
| ---: | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| 1 | `other vegetables` | `whole milk` | `222` | `0.014837` | `0.121511` | `0.093948` | `0.769430` |
| 2 | `rolls/buns` | `whole milk` | `209` | `0.013968` | `0.126974` | `0.088447` | `0.804028` |
| 3 | `soda` | `whole milk` | `174` | `0.011629` | `0.119752` | `0.073635` | `0.758296` |
| 4 | `whole milk` | `yogurt` | `167` | `0.011161` | `0.070673` | `0.129961` | `0.822940` |
| 5 | `other vegetables` | `rolls/buns` | `158` | `0.010559` | `0.086481` | `0.095990` | `0.786154` |
| 6 | `other vegetables` | `soda` | `145` | `0.009691` | `0.079365` | `0.099794` | `0.817302` |
| 7 | `sausage` | `whole milk` | `134` | `0.008955` | `0.148394` | `0.056708` | `0.939663` |
| 8 | `tropical fruit` | `whole milk` | `123` | `0.008220` | `0.121302` | `0.052052` | `0.768108` |
| 9 | `other vegetables` | `yogurt` | `121` | `0.008087` | `0.066229` | `0.094163` | `0.771192` |
| 10 | `rolls/buns` | `soda` | `121` | `0.008087` | `0.073512` | `0.083276` | `0.757022` |

### 3. Recommendations
1. **Build Protein & Dairy/Beverage Cross-Promotions Around `sausage`:** `sausage` anchors **4 of the Top 6** lift pairs (`curd + sausage` lift `1.446615`, `frozen vegetables + sausage` lift `1.225966`, `bottled beer + sausage` lift `1.222000`, `sausage + yogurt` lift `1.108986`). Place refrigerated `curd`/`yogurt` end-caps or coupon prompts adjacent to `sausage` and `bottled beer` displays.
2. **Avoid Margin-Eroding Bundles on Independent Staples:** Because `other vegetables + whole milk` (`222` baskets, lift `0.769430`) and `rolls/buns + whole milk` (`209` baskets, lift `0.804028`) have `lift < 1.0`, customers already buy them together less often than statistical independence predicts. Use staples as traffic drivers rather than discounted bundle targets.
3. **Target 2-Item Basket Expansion:** `10,012` of `14,963` baskets (`66.91%`) contain exactly `2` items (`4,000` medium `3-4` item baskets; `746` large `5+` item baskets), while `91.05%` of customers (`3,549 / 3,898`) make repeat trips (`2,267` with `2-4` visits; `1,282` with `5+` visits). Checkout or loyalty nudges (`chocolate` + `rolls/buns` lift `1.081592`, `brown bread` + `canned beer` lift `1.362937`) can lift average basket depth above `2.54` items.

---

## Testing
Automated parity validation (`python/03_validate_sql_vs_python.py`) loaded the cleaned star-schema CSVs into SQL, executed the `fact_basket_lines` self-join (`f1.basket_key = f2.basket_key AND f1.item_key < f2.item_key`), and verified against Python:
- **Pair Row Count:** `6,260` SQL rows vs. `6,260` Python rows (`6,260` exact `pair_basket_count` matches, `0` mismatches).
- **Metric Precision:** Maximum absolute difference of `0.0` for `pair_support`, `1e-6` for `confidence_a_to_b` (rounding boundary), and `0.0` for `lift`.
- **Edge-Case Assertions:** `0` pairs generated from the `205` single-item baskets, and `0` duplicate `(basket_key, item_key)` groups in `fact_basket_lines` (`validation_status: PASSED`).

---

## Limitations
1. **No Receipt-Level Transaction ID:** Baskets are reconstructed from `(Member_number, Date)`, meaning two separate trips by the same customer on the same day are merged into one basket.
2. **No Prices, Margins, or Exact Quantities:** The raw source lacks unit price and profit margin; `759` duplicate intra-basket rows were collapsed into binary presence (`quantity = 1`), so lift reflects co-occurrence rather than revenue or margin lift.
3. **Small Average Basket Depth (`2.54` items):** With `10,012` two-item baskets (`66.91%`), support values are naturally modest (`0.002072` to `0.014837`), requiring minimum-count filtering (`>= 30`) to prevent rare-item artifacts.
4. **Power BI `.pbix` Authoring:** Power BI Desktop binary `.pbix` creation requires the Windows GUI; this repository supplies the clean star-schema CSVs, `powerbi/measures.dax`, and click-by-click setup instructions.

---

## Conclusion
By resolving duplicate basket lines (`759` collapsed), isolating single-item baskets (`205`), and filtering rare SKUs (`13` items `< 10` baskets), this project establishes a verified **100% SQL–Python parity** Market Basket Analysis pipeline (`6,260` pairs validated). Separating raw co-occurrence volume (`other vegetables + whole milk`, `222` baskets) from statistical lift (`curd + sausage`, lift `1.446615`; `brown bread + canned beer`, lift `1.362937`) yields immediately actionable merchandising and bundling insights.

---

## References
1. Agrawal, R., Imieliński, T., & Swami, A. (1993). *Mining association rules between sets of items in large databases.* Proceedings of ACM SIGMOD.
2. Public Groceries Dataset (`Groceries_dataset.csv`), `amankharwal/Website-data` GitHub mirror (`38,765` transaction rows).
3. Oracle Database SQL Language Reference (Analytic Views, Self-Joins, and Star Schema Constraints).
4. Microsoft Power BI Desktop Documentation (Star Schema Modeling, `Mark as date table`, and DAX Reference).
