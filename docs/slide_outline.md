# Outline Slide Presentasi — Analisis Operasional Pengiriman JNE

> Untuk live presentation (~15 menit, tanpa video/webcam). 14 slide.
> Alur: satu temuan kuat sebagai headline (RTS COD vs Prepaid), sisanya pendukung.
> Figure ada di `outputs/`. Angka sudah diaudit terhadap output notebook `notebooks/01_analisis_jne.ipynb`.

---

## Slide 1 — Cover

**Judul:** Kenapa 1 dari 4 Paket COD Kembali ke Pengirim?

**Subjudul:** Analisis Operasional Pengiriman JNE — 300,000 paket, Mei–Oktober 2023

Nama, program, tanggal.

**Narasi:** Sebutkan judul, lalu langsung ke angka pembuka: dari 300 ribu paket, tingkat retur COD lima kali lipat Prepaid. Itu inti presentasi ini.

---

## Slide 2 — Konteks Bisnis

**Isi:**
- JNE memproses 300,000 pengiriman dalam 6 bulan (2023-05-01 s/d 2023-10-27)
- 150 cabang asal, 30,000 pengirim terdaftar
- Distribusi status: Delivered 83.04%, RTS 11.96%, Damaged 2.98%, Lost 2.03%
- Distribusi pembayaran: Prepaid 65.03%, COD 34.97%

**Narasi:** Skala operasi dulu, supaya audiens paham 11.96% RTS itu bukan angka kecil — itu sekitar 36 ribu paket yang ongkos kirimnya keluar dua kali tanpa pendapatan.

---

## Slide 3 — Pertanyaan yang Dijawab

**Isi (5 rumusan masalah):**
1. Adakah cabang yang jadi bottleneck keterlambatan?
2. Bagaimana perbandingan tingkat retur COD vs Prepaid?
3. Apakah gap retur itu bertahan setelah kontrol wilayah, layanan, dan tipe pelanggan?
4. Seberapa besar risiko dari anomali input berat paket?
5. Apa dampak data `customer_type` yang kosong?

**Narasi:** Lima pertanyaan. Empat menghasilkan temuan data quality dan satu null-result yang justru penting. Satu — nomor 2 — menghasilkan rekomendasi bisnis yang bisa langsung dieksekusi.

---

## Slide 4 — Data & Metode

**Isi:**
- 3 tabel: `jne_shipments` (300,000 x 10), `jne_customers` (30,000 x 3), `jne_branches` (150 x 3)
- Cleaning: normalisasi `service_type` (9 varian menjadi 3), flag anomali berat, flag timeline tidak valid, imputasi `customer_type`
- Uji yang dipakai: chi-square, Cramér's V, Kruskal-Wallis, epsilon-squared
- Prinsip: setiap uji signifikansi dilaporkan bersama **effect size**

**Narasi:** Tekankan prinsip terakhir. Dengan n=300,000 hampir semua uji akan signifikan. Effect size yang menentukan apakah temuan itu berarti secara bisnis.

---

## Slide 5 — TEMUAN UTAMA: Retur COD 5x Prepaid

**Figure:** `outputs/fig03_rts_cod_vs_prepaid.png`

**Isi:**
- RTS COD = **24.96%** — RTS Prepaid = **4.96%**
- Rasio **5.03x**
- chi-square signifikan, Cramér's V = **0.294** (asosiasi sedang)
- Status lain (Damaged ~2.98%, Lost ~2.0%) **identik** di kedua tipe pembayaran

**Narasi:** Slide inti. Poin terakhir yang paling meyakinkan: kalau COD ditangani lebih buruk secara operasional, Damaged dan Lost juga akan lebih tinggi. Ternyata tidak — hanya RTS yang beda. Artinya penyebabnya bukan penanganan fisik, tapi **perilaku penerima**: paket sampai, penerima menolak bayar.

---

## Slide 6 — Gap Bertahan Setelah Kontrol Confounder

**Figure:** `outputs/fig04_rts_kontrol_wilayah.png`

**Isi:**
- Distratifikasi per **8 wilayah** — gap tetap ~20pp
- Distratifikasi per **3 jenis layanan** — gap tetap ~20pp
- Distratifikasi per **3 tipe pelanggan** — gap tetap ~20pp

**Narasi:** Antisipasi keberatan paling wajar: "mungkin COD cuma banyak di wilayah yang sulit". Dijawab di sini. Gap tidak hilang di stratifikasi mana pun, jadi ini efek COD itu sendiri, bukan wilayah, layanan, atau segmen pelanggan yang menyamar.

---

## Slide 7 — Rekomendasi dari Temuan Utama

**Isi:**
- Verifikasi pesanan COD sebelum pickup (konfirmasi via telepon atau OTP), prioritaskan pengirim dengan riwayat RTS tinggi
- Batas nilai COD untuk pelanggan baru
- Biaya retur ditanggung sebagian oleh penerima yang menolak, atau deposit COD
- Ukur dampaknya: target turunkan RTS COD dari 24.96% ke bawah 15%

**Narasi:** Kaitkan ke angka: menurunkan RTS COD 10pp berarti sekitar 10 ribu paket per 6 bulan tidak perlu dikirim balik.

---

## Slide 8 — Null-Result: Tidak Ada Cabang Bottleneck

**Figure:** `outputs/fig01_sla_cabang_tidak_signifikan.png`

**Isi:**
- chi-square SLA miss antar cabang: **p = 0.5191** (tidak signifikan)
- Rentang SLA miss antar cabang hanya **63.48% – 69.22%**, standar deviasi **1.17pp**
- Kesimpulan: keterlambatan **merata di semua cabang**

**Narasi:** Ini temuan negatif tapi berguna. Kalau perusahaan mau audit "cabang terburuk", usaha itu sia-sia. Tingkat SLA miss yang seragam di 150 cabang menunjuk ke penyebab **sistemik** — threshold SLA yang tidak realistis atau proses hulu — bukan performa cabang individual.

---

## Slide 9 — Bukti Sistemik: Distribusi Durasi Uniform

**Figure:** `outputs/fig02_durasi_uniform.png`

**Isi:**
- Skewness **0.004**, kurtosis **-1.254** (uniform teoritis: -1.2)
- Data logistik nyata seharusnya **right-skewed** (mayoritas cepat, ekor panjang untuk kasus bermasalah)
- Efek jenis layanan **negligible**: Kruskal-Wallis p=0.00637 tapi epsilon-squared = **0.000028** (0.003% varian)
- SLA miss layanan YES 100% = **artifact**: durasi minimum 1.04 hari, threshold YES 1 hari — mustahil tercapai

**Narasi:** Slide kejujuran metodologis. Durasi pengiriman terdistribusi uniform, yang tidak terjadi pada data logistik nyata. Jadi analisis durasi tidak boleh dipakai untuk keputusan operasional. Sebutkan ini terus terang — ini yang membedakan analisis dari sekadar menghasilkan angka.

---

## Slide 10 — Anomali Berat: Kegagalan Validasi Input

**Figure:** `outputs/fig05_anomali_berat.png`

**Isi:**
- **1,500 baris** anomali, hanya **4 nilai sentinel**: -5.0, -1.5, 999.0, 9999.0
- Bukan outlier statistik — nilai berulang persis, artinya **placeholder sistem**
- Berat negatif secara fisik mustahil; ini lolos ke database produksi

**Narasi:** Reframe di sini. Ini bukan masalah statistik yang diselesaikan dengan imputasi, tapi masalah rekayasa: form input tidak punya validasi. Perbaikannya satu constraint di aplikasi, bukan model.

---

## Slide 11 — Data Pelanggan yang Hilang

**Figure:** `outputs/fig06_segmentasi_pelanggan.png`

**Isi:**
- `customer_type` kosong pada sebagian data pelanggan
- Uji MCAR: chi-square kota vs kondisi kosong, **p = 0.8908** — hilang secara acak
- Karena acak, diisi kategori `"Unknown"`, **tidak di-drop** (drop akan membuang baris tanpa alasan)

**Narasi:** Jelaskan kenapa uji MCAR penting: kalau data hilang berkorelasi dengan kota, mengisinya akan memasukkan bias. p=0.8908 menunjukkan tidak ada pola, jadi mengisi aman.

---

## Slide 12 — Tren Harian

**Figure:** `outputs/fig07_tren_harian.png`

**Isi:** Volume dan pola status sepanjang Mei–Oktober 2023.

**Narasi:** Singkat. Tunjukkan tidak ada guncangan musiman yang menjelaskan temuan utama — gap COD stabil sepanjang periode, bukan efek satu bulan tertentu.

---

## Slide 13 — Keterbatasan

**Isi:**
- Distribusi durasi uniform mengindikasikan data **generated** — kesimpulan soal waktu pengiriman tidak bisa digeneralisasi ke operasi nyata
- Tidak ada kolom biaya, jadi dampak finansial dinyatakan sebagai **jumlah paket**, bukan rupiah
- Data 6 bulan; efek musiman tahunan tidak bisa diuji
- Temuan RTS bersifat **asosiasi**, bukan sebab-akibat — walaupun sudah bertahan di semua stratifikasi yang tersedia

**Narasi:** Sebutkan lengkap. Menyatakan batas analisis sendiri lebih kuat daripada menunggu ditanya.

---

## Slide 14 — Penutup

**Isi (tiga baris):**
1. RTS COD 24.96% vs Prepaid 4.96% — satu-satunya temuan robust, dan bisa ditindaklanjuti
2. Keterlambatan bersifat sistemik, bukan masalah cabang tertentu — jangan buang waktu audit per cabang
3. Anomali berat dan `customer_type` kosong = perbaikan validasi input, bukan pekerjaan analisis

Diakhiri dengan: pertanyaan?

---

## Catatan Penyampaian

- Alokasi waktu: slide 5–7 (temuan utama) dapat porsi terbesar, sekitar 5 menit dari 15.
- Slide 9 dan 13 adalah slide kejujuran metodologis — jangan dilewat, itu yang menunjukkan kedalaman analisis.
- Setiap angka di deck ini sudah cocok dengan output notebook yang tereksekusi. Kalau ditanya asalnya, tunjuk sel notebook yang bersangkutan.
