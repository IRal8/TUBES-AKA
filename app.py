import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from data_loader import load_amazon_dataset, prepare_scenario_data
from knapsack_algo import ukur_eksekusi

st.set_page_config(
    page_title="0/1 Knapsack - Analisis Kompleksitas Algoritma",
    layout="wide"
)

st.title("Optimasi Paket Bundling Promo E-Commerce (0/1 Knapsack)")
st.caption("Tugas Besar Analisis Kompleksitas Algoritma | Dataset: Amazon Products Dataset 2023 (Kaggle)")

# Inisialisasi session state
if "daftar_item_manual" not in st.session_state:
    st.session_state.daftar_item_manual = []

if "hasil_terakhir" not in st.session_state:
    st.session_state.hasil_terakhir = None

with st.sidebar:
    st.header("Parameter Input")

    file_csv_unggahan = st.file_uploader(
        "Upload Dataset CSV (Opsional)",
        type=["csv"],
        help="Biarkan kosong untuk menggunakan data default Amazon Products 2023."
    )

    try:
        df_dasar = load_amazon_dataset(file_csv_unggahan)
    except Exception as kesalahan:
        st.error(f"Gagal membaca dataset: {kesalahan}")
        st.stop()

    if st.session_state.daftar_item_manual:
        df_manual = pd.DataFrame(st.session_state.daftar_item_manual)
        df_mentah = pd.concat([df_manual, df_dasar], ignore_index=True)
    else:
        df_mentah = df_dasar

    with st.form("form_knapsack"):
        kata_kunci_cari = st.text_input(
            "Cari Produk (Opsional)",
            placeholder="Ketik kata kunci nama produk..."
        )

        daftar_kategori = ["Semua Kategori"] + sorted(df_mentah["category_name"].unique().tolist())
        kategori_terpilih = st.selectbox("Kategori Produk", daftar_kategori)

        mode_algoritma = st.radio(
            "Pilih Algoritma",
            [
                "Iteratif & Rekursif (Bandingkan)",
                "Iteratif",
                "Rekursif"
            ]
        )

        batas_anggaran_w = st.number_input(
            "Batas Anggaran W (USD)",
            min_value=10,
            max_value=2000,
            value=150,
            step=10
        )

        jumlah_produk_n = st.number_input(
            "Jumlah Produk / Input Size (n)",
            min_value=1,
            max_value=len(df_mentah),
            value=min(100, len(df_mentah)),
            step=10
        )

        skenario_uji = st.selectbox(
            "Skenario Pengujian",
            [
                "Average Case (Data Asli Kaggle)",
                "Best Case (Harga > Anggaran)",
                "Worst Case (Harga Kecil & Padat State)"
            ]
        )

        teks_variasi_n = st.text_input(
            "Variasi Input Size untuk Grafik",
            value="10, 25, 50, 100, 200, 400, 600, 800, 1000"
        )

        jumlah_pengulangan = st.number_input(
            "Jumlah Pengulangan Uji",
            min_value=1,
            max_value=10,
            value=3,
            step=1
        )

        tombol_hitung_ditekan = st.form_submit_button("Hitung & Bandingkan", use_container_width=True)

# Tampilkan daftar item dataset Kaggle di halaman utama
st.subheader(f"Daftar Item Dataset Amazon Kaggle ({len(df_mentah):,} Produk Tersedia)")
with st.expander("Lihat Daftar Nama Item Dataset Kaggle (Buka/Tutup)", expanded=True):
    df_pratinjau = df_mentah[["asin", "title", "category_name", "price", "weight_usd", "stars"]].copy()
    df_pratinjau.columns = ["ASIN", "Nama Produk", "Kategori", "Harga ($)", "Weight DP ($)", "Rating"]
    st.dataframe(df_pratinjau, use_container_width=True, height=250, hide_index=True)

with st.expander("Tambah Data Produk Manual (Opsional)", expanded=False):
    kolom_1, kolom_2, kolom_3, kolom_4 = st.columns([2.5, 1, 1, 1])
    with kolom_1:
        nama_produk_baru = st.text_input("Nama Produk", placeholder="Contoh: Mouse Wireless Logitech")
    with kolom_2:
        harga_produk_baru = st.number_input("Harga ($)", min_value=1.0, max_value=1000.0, value=25.0, step=1.0)
    with kolom_3:
        rating_produk_baru = st.number_input("Rating (1-5)", min_value=1.0, max_value=5.0, value=4.5, step=0.1)
    with kolom_4:
        st.write("")
        st.write("")
        if st.button("Tambah", use_container_width=True):
            if nama_produk_baru.strip():
                indeks_baru = len(st.session_state.daftar_item_manual) + 1
                st.session_state.daftar_item_manual.append({
                    "asin": f"MANUAL-{indeks_baru:03d}",
                    "title": nama_produk_baru.strip(),
                    "category_name": "Manual",
                    "price": float(harga_produk_baru),
                    "weight_usd": max(1, int(round(harga_produk_baru))),
                    "stars": float(rating_produk_baru),
                    "reviews": 1
                })
                st.success(f"Produk '{nama_produk_baru.strip()}' ditambahkan. Tekan tombol 'Hitung & Bandingkan' di panel kiri.")
            else:
                st.warning("Nama produk tidak boleh kosong.")

if st.session_state.daftar_item_manual:
    st.dataframe(
        pd.DataFrame(st.session_state.daftar_item_manual)[["asin", "title", "price", "stars"]],
        use_container_width=True,
        hide_index=True
    )
    if st.button("Reset Data Manual"):
        st.session_state.daftar_item_manual = []
        st.rerun()

if tombol_hitung_ditekan:
    df_tersaring = df_mentah.copy()
    if kategori_terpilih != "Semua Kategori":
        df_tersaring = df_tersaring[df_tersaring["category_name"] == kategori_terpilih]

    if kata_kunci_cari.strip():
        df_tersaring = df_tersaring[
            df_tersaring["title"].str.contains(kata_kunci_cari.strip(), case=False, na=False)
        ]

    df_tersaring = df_tersaring.reset_index(drop=True)
    maks_produk_tersedia = len(df_tersaring)

    if maks_produk_tersedia == 0:
        st.warning(f"Produk dengan kata kunci '{kata_kunci_cari}' tidak ditemukan.")
        st.session_state.hasil_terakhir = None
    else:
        ukuran_n_efektif = min(int(jumlah_produk_n), maks_produk_tersedia)
        df_subset_utama, daftar_berat_utama, daftar_nilai_utama = prepare_scenario_data(
            df_tersaring, ukuran_n_efektif, int(batas_anggaran_w), skenario_uji
        )

        hasil_iteratif_utama = None
        hasil_rekursif_utama = None

        if mode_algoritma in ["Iteratif & Rekursif (Bandingkan)", "Iteratif"]:
            hasil_iteratif_utama = ukur_eksekusi(
                "Iteratif", daftar_berat_utama, daftar_nilai_utama, int(batas_anggaran_w), int(jumlah_pengulangan)
            )

        if mode_algoritma in ["Iteratif & Rekursif (Bandingkan)", "Rekursif"]:
            hasil_rekursif_utama = ukur_eksekusi(
                "Rekursif", daftar_berat_utama, daftar_nilai_utama, int(batas_anggaran_w), int(jumlah_pengulangan)
            )

        try:
            daftar_ukuran_n = sorted(list({
                int(x.strip()) for x in teks_variasi_n.split(",")
                if x.strip().isdigit() and 1 <= int(x.strip()) <= maks_produk_tersedia
            }))
            if not daftar_ukuran_n:
                daftar_ukuran_n = [min(10, maks_produk_tersedia), maks_produk_tersedia]
        except Exception:
            daftar_ukuran_n = [min(10, maks_produk_tersedia), maks_produk_tersedia]

        baris_pengujian = []
        bilah_progres = st.progress(0)

        for idx, ukuran_n in enumerate(daftar_ukuran_n):
            _, daftar_berat, daftar_nilai = prepare_scenario_data(
                df_tersaring, ukuran_n, int(batas_anggaran_w), skenario_uji
            )
            data_baris = {
                "Input Size (n)": ukuran_n,
                "Anggaran (W)": int(batas_anggaran_w),
                "Batas Atas n(W+1)": ukuran_n * (int(batas_anggaran_w) + 1),
            }

            if mode_algoritma in ["Iteratif & Rekursif (Bandingkan)", "Iteratif"]:
                hasil_it = ukur_eksekusi(
                    "Iteratif", daftar_berat, daftar_nilai, int(batas_anggaran_w), int(jumlah_pengulangan)
                )
                data_baris["Iteratif (ms)"] = round(hasil_it["time_ms"], 5)
                data_baris["Operasi Iteratif"] = hasil_it["operations"]
                data_baris["c_op Iteratif (ns)"] = hasil_it["time_per_op_ns"]
                data_baris["Total Rating"] = hasil_it["max_rating"]

            if mode_algoritma in ["Iteratif & Rekursif (Bandingkan)", "Rekursif"]:
                hasil_rek = ukur_eksekusi(
                    "Rekursif", daftar_berat, daftar_nilai, int(batas_anggaran_w), int(jumlah_pengulangan)
                )
                data_baris["Rekursif (ms)"] = round(hasil_rek["time_ms"], 5)
                data_baris["Operasi Rekursif"] = hasil_rek["operations"]
                data_baris["c_op Rekursif (ns)"] = hasil_rek["time_per_op_ns"]
                data_baris["Total Rating"] = hasil_rek["max_rating"]

            if "Iteratif (ms)" in data_baris and "Rekursif (ms)" in data_baris and data_baris["Iteratif (ms)"] > 0:
                data_baris["Rasio (Rekursif/Iteratif)"] = round(
                    data_baris["Rekursif (ms)"] / data_baris["Iteratif (ms)"], 2
                )

            baris_pengujian.append(data_baris)
            bilah_progres.progress((idx + 1) / len(daftar_ukuran_n))

        bilah_progres.empty()

        st.session_state.hasil_terakhir = {
            "effective_n": ukuran_n_efektif,
            "budget_w": int(batas_anggaran_w),
            "scenario": skenario_uji,
            "subset_main": df_subset_utama,
            "res_iter": hasil_iteratif_utama,
            "res_rec": hasil_rekursif_utama,
            "df_bench": pd.DataFrame(baris_pengujian)
        }

st.divider()
if st.session_state.hasil_terakhir is None:
    st.info("Atur parameter di panel sebelah kiri, lalu klik tombol 'Hitung & Bandingkan' untuk menjalankan algoritma 0/1 Knapsack.")
else:
    hasil_terakhir = st.session_state.hasil_terakhir
    st.subheader(f"Hasil Pengujian (n = {hasil_terakhir['effective_n']} | W = ${hasil_terakhir['budget_w']} | {hasil_terakhir['scenario']})")

    hasil_acuan = hasil_terakhir["res_iter"] if hasil_terakhir["res_iter"] is not None else hasil_terakhir["res_rec"]
    df_terpilih = hasil_terakhir["subset_main"].iloc[hasil_acuan["selected_indices"]].copy()
    total_harga = int(df_terpilih["weight_usd"].sum()) if not df_terpilih.empty else 0

    # Baris Metrik 1: Hasil Optimasi & Running Time
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Rating Maksimal", f"{hasil_acuan['max_rating']:.2f}")
    m2.metric("Total Harga Bundling", f"${total_harga} / ${hasil_terakhir['budget_w']}")
    if hasil_terakhir["res_iter"]:
        m3.metric("Waktu Iteratif", f"{hasil_terakhir['res_iter']['time_ms']:.4f} ms")
    else:
        m3.metric("Waktu Iteratif", "-")
    if hasil_terakhir["res_rec"]:
        m4.metric("Waktu Rekursif", f"{hasil_terakhir['res_rec']['time_ms']:.4f} ms")
    else:
        m4.metric("Waktu Rekursif", "-")

    # Baris Metrik 2: Analisis Kompleksitas Algoritma (Operasi Dasar & Konstanta c_op)
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Batas Atas Teoretis n(W+1)", f"{hasil_acuan['theoretical_upper_bound']:,}")
    if hasil_terakhir["res_iter"]:
        k2.metric(
            "Operasi Dasar Iteratif",
            f"{hasil_terakhir['res_iter']['operations']:,}",
            f"c_op: {hasil_terakhir['res_iter']['time_per_op_ns']} ns/op",
            delta_color="off"
        )
    else:
        k2.metric("Operasi Dasar Iteratif", "-")
    if hasil_terakhir["res_rec"]:
        k3.metric(
            "Operasi Dasar Rekursif",
            f"{hasil_terakhir['res_rec']['operations']:,}",
            f"c_op: {hasil_terakhir['res_rec']['time_per_op_ns']} ns/op",
            delta_color="off"
        )
    else:
        k3.metric("Operasi Dasar Rekursif", "-")
    k4.metric("Kelas Kompleksitas", hasil_acuan["complexity_class"])

    st.markdown("**Daftar Produk Terpilih dalam Paket Bundling**")
    if df_terpilih.empty:
        st.write("Tidak ada produk yang memenuhi batas anggaran.")
    else:
        df_tampilan_bundling = df_terpilih[["asin", "title", "category_name", "price", "weight_usd", "stars"]].copy()
        df_tampilan_bundling.columns = ["ASIN", "Nama Produk", "Kategori", "Harga ($)", "Weight ($)", "Rating"]
        st.dataframe(df_tampilan_bundling, use_container_width=True, hide_index=True)

    st.divider()
    if hasil_terakhir["res_iter"] is not None and hasil_terakhir["res_rec"] is not None:
        judul_grafik = "Perbandingan Running Time Iteratif vs Rekursif"
        judul_tabel = "Tabel Hasil Perbandingan Running Time"
    elif hasil_terakhir["res_iter"] is not None:
        judul_grafik = "Analisis Running Time Algoritma Iteratif"
        judul_tabel = "Tabel Hasil Pengujian Running Time (Iteratif)"
    else:
        judul_grafik = "Analisis Running Time Algoritma Rekursif"
        judul_tabel = "Tabel Hasil Pengujian Running Time (Rekursif)"

    st.subheader(judul_grafik)

    df_pengujian = hasil_terakhir["df_bench"]

    grafik_perbandingan = go.Figure()
    if "Iteratif (ms)" in df_pengujian.columns:
        grafik_perbandingan.add_trace(go.Scatter(
            x=df_pengujian["Input Size (n)"],
            y=df_pengujian["Iteratif (ms)"],
            mode="lines+markers",
            name="Iteratif O(n·W)",
            line=dict(color="#1D4ED8", width=2.5)
        ))
    if "Rekursif (ms)" in df_pengujian.columns:
        grafik_perbandingan.add_trace(go.Scatter(
            x=df_pengujian["Input Size (n)"],
            y=df_pengujian["Rekursif (ms)"],
            mode="lines+markers",
            name="Rekursif O(n·W)",
            line=dict(color="#DC2626", width=2.5, dash="dash")
        ))

    grafik_perbandingan.update_layout(
        xaxis_title="Ukuran Masukan (n)",
        yaxis_title="Running Time (ms)",
        template="plotly_white",
        hovermode="x unified"
    )
    st.plotly_chart(grafik_perbandingan, use_container_width=True)

    st.markdown(f"**{judul_tabel}**")
    st.dataframe(df_pengujian, use_container_width=True, hide_index=True)
    data_csv_unduh = df_pengujian.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Tabel (.CSV)",
        data=data_csv_unduh,
        file_name="hasil_benchmark_knapsack.csv",
        mime="text/csv"
    )
