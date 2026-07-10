import re
from datetime import datetime, timezone

import pandas as pd

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def clean_price(raw_value):
    if not raw_value:
        return None
    match = re.search(r"[\d.]+", raw_value.replace(",", ""))
    if not match:
        return None
    return float(match.group())


def clean_stock_count(raw_value):
    if not raw_value:
        return None
    match = re.search(r"\((\d+)\s*available\)", raw_value)
    return int(match.group(1)) if match else None


def clean_availability(raw_value):
    if not raw_value:
        return None
    return "In stock" if "in stock" in raw_value.lower() else "Out of stock"


def clean_rating(raw_value):
    return RATING_MAP.get(raw_value)


def build_dataframe(raw_records: list[dict]) -> pd.DataFrame:
    if not raw_records:
        return pd.DataFrame()

    df = pd.DataFrame(raw_records)

    df["product_name"] = df["product_name"].str.strip()
    df = df[df["product_name"].notna() & (df["product_name"] != "")]

    df["price"] = pd.to_numeric(df["price_raw"].apply(clean_price), errors="coerce")
    df["availability"] = df["detail_availability_raw"].apply(clean_availability)
    df["stock_count"] = pd.to_numeric(
        df["detail_availability_raw"].apply(clean_stock_count), errors="coerce"
    ).astype("Int64")
    df["rating"] = pd.to_numeric(df["rating_raw"].apply(clean_rating), errors="coerce").astype("Int64")
    df["description"] = df["description"].fillna("").str.strip().replace("", None)
    df["category"] = df["category"].fillna("Unknown")

    df = df[df["upc"].notna()]
    df = df.drop_duplicates(subset=["upc"])

    df["scraped_at"] = datetime.now(timezone.utc)

    return df[[
        "upc",
        "product_name",
        "price",
        "availability",
        "stock_count",
        "rating",
        "category",
        "description",
        "product_url",
        "scraped_at",
    ]]
