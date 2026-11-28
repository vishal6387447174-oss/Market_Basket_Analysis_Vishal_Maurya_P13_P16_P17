# Data Quality Report

## 1. Source Overview
- **Raw Dataset:** `data/raw/Groceries_dataset.csv`
- **Raw Row Count:** `38,765` rows across `3` columns (`Member_number`, `Date`, `itemDescription`)
- **Date Coverage:** `2014-01-01` to `2015-12-30` (`728` active transaction days across a `729`-day calendar span)

## 2. Cleaning & Edge-Case Audit Table

| Check / Cleaning Step | Before / Raw Count | Action Taken | After / Result Count | Impact |
| :--- | ---: | :--- | ---: | :--- |
| **Missing `Member_number`, `Date`, or `itemDescription`** | `0` nulls | Verified non-null across all 3 columns | `0` rows dropped | `100%` completeness |
| **Date Parsing (`DD-MM-YYYY`)** | `38,765` strings | Parsed to ISO `YYYY-MM-DD` and integer `date_key` | `0` invalid dates | Clean continuous `dim_date` (`729` days) |
| **String Normalization** | `167` raw labels | Trimmed whitespace and lowercased `itemDescription` | `167` canonical items | Zero label fragmentation |
| **Duplicate Lines in Same Basket** | `38,765` raw lines | Collapsed repeated `(Member_number, Date, item_name)` rows (`raw_occurrences` preserved) | `759` duplicate lines removed; `38,006` clean lines | Prevents inflated pair self-joins and false item support |
| **Single-Item Baskets** | `205` baskets (`1.37%`) | Retained in `dim_baskets` & denominator $N = 14,963$; flagged `is_single_item_basket = 1` | `0` pairs generated from these `205` baskets | Accurate support denominator without invalid self-pairs |
| **Multi-Item Baskets** | `14,758` baskets (`98.63%`) | Used for canonical pair generation (`item_a_key < item_b_key`) | `6,260` distinct item pairs | Valid co-occurrence matrix |
| **Rare Items (`< 10` baskets)** | `13` items (`4` items `< 5`, `2` items in `1` basket) | Retained in `dim_items` (`is_rare_item_lt10 = 1`); excluded from Top-10 Lift ranking via `pair_basket_count >= 30` | `122` rare-item pairs filtered out of promotional ranking | Eliminates noisy lift spikes from 1-basket items (`kitchen utensil`, `preservation products`) |
| **SQL vs Python Cross-Check** | `6,260` Python pairs | Executed SQL self-join on `fact_basket_lines` | `6,260 / 6,260` exact count matches (`0` mismatches) | Verified pipeline parity |

## 3. Rare Items (< 10 Baskets) Inventory
| Item | Category | Basket Frequency | Item Support |
| :--- | :--- | ---: | ---: |
| `kitchen utensil` | Household & Other | `1` | `0.000067` |
| `preservation products` | Pantry & Frozen | `1` | `0.000067` |
| `baby cosmetics` | Household & Other | `3` | `0.000200` |
| `bags` | Household & Other | `4` | `0.000267` |
| `make up remover` | Household & Other | `5` | `0.000334` |
| `toilet cleaner` | Household & Other | `5` | `0.000334` |
| `rubbing alcohol` | Household & Other | `5` | `0.000334` |
| `frozen chicken` | Pantry & Frozen | `5` | `0.000334` |
| `salad dressing` | Pantry & Frozen | `6` | `0.000401` |
| `whisky` | Beverages | `8` | `0.000535` |
| `decalcifier` | Household & Other | `9` | `0.000601` |
| `hair spray` | Household & Other | `9` | `0.000601` |
| `liqueur` | Beverages | `9` | `0.000601` |
