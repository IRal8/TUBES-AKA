import os
import pandas as pd
import numpy as np
from typing import Tuple, List

DEFAULT_CSV_PATH = os.path.join(os.path.dirname(__file__), "amazon_products_2023_kaggle.csv")


def load_amazon_dataset(uploaded_file=None, csv_path: str = DEFAULT_CSV_PATH) -> pd.DataFrame:
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_csv(csv_path)

    required_cols = {"title", "price", "stars"}
    if not required_cols.issubset(set(df.columns)):
        raise ValueError(f"Dataset harus memiliki kolom: {required_cols}")

    df = df.dropna(subset=["title", "price", "stars"]).copy()
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["stars"] = pd.to_numeric(df["stars"], errors="coerce")
    df = df[(df["price"] > 0.0) & (df["stars"] > 0.0)].copy()

    if "category_name" not in df.columns:
        if "category_id" in df.columns:
            df["category_name"] = "Category #" + df["category_id"].astype(str)
        else:
            df["category_name"] = "General Retail"

    if "asin" not in df.columns:
        df["asin"] = [f"PROD-{i+1:05d}" for i in range(len(df))]

    df["weight_usd"] = np.maximum(1, np.round(df["price"]).astype(int))
    df = df.reset_index(drop=True)
    return df


def prepare_scenario_data(
    df: pd.DataFrame,
    n: int,
    budget_w: int,
    scenario: str = "Average Case (Data Asli Kaggle)"
) -> Tuple[pd.DataFrame, List[int], List[float]]:
    n = min(n, len(df))

    if scenario == "Best Case (Harga > Anggaran)":
        subset = df.sort_values(by="weight_usd", ascending=False).head(n).copy()
        if (subset["weight_usd"] <= budget_w).any():
            subset["weight_usd"] = budget_w + np.arange(1, len(subset) + 1)
    elif scenario == "Worst Case (Harga Kecil & Padat State)":
        subset = df.sort_values(by=["weight_usd", "stars"], ascending=[True, False]).head(n).copy()
    else:
        subset = df.head(n).copy()

    subset = subset.reset_index(drop=True)
    weights = subset["weight_usd"].astype(int).tolist()
    values = subset["stars"].astype(float).tolist()
    return subset, weights, values
