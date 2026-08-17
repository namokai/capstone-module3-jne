# Analisis Operasional Pengiriman JNE

Capstone Project Module 3 — Business & Data Analyst (JC BDA).
Analisis 300,000 pengiriman JNE periode Mei–Oktober 2023: SLA, tingkat retur COD, dan kualitas data.

## Pertanyaan yang Dijawab

1. Adakah cabang yang jadi titik bottleneck keterlambatan (SLA miss)?
2. Bagaimana perbandingan tingkat retur (RTS) paket COD vs Prepaid?
3. Apakah gap retur itu bertahan setelah kontrol wilayah, layanan, dan tipe pelanggan?
4. Seberapa besar risiko dari anomali input berat paket?
5. Apa dampak data `customer_type` yang kosong?

## Temuan Utama

**Retur COD 5x lipat Prepaid.** RTS COD 24.96% vs Prepaid 4.96% (rasio 5.03x, Cramér's V = 0.294). Gap ini bertahan ~20pp setelah distratifikasi per 8 wilayah, 3 jenis layanan, dan 3 tipe pelanggan — jadi bukan efek confounding. Status Damaged (~2.98%) dan Lost (~2.0%) justru identik di kedua tipe pembayaran, yang menunjuk penyebabnya ke perilaku penerima menolak bayar, bukan penanganan fisik paket.

**Tidak ada cabang bottleneck.** Uji chi-square SLA miss antar cabang p = 0.5191 (tidak signifikan), rentang 63.48%–69.22% dengan standar deviasi 1.17pp. Keterlambatan merata di seluruh cabang, artinya penyebabnya sistemik — bukan performa cabang tertentu.

**Anomali berat = kegagalan validasi input.** 1,500 baris anomali hanya terdiri dari 4 nilai sentinel (-5.0, -1.5, 999.0, 9999.0). Nilai berulang persis, jadi ini placeholder sistem yang lolos ke database, bukan outlier statistik.

**Keterbatasan penting:** distribusi durasi pengiriman uniform (skewness 0.004, kurtosis -1.254), sedangkan data logistik nyata seharusnya right-skewed. Analisis durasi karena itu tidak dipakai sebagai dasar keputusan operasional.

## Cara Menjalankan

```bash
pip install pandas numpy scipy matplotlib seaborn jupyter
jupyter notebook notebooks/01_analisis_jne.ipynb
```

Jalankan seluruh sel berurutan. Notebook membaca dari `data/raw/`, menulis dataset bersih ke `data/processed/`, dan menyimpan grafik ke `outputs/`.

## Struktur

```
├── data/raw/           Dataset mentah (3 CSV + studi kasus)
├── data/processed/     Dataset bersih (dihasilkan notebook)
├── notebooks/          01_analisis_jne.ipynb — analisis end-to-end
├── outputs/            fig01–fig07 (PNG)
├── docs/               planning.md, slide_outline.md
├── scripts/            Script profiling awal (referensi; cleaning final ada di notebook)
└── input/              Materi modul & brief capstone
```

## Metode

Cleaning: normalisasi `service_type` (9 varian menjadi 3), flag anomali berat, flag timeline tidak valid, imputasi `customer_type` menjadi `"Unknown"` setelah uji MCAR (p = 0.8908).

Statistik: chi-square, Cramér's V, Kruskal-Wallis, epsilon-squared. Setiap uji signifikansi dilaporkan bersama effect size — dengan n = 300,000 hampir semua uji akan signifikan, jadi effect size yang menentukan apakah temuan berarti secara praktis.

## Dataset

| File | Ukuran | Isi |
| --- | --- | --- |
| `jne_shipments.csv` | 300,000 x 10 | Fakta pengiriman |
| `jne_customers.csv` | 30,000 x 3 | Dimensi pengirim |
| `jne_branches.csv` | 150 x 3 | Dimensi cabang |

Periode: 2023-05-01 s/d 2023-10-27.
