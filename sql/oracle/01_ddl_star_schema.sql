-- ============================================================================
-- 01_ddl_star_schema.sql
-- Oracle Database DDL for Market Basket Analysis Star Schema
-- ============================================================================

-- Drop existing objects safely if re-running (ignore ORA-00942 manually if first run)
BEGIN EXECUTE IMMEDIATE 'DROP TABLE fact_basket_lines CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE dim_baskets CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE dim_items CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE dim_customers CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE dim_date CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/

CREATE TABLE dim_date (
    date_key          NUMBER(8)     NOT NULL,
    full_date         DATE          NOT NULL,
    year              NUMBER(4)     NOT NULL,
    quarter           NUMBER(1)     NOT NULL,
    quarter_label     VARCHAR2(10)  NOT NULL,
    month_num         NUMBER(2)     NOT NULL,
    month_name        VARCHAR2(15)  NOT NULL,
    year_month        VARCHAR2(7)   NOT NULL,
    day_of_week_num   NUMBER(1)     NOT NULL,
    day_of_week_name  VARCHAR2(12)  NOT NULL,
    is_weekend        NUMBER(1)     NOT NULL,
    CONSTRAINT pk_dim_date PRIMARY KEY (date_key),
    CONSTRAINT uq_dim_date_full UNIQUE (full_date),
    CONSTRAINT chk_dim_date_wknd CHECK (is_weekend IN (0, 1))
);

CREATE TABLE dim_customers (
    customer_key        NUMBER(10)    NOT NULL,
    total_baskets       NUMBER(10)    NOT NULL,
    total_unique_items  NUMBER(10)    NOT NULL,
    first_purchase_date DATE          NOT NULL,
    last_purchase_date  DATE          NOT NULL,
    customer_segment    VARCHAR2(30)  NOT NULL,
    CONSTRAINT pk_dim_customers PRIMARY KEY (customer_key)
);

CREATE TABLE dim_items (
    item_key            NUMBER(10)    NOT NULL,
    item_name           VARCHAR2(120) NOT NULL,
    item_display_name   VARCHAR2(120) NOT NULL,
    item_category       VARCHAR2(50)  NOT NULL,
    basket_frequency    NUMBER(10)    NOT NULL,
    item_support        NUMBER(10, 6) NOT NULL,
    is_rare_item_lt10   NUMBER(1)     NOT NULL,
    is_rare_item_lt5    NUMBER(1)     NOT NULL,
    CONSTRAINT pk_dim_items PRIMARY KEY (item_key),
    CONSTRAINT uq_dim_items_name UNIQUE (item_name),
    CONSTRAINT chk_dim_items_rare10 CHECK (is_rare_item_lt10 IN (0, 1)),
    CONSTRAINT chk_dim_items_rare5  CHECK (is_rare_item_lt5 IN (0, 1))
);

CREATE TABLE dim_baskets (
    basket_key            NUMBER(10)   NOT NULL,
    basket_id             VARCHAR2(40) NOT NULL,
    customer_key          NUMBER(10)   NOT NULL,
    date_key              NUMBER(8)    NOT NULL,
    basket_item_count     NUMBER(10)   NOT NULL,
    raw_line_count        NUMBER(10)   NOT NULL,
    is_single_item_basket NUMBER(1)    NOT NULL,
    basket_size_tier      VARCHAR2(20) NOT NULL,
    CONSTRAINT pk_dim_baskets PRIMARY KEY (basket_key),
    CONSTRAINT uq_dim_baskets_id UNIQUE (basket_id),
    CONSTRAINT fk_baskets_customer FOREIGN KEY (customer_key) REFERENCES dim_customers (customer_key),
    CONSTRAINT fk_baskets_date     FOREIGN KEY (date_key)     REFERENCES dim_date (date_key),
    CONSTRAINT chk_baskets_single  CHECK (is_single_item_basket IN (0, 1))
);

CREATE TABLE fact_basket_lines (
    line_key        NUMBER(12) NOT NULL,
    basket_key      NUMBER(10) NOT NULL,
    customer_key    NUMBER(10) NOT NULL,
    date_key        NUMBER(8)  NOT NULL,
    item_key        NUMBER(10) NOT NULL,
    quantity        NUMBER(5)  DEFAULT 1 NOT NULL,
    raw_occurrences NUMBER(5)  DEFAULT 1 NOT NULL,
    CONSTRAINT pk_fact_basket_lines PRIMARY KEY (line_key),
    CONSTRAINT uq_fact_basket_item  UNIQUE (basket_key, item_key),
    CONSTRAINT fk_fact_basket   FOREIGN KEY (basket_key)   REFERENCES dim_baskets (basket_key),
    CONSTRAINT fk_fact_customer FOREIGN KEY (customer_key) REFERENCES dim_customers (customer_key),
    CONSTRAINT fk_fact_date     FOREIGN KEY (date_key)     REFERENCES dim_date (date_key),
    CONSTRAINT fk_fact_item     FOREIGN KEY (item_key)     REFERENCES dim_items (item_key)
);

-- Indexes to accelerate self-join pair generation and slicing
CREATE INDEX idx_fact_basket_item ON fact_basket_lines (basket_key, item_key);
CREATE INDEX idx_fact_item_basket ON fact_basket_lines (item_key, basket_key);
CREATE INDEX idx_fact_date        ON fact_basket_lines (date_key);
CREATE INDEX idx_fact_customer    ON fact_basket_lines (customer_key);
