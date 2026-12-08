import os
import glob
import pandas as pd
import streamlit as st


def _find_local_kaggle_file() -> str:
    # Prioritaskan file asli dari Kaggle (archive / amazon_products_parts)
    priority_patterns = [
        "amazon_products.csv",
        "amazon_products_part_*.csv",
        "amazon_products_2023_kaggle.csv",
    ]
    for pattern in priority_patterns:
        matches = sorted(glob.glob(pattern))
        if matches:
            return matches[0]
    raise FileNotFoundError(
        "File dataset Kaggle tidak ditemukan di folder proyek. "
        "Letakkan salah satu file asli Kaggle (misalnya amazon_products_part_8.csv atau amazon_products.csv) di folder yang sama dengan app.py."
    )


@st.cache_data(show_spinner="Memuat dataset asli Kaggle...")
def _read_and_clean_csv(file_source, is_uploaded: bool) -> pd.DataFrame:
    # Baca kolom yang dibutuhkan agar hemat memori meskipun file puluhan/ratusan MB
    usecols_candidates = {"asin", "title", "category_name", "category_id", "price", "stars", "reviews"}
    df = pd.read_csv(
        file_source,
        usecols=lambda c: c in usecols_candidates,
        low_memory=False
    )

    df = df.dropna(subset=["asin", "title", "price", "stars"]).copy()
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["stars"] = pd.to_numeric(df["stars"], errors="coerce")
    df = df[(df["price"] > 0) & (df["stars"] > 0)].copy()

    if "category_name" not in df.columns:
        if "category_id" in df.columns:
            df["category_name"] = "Category " + df["category_id"].fillna(0).astype(int).astype(str)
        else:
            df["category_name"] = "General"
    else:
        df["category_name"] = df["category_name"].fillna("General").astype(str)

    if "reviews" not in df.columns:
        df["reviews"] = 0
    else:
        df["reviews"] = pd.to_numeric(df["reviews"], errors="coerce").fillna(0).astype(int)

    df["weight_usd"] = df["price"].round().astype(int).clip(lower=1)
    df["asin"] = df["asin"].astype(str)
    df["title"] = df["title"].astype(str)

    cols = ["asin", "title", "category_name", "price", "weight_usd", "stars", "reviews"]
    return df[cols].reset_index(drop=True)


def load_amazon_dataset(uploaded_file=None) -> pd.DataFrame:
    if uploaded_file is not None:
        return _read_and_clean_csv(uploaded_file, is_uploaded=True)
    local_path = _find_local_kaggle_file()
    return _read_and_clean_csv(local_path, is_uploaded=False)


def prepare_scenario_data(df: pd.DataFrame, n: int, budget_w: int, scenario: str):
    subset = df.iloc[:n].copy().reset_index(drop=True)

    if scenario.startswith("Best Case"):
        subset["weight_usd"] = int(budget_w) + 50
    elif scenario.startswith("Worst Case"):
        max_small = max(1, min(10, int(budget_w) // 5))
        subset["weight_usd"] = [(i % max_small) + 1 for i in range(len(subset))]

    weights = subset["weight_usd"].astype(int).tolist()
    values = subset["stars"].astype(float).tolist()
    return subset, weights, values
