-- ============================================================================
-- 02_load_data.sql
-- Oracle Data Loading Script (External Tables / Staging Load + Verification)
-- Assumes directory object MBA_DATA_DIR points to data/processed/
-- Example: CREATE OR REPLACE DIRECTORY MBA_DATA_DIR AS '/path/to/data/processed';
-- ============================================================================

-- 1. Optional Staging Table for Raw CSV Validation inside Oracle
BEGIN EXECUTE IMMEDIATE 'DROP TABLE stg_raw_groceries'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/

CREATE TABLE stg_raw_groceries (
    member_number     NUMBER(10),
    tx_date_str       VARCHAR2(20),
    item_description  VARCHAR2(120)
);

-- 2. SQL*Loader commands (run from OS shell in data/processed/ or sql/oracle/)
-- Alternatively use SQL Developer Import Data wizard on:
--   1) dim_date.csv          -> DIM_DATE          (DATE format: YYYY-MM-DD)
--   2) dim_customers.csv     -> DIM_CUSTOMERS     (DATE format: YYYY-MM-DD)
--   3) dim_items.csv         -> DIM_ITEMS
--   4) dim_baskets.csv       -> DIM_BASKETS
--   5) fact_basket_lines.csv -> FACT_BASKET_LINES

-- Example SQL*Loader control block (dim_date.ctl):
-- LOAD DATA INFILE 'dim_date.csv'
-- INTO TABLE dim_date
-- FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
-- TRAILING NULLCOLS (
--   date_key, full_date DATE "YYYY-MM-DD", year, quarter, quarter_label,
--   month_num, month_name, year_month, day_of_week_num, day_of_week_name, is_weekend
-- )

-- 3. Post-Load Row Count Verification Query
SELECT 'DIM_DATE'          AS table_name, COUNT(*) AS row_count FROM dim_date
UNION ALL
SELECT 'DIM_CUSTOMERS'     AS table_name, COUNT(*) AS row_count FROM dim_customers
UNION ALL
SELECT 'DIM_ITEMS'         AS table_name, COUNT(*) AS row_count FROM dim_items
UNION ALL
SELECT 'DIM_BASKETS'       AS table_name, COUNT(*) AS row_count FROM dim_baskets
UNION ALL
SELECT 'FACT_BASKET_LINES' AS table_name, COUNT(*) AS row_count FROM fact_basket_lines;

-- 4. Referential Integrity & Edge-Case Verification
SELECT COUNT(*) AS duplicate_basket_item_groups
FROM (
    SELECT basket_key, item_key
    FROM fact_basket_lines
    GROUP BY basket_key, item_key
    HAVING COUNT(*) > 1
);

SELECT COUNT(*) AS single_item_baskets
FROM dim_baskets
WHERE is_single_item_basket = 1;
