-- ============================================================================
-- 04_mba_queries.sql
-- Oracle Analytical & Validation Queries for Market Basket Analysis
-- ============================================================================

-- Q1. Executive KPI Summary
SELECT
    (SELECT COUNT(*) FROM dim_baskets)                                    AS total_baskets,
    (SELECT COUNT(*) FROM fact_basket_lines)                              AS clean_basket_lines,
    (SELECT SUM(raw_occurrences) FROM fact_basket_lines)                  AS raw_input_lines,
    (SELECT SUM(raw_occurrences - 1) FROM fact_basket_lines)              AS duplicate_lines_collapsed,
    (SELECT COUNT(*) FROM dim_customers)                                  AS unique_customers,
    (SELECT COUNT(*) FROM dim_items)                                      AS unique_items,
    (SELECT COUNT(*) FROM dim_baskets WHERE is_single_item_basket = 1)    AS single_item_baskets,
    (SELECT COUNT(*) FROM dim_baskets WHERE is_single_item_basket = 0)    AS multi_item_baskets,
    (SELECT COUNT(*) FROM dim_items WHERE is_rare_item_lt10 = 1)          AS rare_items_lt10,
    (SELECT COUNT(*) FROM vw_pair_association_rules)                      AS total_distinct_pairs
FROM dual;

-- Q2. Top 10 Item Pairs by Lift (min support count >= 30, excluding rare items < 10 baskets)
SELECT
    ROW_NUMBER() OVER (ORDER BY lift DESC, pair_basket_count DESC) AS rank_by_lift,
    item_a_name,
    item_b_name,
    pair_basket_count,
    pair_support,
    confidence_a_to_b,
    confidence_b_to_a,
    lift
FROM vw_top10_pairs_by_lift;

-- Q3. Top 10 Item Pairs by Support (Highest Co-Occurrence Volume)
SELECT
    ROW_NUMBER() OVER (ORDER BY pair_basket_count DESC, lift DESC) AS rank_by_support,
    item_a_name,
    item_b_name,
    pair_basket_count,
    pair_support,
    confidence_a_to_b,
    confidence_b_to_a,
    lift
FROM vw_top10_pairs_by_support;

-- Q4. Edge Case Audit: Single-Item Baskets vs Multi-Item Baskets
SELECT
    basket_size_tier,
    COUNT(*)                                           AS basket_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS pct_of_baskets
FROM dim_baskets
GROUP BY basket_size_tier
ORDER BY MIN(basket_item_count);

-- Q5. Edge Case Audit: Rare Items (< 10 baskets)
SELECT
    item_name,
    item_category,
    basket_frequency,
    item_support
FROM dim_items
WHERE is_rare_item_lt10 = 1
ORDER BY basket_frequency ASC, item_name;

-- Q6. Edge Case Audit: Confirm Single-Item Baskets Contribute 0 Pairs in Self-Join
SELECT COUNT(*) AS single_item_basket_pair_count
FROM fact_basket_lines f1
JOIN fact_basket_lines f2
  ON f1.basket_key = f2.basket_key
 AND f1.item_key < f2.item_key
JOIN dim_baskets b
  ON b.basket_key = f1.basket_key
WHERE b.is_single_item_basket = 1;

-- Q7. Category-to-Category Cross-Sell Affinity Summary
SELECT
    item_a_category,
    item_b_category,
    COUNT(*)               AS distinct_item_pairs,
    SUM(pair_basket_count) AS total_pair_occurrences,
    ROUND(AVG(lift), 4)    AS avg_lift
FROM vw_pair_association_rules
WHERE meets_min_pair_count_30 = 1
GROUP BY item_a_category, item_b_category
ORDER BY total_pair_occurrences DESC;
