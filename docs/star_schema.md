# Star Schema Design

The analytical warehouse uses a **Star Schema** centered on `fact_basket_lines` (`38,006` rows), surrounded by four conformed dimension tables (`dim_date`, `dim_customers`, `dim_items`, `dim_baskets`), plus an aggregated pair-rules table (`item_pair_rules_all`) for Power BI matrix slicing.

![Star Schema Diagram](star_schema_diagram.png)

## Mermaid ER / Star-Schema Diagram

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_BASKET_LINES : "date_key (1:N)"
    DIM_CUSTOMERS ||--o{ FACT_BASKET_LINES : "customer_key (1:N)"
    DIM_ITEMS ||--o{ FACT_BASKET_LINES : "item_key (1:N)"
    DIM_BASKETS ||--o{ FACT_BASKET_LINES : "basket_key (1:N)"
    DIM_DATE ||--o{ DIM_BASKETS : "date_key (1:N)"
    DIM_CUSTOMERS ||--o{ DIM_BASKETS : "customer_key (1:N)"

    FACT_BASKET_LINES {
        int line_key PK
        int basket_key FK
        int customer_key FK
        int date_key FK
        int item_key FK
        int quantity
        int raw_occurrences
    }

    DIM_DATE {
        int date_key PK
        date full_date
        int year
        int quarter
        string quarter_label
        int month_num
        string month_name
        string year_month
        int day_of_week_num
        string day_of_week_name
        int is_weekend
    }

    DIM_CUSTOMERS {
        int customer_key PK
        int total_baskets
        int total_unique_items
        date first_purchase_date
        date last_purchase_date
        string customer_segment
    }

    DIM_ITEMS {
        int item_key PK
        string item_name
        string item_display_name
        string item_category
        int basket_frequency
        float item_support
        int is_rare_item_lt10
        int is_rare_item_lt5
    }

    DIM_BASKETS {
        int basket_key PK
        string basket_id
        int customer_key FK
        int date_key FK
        int basket_item_count
        int raw_line_count
        int is_single_item_basket
        string basket_size_tier
    }
```

## Table Inventory (Exact Row Counts)
| Table | Role | Rows | Grain |
| :--- | :--- | ---: | :--- |
| `fact_basket_lines` | Fact | `38,006` | One unique item per basket |
| `dim_baskets` | Dimension | `14,963` | One shopping trip (`Member_number` + `Date`) |
| `dim_customers` | Dimension | `3,898` | One customer (`Member_number`) |
| `dim_items` | Dimension | `167` | One cleaned SKU (`item_name`) |
| `dim_date` | Date Dimension | `729` | Continuous daily calendar (`2014-01-01` to `2015-12-30`) |
| `item_pair_rules_all` | Analytical Rules | `6,260` | One canonical unordered item pair (`item_a_key < item_b_key`) |
