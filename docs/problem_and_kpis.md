# Problem Statement and KPI Definitions

## 1. Business Problem Statement
Grocery and retail stores need data-driven merchandising rules to identify which products customers consistently buy together in the same shopping trip. Relying only on raw item popularity causes promotions to over-target ubiquitous staples (such as `whole milk`) without discovering genuine cross-category affinities.

This project builds a reproducible **Market Basket Analysis (MBA)** pipeline over **38,765** raw retail transaction lines (`14,963` unique shopping baskets across `3,898` customers from `2014-01-01` to `2015-12-30`) to:
1. Clean transaction edge cases (duplicate item lines within a basket, single-item baskets, and rare SKUs).
2. Model the cleaned transactions into a **Star Schema** ready for **Oracle SQL** and **Power BI Desktop**.
3. Compute item-pair association metrics (**Support**, **Confidence**, and **Lift**) in both Python and Oracle-compatible SQL self-joins, verifying **100% count agreement** across all `6,260` observed pairs.
4. Surface the **Top 10 item pairs** for bundling, shelf adjacency, and cross-sell promotions.

## 2. KPI Definitions

| KPI Name | Formula | Business Definition | Observed Value |
| :--- | :--- | :--- | :--- |
| **Total Baskets ($N$)** | $\text{COUNT(DISTINCT basket\_key)}$ | Unique `(Member_number, Date)` shopping trips. | `14,963` |
| **Clean Basket Lines** | $\text{COUNT(line\_key)}$ | Deduplicated `(basket_key, item_key)` line items. | `38,006` |
| **Duplicate Lines Removed** | $\text{Raw Rows} - \text{Clean Lines}$ | Repeated item entries within the same basket collapsed to 1 unit per basket-item. | `759` |
| **Average Basket Size** | $\text{Clean Lines} / \text{Total Baskets}$ | Average distinct items purchased per shopping trip. | `2.54` |
| **Single-Item Basket %** | $\frac{\text{Baskets with } 1 \text{ item}}{N} \times 100$ | Share of trips with 1 unique item (excluded from pair generation, retained in $N$). | `1.37%` (`205` baskets) |
| **Repeat Customer Rate %** | $\frac{\text{Customers with } \ge 2 \text{ baskets}}{\text{Total Customers}} \times 100$ | Share of customers returning for two or more shopping trips. | `91.05%` (`3,549 / 3,898`) |
| **Item Support $P(A)$** | $\frac{\text{Baskets containing } A}{N}$ | Share of all baskets containing item $A$. | Top: `whole milk` (`15.79%`) |
| **Pair Support $P(A \cap B)$** | $\frac{\text{Baskets containing } A \text{ and } B}{N}$ | Share of all baskets containing both $A$ and $B$. | Top volume: `1.48%` (`222` baskets) |
| **Confidence $P(B \mid A)$** | $\frac{\text{Baskets with } A \text{ and } B}{\text{Baskets with } A}$ | Probability of buying $B$ given $A$ is in the basket. | Up to `14.84%` in top-volume rules |
| **Lift** | $\frac{P(A \cap B)}{P(A) \times P(B)}$ | Strength of association relative to random independence ($>1$ = positive affinity). | Top filtered lift: `1.4466` (`curd + sausage`) |
| **SQL–Python Parity Rate** | $\frac{\text{Matched Pair Counts}}{\text{Total Distinct Pairs}} \times 100$ | Exact verification that SQL self-joins match Python combinations. | `100.00%` (`6,260 / 6,260`) |
