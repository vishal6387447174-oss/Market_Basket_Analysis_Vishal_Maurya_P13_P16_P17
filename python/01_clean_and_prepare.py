"""Clean raw Groceries_dataset.csv and build star-schema CSV tables."""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = ROOT / "data" / "raw" / "Groceries_dataset.csv"
PROCESSED_DIR = ROOT / "data" / "processed"

CATEGORY_MAP: dict[str, str] = {
    # Dairy & Eggs
    "butter": "Dairy & Eggs",
    "butter milk": "Dairy & Eggs",
    "condensed milk": "Dairy & Eggs",
    "cream": "Dairy & Eggs",
    "cream cheese": "Dairy & Eggs",
    "curd": "Dairy & Eggs",
    "curd cheese": "Dairy & Eggs",
    "domestic eggs": "Dairy & Eggs",
    "hard cheese": "Dairy & Eggs",
    "margarine": "Dairy & Eggs",
    "processed cheese": "Dairy & Eggs",
    "sliced cheese": "Dairy & Eggs",
    "soft cheese": "Dairy & Eggs",
    "specialty cheese": "Dairy & Eggs",
    "spread cheese": "Dairy & Eggs",
    "uht-milk": "Dairy & Eggs",
    "whipped/sour cream": "Dairy & Eggs",
    "whole milk": "Dairy & Eggs",
    "yogurt": "Dairy & Eggs",
    # Produce
    "berries": "Produce",
    "citrus fruit": "Produce",
    "grapes": "Produce",
    "herbs": "Produce",
    "onions": "Produce",
    "other vegetables": "Produce",
    "packaged fruit/vegetables": "Produce",
    "pip fruit": "Produce",
    "root vegetables": "Produce",
    "specialty vegetables": "Produce",
    "tropical fruit": "Produce",
    # Bakery
    "brown bread": "Bakery",
    "finished products": "Bakery",
    "long life bakery product": "Bakery",
    "pastry": "Bakery",
    "roll products": "Bakery",
    "rolls/buns": "Bakery",
    "semi-finished bread": "Bakery",
    "waffles": "Bakery",
    "white bread": "Bakery",
    "zwieback": "Bakery",
    # Meat, Poultry & Seafood
    "beef": "Meat & Deli",
    "canned fish": "Meat & Deli",
    "chicken": "Meat & Deli",
    "fish": "Meat & Deli",
    "frankfurter": "Meat & Deli",
    "ham": "Meat & Deli",
    "hamburger meat": "Meat & Deli",
    "liver loaf": "Meat & Deli",
    "meat": "Meat & Deli",
    "meat spreads": "Meat & Deli",
    "organic sausage": "Meat & Deli",
    "pork": "Meat & Deli",
    "sausage": "Meat & Deli",
    "turkey": "Meat & Deli",
    # Beverages & Alcohol
    "beverages": "Beverages",
    "bottled beer": "Beverages",
    "bottled water": "Beverages",
    "brandy": "Beverages",
    "canned beer": "Beverages",
    "cocoa drinks": "Beverages",
    "coffee": "Beverages",
    "fruit/vegetable juice": "Beverages",
    "instant coffee": "Beverages",
    "liqueur": "Beverages",
    "liquor": "Beverages",
    "liquor (appetizer)": "Beverages",
    "misc. beverages": "Beverages",
    "prosecco": "Beverages",
    "red/blush wine": "Beverages",
    "rum": "Beverages",
    "soda": "Beverages",
    "sparkling wine": "Beverages",
    "tea": "Beverages",
    "whisky": "Beverages",
    "white wine": "Beverages",
    # Snacks & Sweets
    "cake bar": "Snacks & Sweets",
    "candy": "Snacks & Sweets",
    "chewing gum": "Snacks & Sweets",
    "chocolate": "Snacks & Sweets",
    "chocolate marshmallow": "Snacks & Sweets",
    "cooking chocolate": "Snacks & Sweets",
    "dessert": "Snacks & Sweets",
    "ice cream": "Snacks & Sweets",
    "nut snack": "Snacks & Sweets",
    "nuts/prunes": "Snacks & Sweets",
    "popcorn": "Snacks & Sweets",
    "pudding powder": "Snacks & Sweets",
    "salty snack": "Snacks & Sweets",
    "snack products": "Snacks & Sweets",
    "specialty bar": "Snacks & Sweets",
    "specialty chocolate": "Snacks & Sweets",
    "sweet spreads": "Snacks & Sweets",
    # Pantry, Staples & Frozen
    "artif. sweetener": "Pantry & Frozen",
    "baking powder": "Pantry & Frozen",
    "canned fruit": "Pantry & Frozen",
    "canned vegetables": "Pantry & Frozen",
    "cereals": "Pantry & Frozen",
    "flour": "Pantry & Frozen",
    "frozen chicken": "Pantry & Frozen",
    "frozen dessert": "Pantry & Frozen",
    "frozen fish": "Pantry & Frozen",
    "frozen fruits": "Pantry & Frozen",
    "frozen meals": "Pantry & Frozen",
    "frozen potato products": "Pantry & Frozen",
    "frozen vegetables": "Pantry & Frozen",
    "honey": "Pantry & Frozen",
    "instant food products": "Pantry & Frozen",
    "jam": "Pantry & Frozen",
    "ketchup": "Pantry & Frozen",
    "mayonnaise": "Pantry & Frozen",
    "mustard": "Pantry & Frozen",
    "oil": "Pantry & Frozen",
    "organic products": "Pantry & Frozen",
    "pasta": "Pantry & Frozen",
    "pickled vegetables": "Pantry & Frozen",
    "potato products": "Pantry & Frozen",
    "preservation products": "Pantry & Frozen",
    "ready soups": "Pantry & Frozen",
    "rice": "Pantry & Frozen",
    "salad dressing": "Pantry & Frozen",
    "salt": "Pantry & Frozen",
    "sauces": "Pantry & Frozen",
    "soups": "Pantry & Frozen",
    "specialty fat": "Pantry & Frozen",
    "spices": "Pantry & Frozen",
    "sugar": "Pantry & Frozen",
    "syrup": "Pantry & Frozen",
    "tidbits": "Pantry & Frozen",
    "vinegar": "Pantry & Frozen",
    # Household, Personal Care & Other
    "abrasive cleaner": "Household & Other",
    "baby cosmetics": "Household & Other",
    "bags": "Household & Other",
    "bathroom cleaner": "Household & Other",
    "candles": "Household & Other",
    "cat food": "Household & Other",
    "cleaner": "Household & Other",
    "cling film/bags": "Household & Other",
    "cookware": "Household & Other",
    "decalcifier": "Household & Other",
    "dental care": "Household & Other",
    "detergent": "Household & Other",
    "dish cleaner": "Household & Other",
    "dishes": "Household & Other",
    "dog food": "Household & Other",
    "female sanitary products": "Household & Other",
    "flower (seeds)": "Household & Other",
    "flower soil/fertilizer": "Household & Other",
    "hair spray": "Household & Other",
    "house keeping products": "Household & Other",
    "hygiene articles": "Household & Other",
    "kitchen towels": "Household & Other",
    "kitchen utensil": "Household & Other",
    "light bulbs": "Household & Other",
    "make up remover": "Household & Other",
    "male cosmetics": "Household & Other",
    "napkins": "Household & Other",
    "newspapers": "Household & Other",
    "pet care": "Household & Other",
    "photo/film": "Household & Other",
    "pot plants": "Household & Other",
    "rubbing alcohol": "Household & Other",
    "seasonal products": "Household & Other",
    "shopping bags": "Household & Other",
    "skin care": "Household & Other",
    "soap": "Household & Other",
    "softener": "Household & Other",
    "toilet cleaner": "Household & Other",
}


def assign_customer_segment(total_baskets: int) -> str:
    """Classify customer visit frequency tier."""
    if total_baskets == 1:
        return "Single-Visit (1)"
    if total_baskets <= 4:
        return "Repeat (2-4)"
    return "Frequent (5+)"


def assign_basket_tier(item_count: int) -> str:
    """Classify basket size tier."""
    if item_count == 1:
        return "Single (1)"
    if item_count == 2:
        return "Small (2)"
    if item_count <= 4:
        return "Medium (3-4)"
    return "Large (5+)"


def build_star_schema() -> dict[str, object]:
    """Clean raw retail lines and emit star-schema CSVs and cleaning log."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    raw_df = pd.read_csv(RAW_PATH)
    raw_rows = int(len(raw_df))

    missing_member = int(raw_df["Member_number"].isna().sum())
    missing_date = int(raw_df["Date"].isna().sum())
    missing_item = int(raw_df["itemDescription"].isna().sum())

    df = raw_df.dropna(subset=["Member_number", "Date", "itemDescription"]).copy()
    df["customer_key"] = df["Member_number"].astype(int)
    df["item_name"] = df["itemDescription"].astype(str).str.strip().str.lower()
    df = df[df["item_name"] != ""].copy()

    df["parsed_date"] = pd.to_datetime(df["Date"], format="%d-%m-%Y", errors="coerce")
    invalid_dates = int(df["parsed_date"].isna().sum())
    df = df.dropna(subset=["parsed_date"]).copy()

    df["date_str"] = df["parsed_date"].dt.strftime("%Y-%m-%d")
    df["date_key"] = df["parsed_date"].dt.strftime("%Y%m%d").astype(int)
    df["basket_id"] = df["customer_key"].astype(str) + "_" + df["date_str"]

    exact_duplicate_rows = int(
        df.duplicated(subset=["customer_key", "date_str", "item_name"]).sum()
    )

    # Deduplicate same item appearing multiple times in the same basket while preserving occurrence count
    dedup_df = (
        df.groupby(["basket_id", "customer_key", "date_key", "parsed_date", "item_name"], as_index=False)
        .size()
        .rename(columns={"size": "raw_occurrences"})
    )
    dedup_df["quantity"] = 1
    clean_lines = int(len(dedup_df))

    # Validate category mapping completeness
    unmapped = sorted(set(dedup_df["item_name"]) - set(CATEGORY_MAP.keys()))
    if unmapped:
        raise ValueError(f"Unmapped items found: {unmapped}")

    # 1. dim_date (continuous calendar for Power BI Mark as Date Table)
    all_dates = pd.date_range(df["parsed_date"].min(), df["parsed_date"].max(), freq="D")
    dim_date = pd.DataFrame({"full_date": all_dates})
    dim_date["date_key"] = dim_date["full_date"].dt.strftime("%Y%m%d").astype(int)
    dim_date["year"] = dim_date["full_date"].dt.year
    dim_date["quarter"] = dim_date["full_date"].dt.quarter
    dim_date["quarter_label"] = "Q" + dim_date["quarter"].astype(str) + "-" + dim_date["year"].astype(str)
    dim_date["month_num"] = dim_date["full_date"].dt.month
    dim_date["month_name"] = dim_date["full_date"].dt.strftime("%B")
    dim_date["year_month"] = dim_date["full_date"].dt.strftime("%Y-%m")
    dim_date["day_of_week_num"] = dim_date["full_date"].dt.dayofweek + 1
    dim_date["day_of_week_name"] = dim_date["full_date"].dt.strftime("%A")
    dim_date["is_weekend"] = (dim_date["day_of_week_num"] >= 6).astype(int)
    dim_date["full_date"] = dim_date["full_date"].dt.strftime("%Y-%m-%d")
    dim_date = dim_date[
        [
            "date_key",
            "full_date",
            "year",
            "quarter",
            "quarter_label",
            "month_num",
            "month_name",
            "year_month",
            "day_of_week_num",
            "day_of_week_name",
            "is_weekend",
        ]
    ]

    # 2. dim_items
    total_baskets = int(dedup_df["basket_id"].nunique())
    item_stats = (
        dedup_df.groupby("item_name", as_index=False)["basket_id"]
        .nunique()
        .rename(columns={"basket_id": "basket_frequency"})
        .sort_values("item_name")
        .reset_index(drop=True)
    )
    item_stats["item_key"] = item_stats.index + 1
    item_stats["item_display_name"] = item_stats["item_name"].str.title()
    item_stats["item_category"] = item_stats["item_name"].map(CATEGORY_MAP)
    item_stats["item_support"] = (item_stats["basket_frequency"] / total_baskets).round(6)
    item_stats["is_rare_item_lt10"] = (item_stats["basket_frequency"] < 10).astype(int)
    item_stats["is_rare_item_lt5"] = (item_stats["basket_frequency"] < 5).astype(int)
    dim_items = item_stats[
        [
            "item_key",
            "item_name",
            "item_display_name",
            "item_category",
            "basket_frequency",
            "item_support",
            "is_rare_item_lt10",
            "is_rare_item_lt5",
        ]
    ]

    # 3. dim_customers
    cust_stats = (
        dedup_df.groupby("customer_key", as_index=False)
        .agg(
            total_baskets=("basket_id", "nunique"),
            total_unique_items=("item_name", "count"),
            first_purchase_date=("parsed_date", "min"),
            last_purchase_date=("parsed_date", "max"),
        )
        .sort_values("customer_key")
        .reset_index(drop=True)
    )
    cust_stats["first_purchase_date"] = cust_stats["first_purchase_date"].dt.strftime("%Y-%m-%d")
    cust_stats["last_purchase_date"] = cust_stats["last_purchase_date"].dt.strftime("%Y-%m-%d")
    cust_stats["customer_segment"] = cust_stats["total_baskets"].apply(assign_customer_segment)
    dim_customers = cust_stats

    # 4. dim_baskets
    basket_stats = (
        dedup_df.groupby(["basket_id", "customer_key", "date_key"], as_index=False)
        .agg(
            basket_item_count=("item_name", "count"),
            raw_line_count=("raw_occurrences", "sum"),
        )
        .sort_values(["date_key", "customer_key", "basket_id"])
        .reset_index(drop=True)
    )
    basket_stats["basket_key"] = basket_stats.index + 1
    basket_stats["is_single_item_basket"] = (basket_stats["basket_item_count"] == 1).astype(int)
    basket_stats["basket_size_tier"] = basket_stats["basket_item_count"].apply(assign_basket_tier)
    dim_baskets = basket_stats[
        [
            "basket_key",
            "basket_id",
            "customer_key",
            "date_key",
            "basket_item_count",
            "raw_line_count",
            "is_single_item_basket",
            "basket_size_tier",
        ]
    ]

    # 5. fact_basket_lines
    fact_df = dedup_df.merge(
        dim_baskets[["basket_key", "basket_id"]], on="basket_id", how="left"
    ).merge(dim_items[["item_key", "item_name"]], on="item_name", how="left")
    fact_df = fact_df.sort_values(["date_key", "basket_key", "item_key"]).reset_index(drop=True)
    fact_df["line_key"] = fact_df.index + 1
    fact_basket_lines = fact_df[
        [
            "line_key",
            "basket_key",
            "customer_key",
            "date_key",
            "item_key",
            "quantity",
            "raw_occurrences",
        ]
    ]

    # Save star-schema CSVs
    dim_date.to_csv(PROCESSED_DIR / "dim_date.csv", index=False)
    dim_customers.to_csv(PROCESSED_DIR / "dim_customers.csv", index=False)
    dim_items.to_csv(PROCESSED_DIR / "dim_items.csv", index=False)
    dim_baskets.to_csv(PROCESSED_DIR / "dim_baskets.csv", index=False)
    fact_basket_lines.to_csv(PROCESSED_DIR / "fact_basket_lines.csv", index=False)

    single_baskets = int((dim_baskets["is_single_item_basket"] == 1).sum())
    multi_baskets = int((dim_baskets["is_single_item_basket"] == 0).sum())
    active_dates = int(dedup_df["date_key"].nunique())

    cleaning_log = {
        "raw_rows": raw_rows,
        "missing_member_rows": missing_member,
        "missing_date_rows": missing_date,
        "missing_item_rows": missing_item,
        "invalid_date_rows": invalid_dates,
        "duplicate_basket_item_lines_removed": exact_duplicate_rows,
        "clean_unique_basket_lines": clean_lines,
        "total_baskets": total_baskets,
        "single_item_baskets": single_baskets,
        "multi_item_baskets": multi_baskets,
        "single_item_basket_pct": round(single_baskets / total_baskets * 100, 2),
        "unique_customers": int(len(dim_customers)),
        "unique_items": int(len(dim_items)),
        "rare_items_lt_10_baskets": int((dim_items["is_rare_item_lt10"] == 1).sum()),
        "rare_items_lt_5_baskets": int((dim_items["is_rare_item_lt5"] == 1).sum()),
        "rare_items_eq_1_basket": int((dim_items["basket_frequency"] == 1).sum()),
        "date_range_start": str(dim_date["full_date"].min()),
        "date_range_end": str(dim_date["full_date"].max()),
        "calendar_days_dim_date": int(len(dim_date)),
        "active_transaction_days": active_dates,
        "avg_items_per_basket_clean": round(clean_lines / total_baskets, 4),
        "avg_raw_lines_per_basket": round(raw_rows / total_baskets, 4),
    }

    with open(PROCESSED_DIR / "cleaning_log.json", "w", encoding="utf-8") as fh:
        json.dump(cleaning_log, fh, indent=2)

    return cleaning_log


if __name__ == "__main__":
    summary = build_star_schema()
    print(json.dumps(summary, indent=2))
