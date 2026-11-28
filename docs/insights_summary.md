# Insights Summary

## 1. Top 10 Item Pairs by Lift (Actionable Affinity, `pair_basket_count >= 30`, Non-Rare Items)
Out of `6,260` total observed item pairs, `204` pairs meet the minimum volume threshold of `30` baskets (`pair_support >= 0.002005`), and `18` of those demonstrate positive association (`lift > 1.0`).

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

## 2. Top 10 Item Pairs by Support (Highest Co-Occurrence Volume)
High-volume pairs are anchored by top staples (`whole milk` at `2,363` baskets / `15.79%` support, `other vegetables` at `1,827` baskets / `12.21%` support, and `rolls/buns` at `1,646` baskets / `11.00%` support). Because `10,012` out of `14,963` baskets contain only `2` items, staple pairs exhibit high raw volume yet `lift < 1.0`.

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

## 3. Strategic Takeaways
- **Sausage as a Cross-Category Anchor:** `sausage` appears in **4 of the Top 6** positive-lift pairs (`curd + sausage` lift `1.4466`, `frozen vegetables + sausage` lift `1.2260`, `bottled beer + sausage` lift `1.2220`, `sausage + yogurt` lift `1.1090`), making it an ideal centerpiece for meal/snack cross-merchandising.
- **Volume vs. Affinity Separation:** Promoting `other vegetables + whole milk` (`222` baskets, `lift = 0.7694`) discounts items customers already buy independently, whereas promoting `curd + sausage` (`lift = 1.4466`) or `brown bread + canned beer` (`lift = 1.3629`) targets genuine complementary intent.
- **Small-Basket Conversion Opportunity:** `66.91%` of baskets (`10,012 / 14,963`) have exactly `2` items (overall average `2.54` items/basket), and `91.05%` of customers (`3,549 / 3,898`) are repeat shoppers—meaning targeted checkout/aisle add-ons can lift average basket depth.
