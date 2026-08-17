# Planning - Capstone Modul 3

> Fase: notebook analisis selesai (`notebooks/01_analisis_jne.ipynb`, 93 sel, 0 error); slide PPT & laporan belum dikerjakan. SQL tidak wajib.
> Update file ini setiap ada keputusan baru sebelum coding.

## 1. Penentuan Judul & Dataset

- [x] Judul capstone: **Analisis Operasional Pengiriman JNE** (SLA Miss, COD/RTS, Revenue Leakage & Data Quality)
- [x] Brief/soal capstone -> `input/Capstone_Module3_Summary.md` (read-only)
- [x] Studi kasus lengkap -> `data/raw/JNE.docx` (read-only)
- [x] Dataset mentah -> `data/raw/` (read-only)
- Sumber dataset: disediakan guideline capstone (studi kasus logistik JNE)
- Domain/topik data: logistik / pengiriman paket e-commerce
- Gambaran data:
  - `jne_shipments.csv` : 300,000 baris x 10 kolom (fakta pengiriman), periode **2023-05-01 s/d 2023-10-27**
  - `jne_customers.csv` : 30,000 baris x 3 kolom (dimensi pengirim)
  - `jne_branches.csv`  : 150 baris x 3 kolom (dimensi cabang)
  - Kolom utama shipments: awb_number, sender_id, origin_branch, dest_city, service_type, payment_type, weight_kg, pickup_date, delivered_date, status

## 2. Rumusan Masalah

Direvisi 2026-08-17 saat rebuild notebook: 6 rumusan lama diringkas jadi 5.

1. Apakah ada cabang bottleneck (SLA miss)? — **Tidak**. chi-square p=0.5191, range 63.48%–69.22%, std 1.17pp. Keterlambatan merata = masalah **sistemik**, bukan cabang tertentu.
2. Perbandingan tingkat retur (RTS) COD vs Prepaid? — **Finding paling robust**. 24.96% vs 4.96% (5.03x), Cramér's V=0.294 (medium).
3. Apakah gap RTS bertahan setelah kontrol confounder (wilayah/service/customer_type)? — Ya, persist ~20pp di 8 region, 3 service, 3 customer type. Bukan confounding.
4. Risiko anomali berat paket (4 sentinel: -5.0, -1.5, 999.0, 9999.0; 1,500 baris) — direframe sebagai **input-validation failure**, bukan outlier statistik.
5. Gap `customer_type` missing — uji MCAR (chi-square city vs missingness p=0.8908) lolos, diisi `"Unknown"`, bukan drop.

Temuan pendukung: durasi berdistribusi **uniform** (skew 0.004, kurtosis -1.254) — indikasi data generated; efek service_type negligible (Kruskal p=0.00637 tapi eps^2=0.000028); SLA miss YES 100% = artifact (min durasi 1.04 hari > threshold 1 hari).

## 3. Scope Analisis (mengacu materi Modul 2)

- [~] SQL / BigQuery (`sql/`) — **TIDAK WAJIB** (dikonfirmasi 2026-08-17); analisis pakai Pandas di notebook
- [x] Data wrangling & cleansing, regex (`scripts/`)
- [x] Statistik deskriptif & inferensial
- [x] Hypothesis testing & uji asosiasi
- [x] EDA & visualisasi (histogram, boxplot, lineplot, scatterplot, barplot, heatmap)
- [ ] Analisis geografis (Folium) / cohort analysis
- [ ] LRFM analysis
- [ ] Dashboard (Tableau / Looker Studio)
- [x] Storytelling with data & presentasi (deliverable utama: slide)

- Catatan internal: presentasi adalah **live presentation** saat mentoring — tidak ada rekaman video, tidak perlu kamera aktif (dikonfirmasi user 2026-08-17). Deliverable wajib hanya **2**: slide PPT + notebook Pandas (`.ipynb`). Fokus akhir setelah analisis selesai: export slide presentasi.

## 4. Temuan Data Quality (profiling 2026-08-13 via `scripts/01_data_profiling.py`)

| Temuan | Detail |
| --- | --- |
| service_type tidak standar | 9 varian -> perlu normalisasi ke REG/YES/OKE |
| customer_type missing | 4,579 baris (15.26%) di tabel customers |
| weight_kg anomali | 769 baris <= 0 kg (min -5.0); 731 baris > 100 kg (max 9,999) |
| Logical error | 7,473 paket (2.49%): Delivered tapi delivered_date < pickup_date |
| Duplikat | Tidak ada (awb_number, customer_id, branch_code semua unik) |
| Referential integrity | OK (semua sender_id & origin_branch valid) |
| Distribusi status | Delivered 83.04%, RTS 11.96%, Damaged 2.98%, Lost 2.03% |
| Distribusi payment | Prepaid 65.03%, COD 34.97% |

## 5. Keputusan Cleaning (DISETUJUI 2026-08-13)

1. **Threshold SLA**: YES <= 1 hari, REG <= 3 hari, OKE <= 5 hari (dihitung pickup -> delivered; hanya status Delivered dengan timeline valid).
2. **Logical error** (7,473 baris): ditandai `is_valid_timeline=False`, dikeluarkan dari analisis durasi/SLA, tetap dipertahankan di dataset & dilaporkan sebagai temuan data quality.
3. **Weight outliers** (<=0 kg atau >100 kg): ditandai via kolom `weight_anomaly`, nilai diimputasi dengan **median berat per layanan** (dari baris valid) ke kolom `weight_kg_clean`; kolom asli `weight_kg` dipertahankan.
4. **Missing customer_type**: diisi kategori `"Unknown"` (tidak di-drop).

## 6. Deliverable & Lokasi

| Deliverable | Lokasi | Status |
| --- | --- | --- |
| Query SQL | `sql/` | Tidak wajib (dikonfirmasi 2026-08-17; pakai Pandas di notebook) |
| Script ETL & cleaning | `scripts/` | Redundant — cleaning dipindah ke notebook; `01_data_profiling.py` & `02_cleaning.py` disimpan sebagai referensi |
| Dataset bersih | `data/processed/` | Selesai (ditulis dari notebook) |
| Notebook analisis end-to-end | `notebooks/` | Selesai (`01_analisis_jne.ipynb`, 93 sel, 0 error) |
| Grafik / visualisasi | `outputs/` | Selesai (fig01-fig07) |
| Slide presentasi (export) | `outputs/` | Belum |
| Laporan akhir & storytelling | `docs/` | Belum |

## 7. Alur Eksekusi (sesuai AGENTS.md)

1. Baca brief di `input/` dan data mentah di `data/raw/` (read-only, jangan diubah).
2. Tulis script ETL/cleansing di `scripts/` -> hasil ke `data/processed/`.
3. Tulis query SQL di `sql/` untuk agregasi/validasi.
4. Eksplorasi, statistik, dan EDA di `notebooks/`.
5. Simpan grafik & export ke `outputs/`.
6. Tulis laporan & storytelling di `docs/`.

## 8. Log Keputusan

| Tanggal | Keputusan | Alasan |
| --- | --- | --- |
| 2026-08-11 | Struktur folder & boundary dibuat | Menyiapkan workspace sebelum judul & dataset ditentukan |
| 2026-08-12 | Tambah folder `logs/` & `context/` + update AGENTS.md & README | Melengkapi struktur workspace agent |
| 2026-08-13 | Brief & dataset masuk; profiling dijalankan; planning diisi | Studi kasus JNE Logistics: SLA, COD/RTS, revenue leakage, data quality |
| 2026-08-13 | 4 keputusan cleaning disetujui (SLA 1/3/5 hari, flag timeline, imputasi median, Unknown) | Disetujui user sebelum tahap cleaning dimulai |
| 2026-08-14 | Cleaning dijalankan; notebook EDA & statistik dibuat (`notebooks/01_eda_statistics.ipynb`), 8 grafik ke `outputs/` | Analisis dipindah dari script Python ke format notebook sesuai preferensi user |
| 2026-08-14 | Target audiens presentasi: **cross-functional (Ops + Finance + Sales + IT/Data)** | 6 rumusan masalah lintas fungsi: SLA/bottleneck (Ops), revenue leakage (Finance), customer_type (Sales), data quality (IT). Seimbang dengan rubrik: diskusi teknis + diskusi bisnis |
| 2026-08-17 | Deliverable difinalkan: **live presentation** (tanpa video/webcam); wajib kumpul hanya slide PPT + notebook Pandas; SQL tidak wajib | Dikonfirmasi user; menggantikan checklist video di `input/Capstone_Module3_Summary.md` |
| 2026-08-17 | Notebook dibangun ulang dari nol: `01_eda_statistics.ipynb` dihapus, diganti `01_analisis_jne.ipynb` (cleaning di dalam notebook, markdown sebelum+sesudah tiap code cell, mengikuti struktur example notebook) | Permintaan user "mulai dari 0"; menyatukan cleaning + analisis dalam satu artefak yang dikumpulkan |
| 2026-08-17 | Rumusan masalah 6 -> 5; figure fig01-fig08 -> fig01-fig07 | Rumusan lama (revenue leakage, konsistensi service_type, logical error) digabung jadi tema data quality & kontrol confounder |