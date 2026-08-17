# Session Summary — Capstone Modul 3 (2026-08-17)

> Resume untuk lanjut di session berikutnya. Baca file ini + `docs/planning.md` dulu sebelum mulai.

## Mode aktif

- `/ponytail full` (YAGNI ladder, stdlib-first, shortest diff)
- `/caveman full` (prose ringkas, drop artikel/filler)
- Keduanya persistent. Off: "stop ponytail" / "stop caveman" / "normal mode".

## Status deliverable

| Deliverable | Status | Lokasi |
| --- | --- | --- |
| Notebook Pandas (analisis end-to-end) | **SELESAI, tereksekusi 0 error** | `notebooks/01_analisis_jne.ipynb` (93 sel, 50 md + 43 code) |
| Slide presentasi (PPT) | **BELUM** | `outputs/` |
| Laporan akhir / storytelling | **BELUM** | `docs/` |
| SQL | Tidak wajib (dikonfirmasi user) | `sql/` |
| Video / webcam | **Tidak ada** (live presentation only) | — |

Catatan user (2026-08-17): presentasi = full live, no video, no webcam. Wajib kumpul hanya **PPT + notebook**.

## Notebook — `01_analisis_jne.ipynb`

93 sel, 0 execution error, 694,614 bytes. Dibangun ulang dari nol sesuai permintaan "Coba kita mulai dari 0 deh". Struktur mengikuti example notebook (`input/JC BDA - Capstone Project Module 3 Example.ipynb`): cleaning di dalam notebook, markdown sebelum+sesudah tiap code cell, re-verify tiap langkah cleaning.

### Struktur

- Latar Belakang / Pernyataan Masalah / Kamus kolom
- §1 Persiapan (imports, palette: `WARNA_UTAMA='#2E86AB'`, `WARNA_BAHAYA='#E74C3C'`, `WARNA_AMAN='#27AE60'`, `WARNA_NETRAL='#95A5A6'`)
- §2 Data Understanding (duplikat/ref integrity, missing, category consistency, weight distribution, timeline sanity)
- §3 Data Cleaning (3.1 normalisasi service, 3.2 anomali weight, 3.3 flag timeline, 3.4 MCAR test customer_type + fill, 3.5 merges, 3.6 summary)
- §4 Analysis (Q1 bottleneck cabang, Q2 RTS COD/Prepaid, Q3 kontrol confounder, Q4 risk weight, Q5 gap customer, tren harian)
- §5 Kesimpulan / Keterbatasan / Rekomendasi / Catatan Metodologis

### 5 rumusan masalah (revisi dari 6 lama)

1. Apakah ada cabang bottleneck (SLA miss)? → **Tidak**. p=0.5191, range 63.48%–69.22%, std 1.17pp. Keterlambatan MERATA = masalah SISTEMIK.
2. Perbandingan RTS COD vs Prepaid? → **Satu-satunya finding robust**. 24.96% vs 4.96% (5.03×), Cramér's V=0.294 (medium). Bertahan di semua stratifikasi (8 region, 3 service, 3 customer type) ~20pp.
3. Kontrol confounder (wilayah/service/customer_type) atas RTS gap → gap persist ~20pp, bukan confound.
4. Risk anomali weight (4 sentinel value: −5.0, −1.5, 999.0, 9999.0; 1,500 baris). Reframed sebagai **input-validation failure**, bukan outlier stat.
5. Gap customer_type missing (MCAR: chi-square city vs missingness p=0.8908) → diisi "Unknown", bukan drop.

### Temuan stat kunci

- **Durasi distribusi uniform** (skew 0.004, kurtosis −1.254 vs uniform teoritis −1.2). Data logistics real = right-skewed. Durasi tampaknya generated.
- **Service type effect negligible**: Kruskal p=0.00637 (significant) tapi ε²=0.000028 (0.003% varian) — large-n artifact.
- **YES SLA 100% miss = artifact**: min durasi 1.04 hari, threshold YES 1 hari → matematis tak tercapai.
- **Damaged (~2.98%) & Lost (~2.0%) identik** cross payment type — hanya RTS beda.

### Numerik audited (sudah match executed output)

- chi-square cabang: p=0.5191
- Kruskal service: p=0.00637, ε²=0.000028
- RTS COD=24.96%, Prepaid=4.96%, Cramér's V=0.294
- MCAR customer_type: p=0.8908

## Outputs (7 figure)

`outputs/`:
- `fig01_sla_cabang_tidak_signifikan.png`
- `fig02_durasi_uniform.png`
- `fig03_rts_cod_vs_prepaid.png`
- `fig04_rts_kontrol_wilayah.png`
- `fig05_anomali_berat.png`
- `fig06_segmentasi_pelanggan.png`
- `fig07_tren_harian.png`

## Yang masih redundant

- `scripts/01_data_profiling.py`, `scripts/02_cleaning.py` — cleaning logic sudah pindah ke notebook. Putuskan: hapus atau keep sebagai referensi.
- `scripts/02_cleaning.py` punya SLA threshold `{"YES":1,"REG":3,"OKE":5}` — sama dengan notebook.

## Yang belum sinkron di `docs/planning.md`

Planning.md **masih reference state lama**:
- Nama notebook `01_eda_statistics.ipynb` (DELETED) → sekarang `01_analisis_jne.ipynb`
- 6 rumusan masalah (lama) → 5 (baru)
- Figure fig01–fig08 (lama) → fig01–fig07 (baru)
- Deliverable table: `notebooks/01_eda_statistics.ipynb` → `01_analisis_jne.ipynb`; `fig01-fig08` → `fig01-fig07`
- Fase: "Fase: analisis EDA selesai; SQL, laporan, slide, dan video belum" → hapus "video", slide & laporan belum

## Boundary (dari AGENTS.md / README.md)

- **READ-ONLY**: `input/`, `data/raw/`
- **Writable**: `data/processed/`, `sql/`, `scripts/`, `notebooks/`, `outputs/`, `docs/`, `logs/`, `context/`
- Notebook tulis cleaned CSV ke `data/processed/`.

## Error history (jangan ulangi)

- nbformat `source` array: trailing `\n` di tiap baris kecuali baris terakhir. Lupa = `SyntaxError: invalid decimal literal` (import line concat).
- Windows cp1252: `UnicodeEncodeError` saat print unicode (α, ε). Fix: `sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')`.
- Heredoc shell command panjang > limit → pakai Write tool file di disk.
- Salah working dir setelah `cd` → pakai absolute path prefix.

## Prioritas lanjutan

1. **Update `docs/planning.md`** sinkron dengan rebuild (notebook name, 5 rumusan, fig01-07, hapus video).
2. **Slide PPT** (deliverable wajib #2). Confirm sama user dulu sebelum mulai.
3. **Laporan akhir / storytelling** di `docs/`.
4. Putuskan nasib `scripts/01_data_profiling.py` + `scripts/02_cleaning.py`.

## Batas waktu capstone

10 hari kerja setelah guideline. Late penalty: 1d−24h=−10pt, 24h−72h=−20pt, >72h=0.
