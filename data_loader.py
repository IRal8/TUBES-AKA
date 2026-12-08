import os
import glob
import pandas as pd
import streamlit as st


def _cari_file_kaggle_lokal():
    # Kamus Lokal
    pola_prioritas = [
        "amazon_products.csv",
        "amazon_products_part_*.csv",
        "amazon_products_2023_kaggle.csv",
    ]

    # Algoritma: Mencari file dataset Kaggle yang tersedia di folder proyek
    for pola in pola_prioritas:
        daftar_cocok = sorted(glob.glob(pola))
        if daftar_cocok:
            return daftar_cocok[0]

    raise FileNotFoundError(
        "File dataset Kaggle tidak ditemukan di folder proyek. "
        "Letakkan salah satu file asli Kaggle (misalnya amazon_products_part_8.csv atau amazon_products.csv) di folder yang sama dengan app.py."
    )


@st.cache_data(show_spinner="Memuat dataset asli Kaggle...")
def _baca_dan_bersihkan_csv(sumber_file, status_unggahan):
    # Kamus Lokal
    kolom_dibutuhkan = {"asin", "title", "category_name", "category_id", "price", "stars", "reviews"}

    # Algoritma: Membaca kolom relevan dan membersihkan data tidak valid
    df = pd.read_csv(
        sumber_file,
        usecols=lambda c: c in kolom_dibutuhkan,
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

    # Konversi harga ke bilangan bulat positif sebagai bobot (weight) pada 0/1 Knapsack
    df["weight_usd"] = df["price"].round().astype(int).clip(lower=1)
    df["asin"] = df["asin"].astype(str)
    df["title"] = df["title"].astype(str)

    daftar_kolom_akhir = ["asin", "title", "category_name", "price", "weight_usd", "stars", "reviews"]
    return df[daftar_kolom_akhir].reset_index(drop=True)


def muat_dataset_amazon(file_unggahan=None):
    # Algoritma: Memuat dataset dari file unggahan pengguna atau file lokal
    if file_unggahan is not None:
        return _baca_dan_bersihkan_csv(file_unggahan, status_unggahan=True)

    jalur_lokal = _cari_file_kaggle_lokal()
    return _baca_dan_bersihkan_csv(jalur_lokal, status_unggahan=False)


def siapkan_data_skenario(df, ukuran_n, batas_anggaran_w, skenario):
    # Kamus Lokal
    df_subset = df.iloc[:ukuran_n].copy().reset_index(drop=True)

    # Algoritma: Menyesuaikan bobot produk berdasarkan skenario uji (Average, Best, Worst Case)
    if skenario.startswith("Best Case"):
        # Semua harga melebihi kapasitas W sehingga cabang rekursif langsung berhenti di O(n)
        df_subset["weight_usd"] = int(batas_anggaran_w) + 50
    elif skenario.startswith("Worst Case"):
        # Bobot kecil bervariasi agar state memoization terisi padat mendekati batas atas n(W+1)
        batas_bobot_kecil = max(1, min(10, int(batas_anggaran_w) // 5))
        df_subset["weight_usd"] = [(i % batas_bobot_kecil) + 1 for i in range(len(df_subset))]

    daftar_berat = df_subset["weight_usd"].astype(int).tolist()
    daftar_nilai = df_subset["stars"].astype(float).tolist()
    return df_subset, daftar_berat, daftar_nilai


# Alias nama fungsi lama agar tetap kompatibel dengan pemanggilan di app.py
load_amazon_dataset = muat_dataset_amazon
prepare_scenario_data = siapkan_data_skenario