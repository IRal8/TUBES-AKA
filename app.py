import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from data_loader import load_amazon_dataset, prepare_scenario_data
from knapsack_algo import measure_execution

st.set_page_config(
    page_title="0/1 Knapsack - Analisis Kompleksitas Algoritma",
    layout="wide"
)

st.title("Optimasi Paket Bundling Promo E-Commerce (0/1 Knapsack)")
st.caption("Tugas Besar Analisis Kompleksitas Algoritma | Dataset: Amazon Products Dataset 2023 (Kaggle)")

if "manual_items" not in st.session_state:
    st.session_state.manual_items = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None

with st.sidebar:
    st.header("Parameter Input")

    uploaded_csv = st.file_uploader(
        "Upload Dataset CSV (Opsional)",
        type=["csv"],
        help="Biarkan kosong untuk menggunakan data default Amazon Products 2023."
    )

    try:
        df_base = load_amazon_dataset(uploaded_csv)
    except Exception as e:
        st.error(f"Gagal membaca dataset: {e}")
        st.stop()

    if st.session_state.manual_items:
        df_manual = pd.DataFrame(st.session_state.manual_items)
        df_raw = pd.concat([df_manual, df_base], ignore_index=True)
    else:
        df_raw = df_base

    with st.form("form_knapsack"):
        search_keyword = st.text_input(
            "Cari Produk (Opsional)",
            placeholder="Ketik kata kunci nama produk..."
        )

        categories = ["Semua Kategori"] + sorted(df_raw["category_name"].unique().tolist())
        selected_cat = st.selectbox("Kategori Produk", categories)

        algo_mode = st.radio(
            "Pilih Algoritma",
            [
                "Iteratif & Rekursif (Bandingkan)",
                "Iteratif",
                "Rekursif"
            ]
        )

        budget_w = st.number_input(
            "Batas Anggaran W (USD)",
            min_value=10,
            max_value=2000,
            value=150,
            step=10
        )

        input_n = st.number_input(
            "Jumlah Produk / Input Size (n)",
            min_value=1,
            max_value=len(df_raw),
            value=min(100, len(df_raw)),
            step=10
        )

        scenario = st.selectbox(
            "Skenario Pengujian",
            [
                "Average Case (Data Asli Kaggle)",
                "Best Case (Harga > Anggaran)",
                "Worst Case (Harga Kecil & Padat State)"
            ]
        )

        custom_sizes_str = st.text_input(
            "Variasi Input Size untuk Grafik",
            value="10, 25, 50, 100, 200, 400, 600, 800, 1000"
        )

        repeats = st.number_input(
            "Jumlah Pengulangan Uji",
            min_value=1,
            max_value=10,
            value=3,
            step=1
        )

        submitted = st.form_submit_button("Hitung & Bandingkan", use_container_width=True)

# Selalu tampilkan daftar item dataset Kaggle di halaman utama agar mudah dicek saat presentasi
st.subheader(f"Daftar Item Dataset Amazon Kaggle ({len(df_raw):,} Produk Tersedia)")
with st.expander("Lihat Daftar Nama Item Dataset Kaggle (Buka/Tutup)", expanded=True):
    preview_df = df_raw[["asin", "title", "category_name", "price", "weight_usd", "stars"]].copy()
    preview_df.columns = ["ASIN", "Nama Produk", "Kategori", "Harga ($)", "Weight DP ($)", "Rating"]
    st.dataframe(preview_df, use_container_width=True, height=250, hide_index=True)

with st.expander("Tambah Data Produk Manual (Opsional)", expanded=False):
    c1, c2, c3, c4 = st.columns([2.5, 1, 1, 1])
    with c1:
        m_title = st.text_input("Nama Produk", placeholder="Contoh: Mouse Wireless Logitech")
    with c2:
        m_price = st.number_input("Harga ($)", min_value=1.0, max_value=1000.0, value=25.0, step=1.0)
    with c3:
        m_stars = st.number_input("Rating (1-5)", min_value=1.0, max_value=5.0, value=4.5, step=0.1)
    with c4:
        st.write("")
        st.write("")
        if st.button("Tambah", use_container_width=True):
            if m_title.strip():
                idx_new = len(st.session_state.manual_items) + 1
                st.session_state.manual_items.append({
                    "asin": f"MANUAL-{idx_new:03d}",
                    "title": m_title.strip(),
                    "category_name": "Manual",
                    "price": float(m_price),
                    "weight_usd": max(1, int(round(m_price))),
                    "stars": float(m_stars),
                    "reviews": 1
                })
                st.success(f"Produk '{m_title.strip()}' ditambahkan. Tekan tombol 'Hitung & Bandingkan' di panel kiri.")
            else:
                st.warning("Nama produk tidak boleh kosong.")

    if st.session_state.manual_items:
        st.dataframe(
            pd.DataFrame(st.session_state.manual_items)[["asin", "title", "price", "stars"]],
            use_container_width=True,
            hide_index=True
        )
        if st.button("Reset Data Manual"):
            st.session_state.manual_items = []
            st.rerun()

if submitted:
    df_filtered = df_raw.copy()
    if selected_cat != "Semua Kategori":
        df_filtered = df_filtered[df_filtered["category_name"] == selected_cat]

    if search_keyword.strip():
        df_filtered = df_filtered[
            df_filtered["title"].str.contains(search_keyword.strip(), case=False, na=False)
        ]

    df_filtered = df_filtered.reset_index(drop=True)
    max_available_n = len(df_filtered)

    if max_available_n == 0:
        st.warning(f"Produk dengan kata kunci '{search_keyword}' tidak ditemukan.")
        st.session_state.last_result = None
    else:
        effective_n = min(int(input_n), max_available_n)
        subset_main, weights_main, values_main = prepare_scenario_data(
            df_filtered, effective_n, int(budget_w), scenario
        )

        res_iter_main = None
        res_rec_main = None

        if algo_mode in ["Iteratif & Rekursif (Bandingkan)", "Iteratif"]:
            res_iter_main = measure_execution("Iteratif", weights_main, values_main, int(budget_w), repeats=int(repeats))

        if algo_mode in ["Iteratif & Rekursif (Bandingkan)", "Rekursif"]:
            res_rec_main = measure_execution("Rekursif", weights_main, values_main, int(budget_w), repeats=int(repeats))

        try:
            input_sizes = sorted(list({
                int(x.strip()) for x in custom_sizes_str.split(",")
                if x.strip().isdigit() and 1 <= int(x.strip()) <= max_available_n
            }))
            if not input_sizes:
                input_sizes = [min(10, max_available_n), max_available_n]
        except Exception:
            input_sizes = [min(10, max_available_n), max_available_n]

        benchmark_rows = []
        progress = st.progress(0)
        for idx, size_n in enumerate(input_sizes):
            _, w_list, v_list = prepare_scenario_data(df_filtered, size_n, int(budget_w), scenario)
            row_data = {
                "Input Size (n)": size_n,
                "Anggaran (W)": int(budget_w),
                "n x W": size_n * int(budget_w),
            }
            if algo_mode in ["Iteratif & Rekursif (Bandingkan)", "Iteratif"]:
                r_it = measure_execution("Iteratif", w_list, v_list, int(budget_w), repeats=int(repeats))
                row_data["Iteratif (ms)"] = round(r_it["time_ms"], 5)
                row_data["Operasi Iteratif"] = r_it["operations"]
                row_data["Total Rating"] = r_it["max_rating"]

            if algo_mode in ["Iteratif & Rekursif (Bandingkan)", "Rekursif"]:
                r_rc = measure_execution("Rekursif", w_list, v_list, int(budget_w), repeats=int(repeats))
                row_data["Rekursif (ms)"] = round(r_rc["time_ms"], 5)
                row_data["Panggilan Rekursif"] = r_rc["operations"]
                row_data["Total Rating"] = r_rc["max_rating"]

            if "Iteratif (ms)" in row_data and "Rekursif (ms)" in row_data and row_data["Iteratif (ms)"] > 0:
                row_data["Rasio (Rekursif/Iteratif)"] = round(row_data["Rekursif (ms)"] / row_data["Iteratif (ms)"], 2)

            benchmark_rows.append(row_data)
            progress.progress((idx + 1) / len(input_sizes))
        progress.empty()

        st.session_state.last_result = {
            "effective_n": effective_n,
            "budget_w": int(budget_w),
            "scenario": scenario,
            "subset_main": subset_main,
            "res_iter": res_iter_main,
            "res_rec": res_rec_main,
            "df_bench": pd.DataFrame(benchmark_rows)
        }

st.divider()
if st.session_state.last_result is None:
    st.info("Atur parameter di panel sebelah kiri, lalu klik tombol 'Hitung & Bandingkan' untuk menjalankan algoritma 0/1 Knapsack.")
else:
    data_res = st.session_state.last_result
    st.subheader(f"Hasil Pengujian (n = {data_res['effective_n']} | W = ${data_res['budget_w']} | {data_res['scenario']})")

    ref_res = data_res["res_iter"] if data_res["res_iter"] is not None else data_res["res_rec"]
    picked_df = data_res["subset_main"].iloc[ref_res["selected_indices"]].copy()
    total_cost = int(picked_df["weight_usd"].sum()) if not picked_df.empty else 0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Rating Maksimal", f"{ref_res['max_rating']:.2f}")
    m2.metric("Total Harga Bundling", f"${total_cost} / ${data_res['budget_w']}")
    if data_res["res_iter"]:
        m3.metric("Waktu Iteratif", f"{data_res['res_iter']['time_ms']:.4f} ms")
    else:
        m3.metric("Waktu Iteratif", "-")
    if data_res["res_rec"]:
        m4.metric("Waktu Rekursif", f"{data_res['res_rec']['time_ms']:.4f} ms")
    else:
        m4.metric("Waktu Rekursif", "-")

    st.markdown("**Daftar Produk Terpilih dalam Paket Bundling**")
    if picked_df.empty:
        st.write("Tidak ada produk yang memenuhi batas anggaran.")
    else:
        display_bundle = picked_df[["asin", "title", "category_name", "price", "weight_usd", "stars"]].copy()
        display_bundle.columns = ["ASIN", "Nama Produk", "Kategori", "Harga ($)", "Weight ($)", "Rating"]
        st.dataframe(display_bundle, use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("Perbandingan Running Time Iteratif vs Rekursif")

    df_bench = data_res["df_bench"]

    fig = go.Figure()
    if "Iteratif (ms)" in df_bench.columns:
        fig.add_trace(go.Scatter(
            x=df_bench["Input Size (n)"],
            y=df_bench["Iteratif (ms)"],
            mode="lines+markers",
            name="Iteratif O(n·W)",
            line=dict(color="#1D4ED8", width=2.5)
        ))
    if "Rekursif (ms)" in df_bench.columns:
        fig.add_trace(go.Scatter(
            x=df_bench["Input Size (n)"],
            y=df_bench["Rekursif (ms)"],
            mode="lines+markers",
            name="Rekursif O(n·W)",
            line=dict(color="#DC2626", width=2.5, dash="dash")
        ))

    fig.update_layout(
        xaxis_title="Ukuran Masukan (n)",
        yaxis_title="Running Time (ms)",
        template="plotly_white",
        hovermode="x unified"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("**Tabel Hasil Perbandingan Running Time**")
    st.dataframe(df_bench, use_container_width=True, hide_index=True)
    csv_export = df_bench.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Tabel (.CSV)",
        data=csv_export,
        file_name="hasil_benchmark_knapsack.csv",
        mime="text/csv"
    )
