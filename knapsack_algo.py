import sys
import time

sys.setrecursionlimit(20000)


def knapsack_iteratif(daftar_berat, daftar_nilai, kapasitas):
    jumlah_barang = len(daftar_berat)
    tabel_dp = [[0.0] * (kapasitas + 1) for _ in range(jumlah_barang + 1)]
    jumlah_operasi = 0  # Merepresentasikan C(n, W): banyaknya operasi dasar dieksekusi

    # Algoritma:
    # Berdasarkan Formula S1 (Pertemuan 5-7):
    # C(n, W) = sum_{i=1}^{n} sum_{kap=0}^{W} 1 = n * (W + 1) -> O(n * W)
    for i in range(1, jumlah_barang + 1):
        berat_barang = daftar_berat[i - 1]
        nilai_barang = daftar_nilai[i - 1]

        for kap in range(kapasitas + 1):
            # Operasi dasar: perbandingan kapasitas (berat_barang <= kap)
            jumlah_operasi = jumlah_operasi + 1

            if berat_barang <= kap:
                nilai_jika_diambil = nilai_barang + tabel_dp[i - 1][kap - berat_barang]
                nilai_jika_tidak_diambil = tabel_dp[i - 1][kap]

                if nilai_jika_diambil > nilai_jika_tidak_diambil:
                    tabel_dp[i][kap] = nilai_jika_diambil
                else:
                    tabel_dp[i][kap] = nilai_jika_tidak_diambil
            else:
                tabel_dp[i][kap] = tabel_dp[i - 1][kap]

    # Penelusuran mundur (backtracking) untuk mencari indeks barang terpilih
    indeks_terpilih = []
    sisa_kapasitas = kapasitas

    for i in range(jumlah_barang, 0, -1):
        if tabel_dp[i][sisa_kapasitas] != tabel_dp[i - 1][sisa_kapasitas]:
            indeks_terpilih.append(i - 1)
            sisa_kapasitas = sisa_kapasitas - daftar_berat[i - 1]

    indeks_terpilih.reverse()
    nilai_maksimal = round(tabel_dp[jumlah_barang][kapasitas], 4)

    return nilai_maksimal, indeks_terpilih, jumlah_operasi


def knapsack_rekursif(daftar_berat, daftar_nilai, kapasitas):
    # Kamus Lokal
    jumlah_barang = len(daftar_berat)
    tabel_memo = [[-1.0] * (kapasitas + 1) for _ in range(jumlah_barang + 1)]
    jumlah_operasi = [0]  # C(n, W): operasi dasar pada sub-masalah baru

    # Sub-program rekursif
    def hitung_rekursif(i, sisa_kapasitas):
        # Kondisi awal / base case (Pertemuan 9-10): C(0, w) = 0 dan C(i, 0) = 0
        if i == 0 or sisa_kapasitas == 0:
            return 0.0

        # Jika state sudah pernah dihitung (memo hit), langsung kembalikan nilainya
        if tabel_memo[i][sisa_kapasitas] != -1.0:
            return tabel_memo[i][sisa_kapasitas]

        # Operasi dasar: perbandingan kapasitas dan evaluasi cabang rekursif baru
        jumlah_operasi[0] = jumlah_operasi[0] + 1
        berat_barang = daftar_berat[i - 1]

        if berat_barang > sisa_kapasitas:
            hasil = hitung_rekursif(i - 1, sisa_kapasitas)
        else:
            nilai_jika_tidak_diambil = hitung_rekursif(i - 1, sisa_kapasitas)
            nilai_jika_diambil = daftar_nilai[i - 1] + hitung_rekursif(i - 1, sisa_kapasitas - berat_barang)

            if nilai_jika_diambil > nilai_jika_tidak_diambil:
                hasil = nilai_jika_diambil
            else:
                hasil = nilai_jika_tidak_diambil

        tabel_memo[i][sisa_kapasitas] = hasil
        return hasil

    # Algoritma Utama
    nilai_maksimal = hitung_rekursif(jumlah_barang, kapasitas)

    # Penelusuran mundur untuk mencari indeks barang terpilih
    indeks_terpilih = []
    sisa_kapasitas = kapasitas

    for i in range(jumlah_barang, 0, -1):
        if sisa_kapasitas <= 0:
            break

        nilai_sekarang = tabel_memo[i][sisa_kapasitas]
        if (i - 1) > 0:
            nilai_sebelumnya = tabel_memo[i - 1][sisa_kapasitas]
        else:
            nilai_sebelumnya = 0.0

        if abs(nilai_sekarang - nilai_sebelumnya) > 1e-9:
            indeks_terpilih.append(i - 1)
            sisa_kapasitas = sisa_kapasitas - daftar_berat[i - 1]

    indeks_terpilih.reverse()
    return round(nilai_maksimal, 4), indeks_terpilih, jumlah_operasi[0]


def ukur_eksekusi(jenis_algoritma, daftar_berat, daftar_nilai, kapasitas, jumlah_pengulangan=3):
    # Kamus Lokal
    jumlah_barang = len(daftar_berat)
    if jenis_algoritma == "Iteratif":
        fungsi_knapsack = knapsack_iteratif
    else:
        fungsi_knapsack = knapsack_rekursif

    total_waktu = 0.0
    nilai_maksimal = 0.0
    indeks_terpilih = []
    jumlah_operasi = 0

    # Algoritma: Mengukur rata-rata waktu eksekusi
    for _ in range(jumlah_pengulangan):
        waktu_mulai = time.perf_counter()
        nilai_maksimal, indeks_terpilih, jumlah_operasi = fungsi_knapsack(
            daftar_berat, daftar_nilai, kapasitas
        )
        waktu_selesai = time.perf_counter()
        total_waktu = total_waktu + (waktu_selesai - waktu_mulai)

    rata_waktu_detik = total_waktu / jumlah_pengulangan
    waktu_mikrodetik = rata_waktu_detik * 1_000_000.0

    # Konstanta waktu per operasi dasar (c_op) sesuai T(n) ≈ c_op * C(n) (Pertemuan 5-7)
    if jumlah_operasi > 0:
        waktu_per_operasi_ns = (rata_waktu_detik * 1_000_000_000.0) / jumlah_operasi
    else:
        waktu_per_operasi_ns = 0.0

    # Batas atas teoretis C_worst(n, W) = n * (W + 1)
    batas_atas_teoretis = jumlah_barang * (kapasitas + 1)

    return {
        "algorithm": jenis_algoritma,
        "time_ms": rata_waktu_detik * 1000.0,
        "time_us": waktu_mikrodetik,
        "max_rating": nilai_maksimal,
        "selected_indices": indeks_terpilih,
        "items_picked": len(indeks_terpilih),
        "operations": jumlah_operasi,
        "theoretical_upper_bound": batas_atas_teoretis,
        "time_per_op_ns": round(waktu_per_operasi_ns, 2),
        "complexity_class": "O(n * W)",
    }


# Alias agar file app.py tetap bisa memanggil tanpa error
knapsack_iterative = knapsack_iteratif
knapsack_recursive = knapsack_rekursif
measure_execution = ukur_eksekusi