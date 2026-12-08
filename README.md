# Tugas Besar Analisis Kompleksitas Algoritma (AKA)
## Topik 27: 0/1 Knapsack $O(n \cdot W)$ — Optimasi Paket Bundling Promo E-Commerce

### Deskripsi Singkat
Aplikasi web berbasis **Python + Streamlit** untuk membandingkan efisiensi waktu eksekusi (*running time*) dan jumlah operasi dasar antara algoritma **0/1 Knapsack Iteratif** (menggunakan tabel DP 2 dimensi) dan **0/1 Knapsack Rekursif** (menggunakan *memoization*) pada studi kasus pemilihan kombinasi produk optimal untuk paket *bundling* promo. Aplikasi ini memaksimalkan **total rating produk** dengan batasan **anggaran $W$ (USD)** menggunakan **Amazon Products Dataset 2023 (Kaggle)**, lengkap dengan pengujian skenario *Average Case*, *Best Case*, dan *Worst Case*, perhitungan batas atas teoretis $n(W+1)$, serta konstanta waktu per operasi ($c_{op}$).

### Struktur Proyek
- `app.py` — Antarmuka web Streamlit yang memuat input dataset (file lokal maupun unggahan CSV), penambahan produk manual, filter kategori dan pencarian produk, pengaturan parameter ($n$, $W$, mode algoritma, skenario pengujian, variasi ukuran $n$, dan jumlah pengulangan), tampilan metrik hasil optimasi dan analisis kompleksitas ($n(W+1)$, operasi dasar, $c_{op}$, dan kelas kompleksitas $O(n \cdot W)$), grafik perbandingan *running time* (Plotly), serta unduhan tabel hasil ke `.csv`.
- `knapsack_algo.py` — Implementasi algoritma 0/1 Knapsack Iteratif (`knapsack_iteratif`) dan Rekursif dengan *memoization* (`knapsack_rekursif`), penelusuran mundur (*backtracking*) untuk menentukan indeks produk terpilih, penghitungan jumlah operasi dasar (perbandingan kapasitas anggaran), serta pengukuran rata-rata waktu eksekusi (`ukur_eksekusi` menggunakan `time.perf_counter()`).
- `data_loader.py` — Modul pembacaan dan pembersihan dataset CSV Kaggle (`muat_dataset_amazon`) serta pembentukan bobot data berdasarkan skenario pengujian *Average Case*, *Best Case*, dan *Worst Case* (`siapkan_data_skenario`).
- `amazon_products_part_8.csv` — File dataset lokal Kaggle yang digunakan sebagai data default aplikasi (mendukung juga unggahan file CSV lain melalui antarmuka web).
- `requirements.txt` — Daftar dependensi Python (`streamlit`, `pandas`, `numpy`, dan `plotly`) untuk dijalankan secara lokal maupun di Streamlit Community Cloud.

### Cara Menjalankan di Lokal
```bash
pip install -r requirements.txt
streamlit run app.py