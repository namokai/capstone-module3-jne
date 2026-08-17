# References — Rujukan Teknik dari Folder `latihan/`

File ini adalah **indeks lookup**, bukan data capstone. Isinya memetakan setiap tahap pipeline capstone ke notebook latihan yang sudah pernah mendemonstrasikan tekniknya, supaya tidak perlu membuka ulang 25 notebook saat butuh contoh sintaks.

Folder `../../latihan/` **bukan bagian dari dataset atau deliverable capstone**. Notebook di sana memakai dataset lain (melb_data, Salaries, Superstore, HR-Attrition, titanic, all_cars). Jangan pernah menyalin isinya ke `input/` atau `data/raw/` — cukup dirujuk dari sini.

Path relatif dari `CapstoneModul3/context/` adalah `../../latihan/<file>`.

---

## Peta Teknik per Tahap Pipeline

| # | Tahap Capstone | Teknik Dibutuhkan | Notebook Rujukan | Fungsi/Uji yang Dipakai Ulang |
|---|---|---|---|---|
| 1 | Cleaning — normalisasi `service_type` (9 varian → REG/YES/OKE) | Regex & string matching | `../../latihan/M3D9 Alifian Aurelyo - Exercise.ipynb`, `../../latihan/m3d9-handson.ipynb` | `re.findall`, character class `[a-z]`, quantifier `{3}`, alternation `(?:A\|B)`, lookahead `\w+(?= juice)`, capture group `r'materi (\w+)'` |
| 2 | Cleaning — flag & imputasi `weight_kg` | Cek missing, imputasi median/mode | `../../latihan/M3D20 - Handson.ipynb`, `../../latihan/data_cleaning_melb.ipynb` | `df.isna().sum()`, `fillna(df[col].median())` numerik, `fillna(df[col].mode()[0])` kategorikal, `df.duplicated().sum()` |
| 3 | Cleaning — kolom turunan berbasis kondisi (`weight_anomaly`, `is_valid_timeline`) | Conditional column | `../../latihan/m3d8-exercise.ipynb` | `np.where(cond, a, b)`, `df.Title.isin([...])`, `str.split().str[0]` |
| 4 | Cleaning — parsing & aritmetika tanggal (`duration_hours`, `duration_days`) | Datetime handling | `../../latihan/data_cleaning_melb.ipynb`, `../../latihan/M3D13 - Alifian Aurelyo Exercise.ipynb` | `pd.to_datetime(format='%d/%m/%Y', errors='coerce')`, `.dt.year`, `.dt.to_period('M')` |
| 5 | Enrichment — join shipments × branches × customers | Merge / join star schema | `../../latihan/modul3-day7.ipynb`, `../../latihan/Kopi_Nusantara_Template.ipynb` | `pd.merge(how='left')`, `left_on=/right_on=`, chained `.merge(dim_a).merge(dim_b)`, `lsuffix=/rsuffix=`, `pd.concat(axis=0/1)` |
| 6 | Statistik deskriptif — profil durasi & berat | Ukuran pemusatan & sebaran | `../../latihan/m3d10-statistics.ipynb`, `../../latihan/m3d10-exercise.ipynb` | `.describe()`, `.describe(include='all')`, `.mean()/.median()/.mode()`, `.std()`, `.skew()`, `.kurtosis()` |
| 7 | Statistik — deteksi outlier berat/durasi | Aturan IQR | `../../latihan/m3d10-statistics.ipynb`, `../../latihan/M3D12 - Alifian Aurelyo Exercise.ipynb`, `../../latihan/M3D13 - Alifian Aurelyo Exercise.ipynb` | `scipy.stats.iqr`, `q1 = df[c].quantile(0.25)`, `lower = q1 - 1.5*iqr`, `upper = q3 + 1.5*iqr`, mask `(df[c] < lower) \| (df[c] > upper)` |
| 8 | Uji normalitas — sebelum pilih uji parametrik/non-parametrik | Normality test | `../../latihan/m3d10-statistics.ipynb`, `../../latihan/M3D11 - Alifian Aurelyo Exercise.ipynb` | `scipy.stats.shapiro`, `normaltest` (D'Agostino), `kstest(x,'norm')`, `statsmodels.stats.diagnostic.lilliefors`, `sm.qqplot(line='s')` |
| 9 | **Hipotesis 2** — RTS: COD vs Prepaid (kategorik × kategorik) | Uji asosiasi Chi-Square | `../../latihan/M3D12 - Alifian Aurelyo Exercise.ipynb` | `pd.crosstab(df['A'], df['B'])` → `scipy.stats.chi2_contingency(table)` → `stat, p, dof, expected` |
| 10 | **Hipotesis 1** — SLA Miss antar cabang/region (numerik × >2 grup) | ANOVA | `../../latihan/M3D12 - Alifian Aurelyo Exercise.ipynb` | `groups = [g['col'].dropna() for _, g in df.groupby('key')]` → `scipy.stats.f_oneway(*groups)` |
| 11 | Korelasi — berat vs durasi, jarak vs SLA | Pearson / Spearman | `../../latihan/M3D12 - Alifian Aurelyo Exercise.ipynb`, `../../latihan/data_cleaning_melb.ipynb` | `df.corr(numeric_only=True)`, `.corr(method='pearson'/'spearman')`, korelasi per grup `df.groupby('k')['a'].corr(df['b'])`, `.idxmax()` |
| 12 | Visualisasi — distribusi durasi & berat (fig03, fig04) | Histogram | `../../latihan/M3D13 - Alifian Aurelyo Exercise.ipynb`, `../../latihan/M3D13 - handson.ipynb` | `sns.histplot(bins=50, kde=True, hue=)`, `plt.hist()` |
| 13 | Visualisasi — boxplot durasi per layanan (fig05) | Boxplot & violin | `../../latihan/m3d10-statistics.ipynb`, `../../latihan/M3D11 - Alifian Aurelyo Exercise.ipynb` | `sns.boxplot(x=, y=, hue=)`, `sns.violinplot(inner='quartile')`, `fig, axes = plt.subplots(2,2)` + `ax=axes[i,j]` |
| 14 | Visualisasi — SLA miss per cabang, RTS per payment (fig01, fig02, fig06) | Barplot & pie | `../../latihan/data_viz.ipynb`, `../../latihan/Salaries_Analysis.ipynb` | `sns.barplot(estimator='median')`, `Series.plot(kind='barh')`, `plt.gca().invert_yaxis()`, `plt.pie(autopct="%2.f%%", explode=)` |
| 15 | Visualisasi — heatmap service × status (fig07) | Heatmap | `../../latihan/data_cleaning_melb.ipynb`, `../../latihan/m3d16-CohortAnalysis.ipynb` | `sns.heatmap(annot=True, fmt=".2f", cmap='coolwarm'/'YlGnBu', linewidths=0.5)`, sumber data dari `df.pivot_table()` atau `.corr()` |
| 16 | Visualisasi — tren harian pengiriman (fig08) | Lineplot time series | `../../latihan/M3D13 - Alifian Aurelyo Exercise.ipynb`, `../../latihan/M3D13 - handson.ipynb` | `df.groupby(df['date'].dt.to_period('M')).size()`, `sns.lineplot(marker='o', estimator='sum', errorbar=None)`, `plt.xticks(rotation=45)` |
| 17 | Agregasi — metrik per cabang/layanan | Named aggregation & pivot | `../../latihan/Kopi_Nusantara_Template.ipynb`, `../../latihan/modul3-day7.ipynb`, `../../latihan/police_officer_pivot.ipynb` | `.agg(total=('col','sum'), n=('id','nunique'))`, `pd.pivot_table(index=, columns=, aggfunc='sum')`, `pd.crosstab()`, `.unstack()`, `.div(x.sum(axis=1), axis=0)` untuk proporsi |
| 18 | *(opsional)* Cohort analysis | Cohort & retensi | `../../latihan/m3d16-CohortAnalysis.ipynb` | `groupby('id')['date'].transform('min')`, `.dt.to_period('M')`, `pivot_table` → `.divide(size, axis=0)*100` → `sns.heatmap` |
| 19 | *(opsional)* Analisis geografis per `dest_city` | Folium map & choropleth | `../../latihan/M3D15 - Alifian Aurelyo Exercise.ipynb`, `../../latihan/m3d15 - handson tes 1.ipynb` | `folium.Map(location=, zoom_start=, tiles=)`, `folium.Marker(popup=, tooltip=)` + `df.iterrows()`, `folium.Choropleth(geo_data=, key_on='feature.properties.name')`, `peta.save('x.html')` |
| 20 | Storytelling — small multiples per cabang | Facet grid | `../../latihan/Kopi_Nusantara_Template.ipynb` | `sns.relplot(col=, col_wrap=4, kind='line')`, `g.set_titles("{col_name}")`, `g.axes.flat` + `ax.set_ylim()` untuk skala seragam, `sns.despine()` |

---

## Snippet Paling Sering Dipakai

```python
# Uji asosiasi kategorik (Hipotesis RTS: COD vs Prepaid)
tabel = pd.crosstab(df['payment_type'], df['status'])
stat, p, dof, expected = chi2_contingency(tabel)

# Beda rata-rata antar >2 grup (Hipotesis SLA antar region)
groups = [g['duration_days'].dropna() for _, g in df.groupby('region')]
stat, p = f_oneway(*groups)

# Aturan outlier IQR
q1, q3 = df[c].quantile(0.25), df[c].quantile(0.75)
iqr_val = q3 - q1
outlier = df[(df[c] < q1 - 1.5*iqr_val) | (df[c] > q3 + 1.5*iqr_val)]

# Proporsi baris (share per kategori, untuk stacked bar 100%)
share = tabel.div(tabel.sum(axis=1), axis=0)
```

---

## Belum Ada Rujukan di `latihan/`

Kebutuhan capstone yang **tidak** dicakup notebook latihan mana pun — harus dikerjakan dari nol atau cari referensi luar:

- **LRFM analysis** — tidak ada satu pun notebook yang melakukannya. `m3d16-CohortAnalysis.ipynb` hanya cohort retensi, bukan scoring LRFM.
- **Uji proporsi dua sampel** (z-test / `proportions_ztest`) — untuk membandingkan rate RTS COD vs Prepaid secara langsung. Latihan hanya punya Chi-Square, yang menguji asosiasi bukan selisih proporsi.
- **Uji non-parametrik** (Mann-Whitney U, Kruskal-Wallis) — relevan karena `duration_days` hampir pasti tidak normal, sedangkan latihan hanya mendemonstrasikan ANOVA parametrik.
- **Estimasi interval / confidence interval** — materi M2 D11 mencakupnya tapi tidak ada implementasinya di notebook.
- **Dashboard Tableau / Looker Studio** — tidak ada file latihan sama sekali (hanya `Sample - Superstore.hyper` sebagai artefak Tableau, tanpa workbook).
- **Export slide presentasi** — tidak ada rujukan; kerjakan manual.
- **SQL / BigQuery query untuk capstone** — `M3D20 - Handson.ipynb` hanya menunjukkan ETL round-trip `pandas_gbq`, bukan analisis SQL. Catatan: SQL sudah ditetapkan **tidak wajib** di `docs/planning.md` §3.

## Catatan Kualitas Notebook Latihan

Beberapa notebook mengandung bug atau bagian yang belum selesai — jangan disalin mentah:

- `M3D7 - handson.ipynb` — judul "Merge, Join, Concatenate" tapi tidak ada `merge` sama sekali; ada bug `df['OtherPay'] = df['OtherPay'].fillna` (method object, tidak dipanggil) dan typo kolom `Basepay`.
- `m3d7-exercise-jawaban.ipynb` — sel kode dikosongkan, hanya output lama tersisa. Pakai `M3D7 - Alifian Aurelyo Exercise.ipynb` sebagai kunci jawaban.
- `M3D6 - Alifian Aurelyo Exercise.ipynb` — ada `SettingWithCopyWarning`, nama kolom tidak konsisten (`Hobi`/`Hoby`/`hobi`).
- `modul3-day6.ipynb` — sel dijalankan tidak berurutan, output tidak konsisten (`salary` vs `gaji`).
- `m3d8-exercise.ipynb` — imputasi missing value (No.5) tidak pernah diterapkan sebelum `to_csv`.
- `data_cleaning_melb.ipynb`, `modul3-day7.ipynb` — memakai pola deprecated: `df[c].fillna(v, inplace=True)` (chained assignment) dan `aggfunc=np.sum`. Gunakan `df[c] = df[c].fillna(v)` dan `aggfunc='sum'`.
- `police_officer_pivot.ipynb`, `Salaries_Analysis.ipynb` — belum pernah dieksekusi, tidak ada output tersimpan.
