"""
Cafe Sales Data Cleaning
Author: Prakas Shrestha

Cleans the Kaggle "Cafe Sales - Dirty Data for Cleaning Training" dataset.

Usage (run from the project root):
    python src/clean_cafe.py
    python src/clean_cafe.py --input data/raw/new_file.csv --output data/clean/new_clean.csv
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

RAW_PATH = "data/raw/dirty_cafe_sales.csv"
CLEAN_PATH = "data/clean/clean_cafe_sales.csv"

PLACEHOLDERS = ["ERROR", "UNKNOWN", ""]
NUM_COLS = ["Quantity", "Price Per Unit", "Total Spent"]
CAT_COLS = ["Item", "Payment Method", "Location"]


def load_data(path):
    """Load the raw CSV file."""
    return pd.read_csv(path)


def count_missing(df):
    """Count NaN values plus placeholder / Unknown labels per column."""
    return df.isna().sum() + df.isin(PLACEHOLDERS + ["Unknown"]).sum()


def standardize_invalid(df):
    """Step 3.1: convert ERROR, UNKNOWN and empty strings to NaN."""
    return df.replace(PLACEHOLDERS, np.nan)


def fix_types(df):
    """Step 3.2: convert numeric and date columns to the correct types."""
    for col in NUM_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["Transaction Date"] = pd.to_datetime(df["Transaction Date"], errors="coerce")
    return df


def fill_price_from_item(df):
    """Step 3.3: each item has one fixed price, so fill price from item."""
    item_price = (
        df.dropna(subset=["Item", "Price Per Unit"])
        .groupby("Item")["Price Per Unit"]
        .first()
    )
    df["Price Per Unit"] = df["Price Per Unit"].fillna(df["Item"].map(item_price))
    return df


def fill_with_formula(df):
    """Step 3.4: use Total = Quantity x Price to recover the third value."""
    df["Total Spent"] = df["Total Spent"].fillna(df["Quantity"] * df["Price Per Unit"])
    df["Quantity"] = df["Quantity"].fillna(df["Total Spent"] / df["Price Per Unit"])
    df["Price Per Unit"] = df["Price Per Unit"].fillna(df["Total Spent"] / df["Quantity"])
    return df


def fill_item_from_price(df):
    """Step 3.5: fill item only where the price belongs to exactly one item."""
    price_items = (
        df.dropna(subset=["Item", "Price Per Unit"])
        .groupby("Price Per Unit")["Item"]
        .unique()
    )
    unique_price = {price: items[0] for price, items in price_items.items() if len(items) == 1}
    df["Item"] = df["Item"].fillna(df["Price Per Unit"].map(unique_price))
    return df


def handle_remaining(df):
    """Step 3.6: label unknown categories and drop rows without a reliable amount."""
    df[CAT_COLS] = df[CAT_COLS].fillna("Unknown")
    df = df.dropna(subset=NUM_COLS).copy()
    df["Quantity"] = df["Quantity"].round().astype(int)
    return df


def clean(raw):
    """Run all cleaning steps in order."""
    df = raw.copy()
    df = standardize_invalid(df)
    df = fix_types(df)
    df = fill_price_from_item(df)
    df = fill_with_formula(df)
    df = fill_item_from_price(df)
    df = handle_remaining(df)
    return df


def validate(df):
    """Step 4: check consistency of the cleaned data."""
    math_ok = np.isclose(df["Quantity"] * df["Price Per Unit"], df["Total Spent"])
    print(f"Total = Qty x Price: {math_ok.mean():.1%} of rows OK")
    print("Duplicate Transaction IDs:", df["Transaction ID"].duplicated().sum())
    print("Quantity range:", df["Quantity"].min(), "-", df["Quantity"].max())
    print("Price values:", sorted(float(p) for p in df["Price Per Unit"].unique()))


def main():
    parser = argparse.ArgumentParser(description="Clean cafe sales data.")
    parser.add_argument("--input", default=RAW_PATH, help="Path to the raw CSV file")
    parser.add_argument("--output", default=CLEAN_PATH, help="Path to save the clean CSV file")
    args = parser.parse_args()

    raw = load_data(args.input)
    clean_df = clean(raw)

    print(f"Rows: {len(raw)} -> {len(clean_df)} ({len(raw) - len(clean_df)} dropped)\n")
    print(pd.DataFrame({"Before": count_missing(raw), "After": count_missing(clean_df)}), "\n")
    validate(clean_df)

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    clean_df.to_csv(args.output, index=False)
    print(f"\nSaved: {args.output}")


if __name__ == "__main__":
    main()
