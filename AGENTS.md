# AGENTS.md — Boundary Agent Capstone Modul 3

Aturan kerja agent pada project ini. Baca sebelum mulai.

## Zona Akses

### READ-ONLY (DILARANG diubah/ditulis)
- `input/` — materi modul (PDF/MD sumber belajar)
- `data/raw/` — dataset mentah, tidak boleh dimodifikasi

### WRITE (boleh dibuat/diubah)
- `data/processed/` — hasil cleaning & transformasi
- `sql/` — query SQL
- `scripts/` — ETL, cleaning, analisis
- `notebooks/` — eksplorasi, statistik, EDA
- `outputs/` — grafik, hasil, dashboard export
- `docs/` — laporan akhir & storytelling
- `logs/` — log aktivitas agent (append-only, jangan edit histori)
- `context/` — konteks & catatan sesi agent

## Aturan

1. Jangan pernah mengubah file di `input/` dan `data/raw/`.
2. Dataset mentah diproses dari `data/raw/` ke `data/processed/`, bukan sebaliknya.
3. Semua script analisis disimpan di `scripts/`, bukan di root.
4. Query SQL disimpan di `sql/`.
5. Output visualisasi & laporan masuk `outputs/` dan `docs/`.
6. Saat ragu, tanya dulu sebelum menulis file baru.
7. Lint/typecheck: Python script dijalankan dengan `python -m py_compile <file>`.
