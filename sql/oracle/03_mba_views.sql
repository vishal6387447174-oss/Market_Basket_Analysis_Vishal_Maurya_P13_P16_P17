-- ============================================================================
-- 03_mba_views.sql
-- Oracle Analytical Views for Market Basket Analysis
-- ============================================================================

-- 1. Deduplicated basket-item view (guards against duplicate lines if queried from raw/staging)
CREATE OR REPLACE VIEW vw_basket_dedup AS
SELECT DISTINCT
    f.basket_key,
    f.customer_key,
    f.date_key,
    f.item_key
FROM fact_basket_lines f;

-- 2. Item-level support and frequency view
CREATE OR REPLACE VIEW vw_item_support AS
SELECT
    i.item_key,
    i.item_name,
    i.item_display_name,
    i.item_category,
    COUNT(DISTINCT f.basket_key) AS item_baskets,
    (SELECT COUNT(*) FROM dim_baskets) AS total_baskets,
    ROUND(COUNT(DISTINCT f.basket_key) / (SELECT COUNT(*) FROM dim_baskets), 6) AS item_support,
    CASE WHEN COUNT(DISTINCT f.basket_key) < 10 THEN 1 ELSE 0 END AS is_rare_item_lt10
FROM dim_items i
JOIN vw_basket_dedup f
  ON f.item_key = i.item_key
GROUP BY i.item_key, i.item_name, i.item_display_name, i.item_category;

-- 3. Self-join item pair association rules view (all observed co-occurring pairs)
CREATE OR REPLACE VIEW vw_pair_association_rules AS
WITH total_baskets AS (
    SELECT COUNT(*) AS n_baskets
    FROM dim_baskets
),
pair_counts AS (
    SELECT
        f1.item_key AS item_a_key,
        f2.item_key AS item_b_key,
        COUNT(*)    AS pair_basket_count
    FROM vw_basket_dedup f1
    JOIN vw_basket_dedup f2
      ON f1.basket_key = f2.basket_key
     AND f1.item_key < f2.item_key
    GROUP BY f1.item_key, f2.item_key
)
SELECT
    p.item_a_key,
    p.item_b_key,
    ia.item_name         AS item_a_name,
    ib.item_name         AS item_b_name,
    ia.item_category     AS item_a_category,
    ib.item_category     AS item_b_category,
    ia.item_baskets      AS item_a_baskets,
    ib.item_baskets      AS item_b_baskets,
    p.pair_basket_count,
    tb.n_baskets         AS total_baskets,
    ROUND(p.pair_basket_count / tb.n_baskets, 6) AS pair_support,
    ROUND(p.pair_basket_count / ia.item_baskets, 6) AS confidence_a_to_b,
    ROUND(p.pair_basket_count / ib.item_baskets, 6) AS confidence_b_to_a,
    ROUND(
        (p.pair_basket_count / tb.n_baskets)
        / ((ia.item_baskets / tb.n_baskets) * (ib.item_baskets / tb.n_baskets)),
        6
    ) AS lift,
    ROUND(
        p.pair_basket_count / (ia.item_baskets + ib.item_baskets - p.pair_basket_count),
        6
    ) AS jaccard,
    CASE WHEN p.pair_basket_count >= 30 THEN 1 ELSE 0 END AS meets_min_pair_count_30,
    CASE WHEN ia.is_rare_item_lt10 = 1 OR ib.is_rare_item_lt10 = 1 THEN 1 ELSE 0 END AS has_rare_item_lt10
FROM pair_counts p
JOIN vw_item_support ia ON ia.item_key = p.item_a_key
JOIN vw_item_support ib ON ib.item_key = p.item_b_key
CROSS JOIN total_baskets tb;

-- 4. Top 10 Item Pairs by Lift (filtered: pair_basket_count >= 30 and non-rare items)
CREATE OR REPLACE VIEW vw_top10_pairs_by_lift AS
SELECT *
FROM (
    SELECT
        item_a_name,
        item_b_name,
        item_a_category,
        item_b_category,
        pair_basket_count,
        pair_support,
        confidence_a_to_b,
        confidence_b_to_a,
        lift,
        jaccard
    FROM vw_pair_association_rules
    WHERE meets_min_pair_count_30 = 1
      AND has_rare_item_lt10 = 0
    ORDER BY lift DESC, pair_basket_count DESC, item_a_name, item_b_name
)
FETCH FIRST 10 ROWS ONLY;

-- 5. Top 10 Item Pairs by Support / Basket Count
CREATE OR REPLACE VIEW vw_top10_pairs_by_support AS
SELECT *
FROM (
    SELECT
        item_a_name,
        item_b_name,
        item_a_category,
        item_b_category,
        pair_basket_count,
        pair_support,
        confidence_a_to_b,
        confidence_b_to_a,
        lift,
        jaccard
    FROM vw_pair_association_rules
    ORDER BY pair_basket_count DESC, lift DESC, item_a_name, item_b_name
)
FETCH FIRST 10 ROWS ONLY;
