"""01_data_profiling.py - Profiling awal dataset mentah JNE (read-only dari data/raw/).

Tujuan: cek struktur, missing values, duplikat, dan anomali awal
sebelum tahap cleaning. Output hanya ke stdout.
"""
import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
pd.set_option("display.width", 200)

RAW = "data/raw"

def sep(title):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)

# ---------- Load ----------
cust = pd.read_csv(f"{RAW}/jne_customers.csv")
br = pd.read_csv(f"{RAW}/jne_branches.csv")
ship = pd.read_csv(f"{RAW}/jne_shipments.csv", low_memory=False)

sep("SHAPE")
print(f"jne_customers : {cust.shape[0]:>8,} rows x {cust.shape[1]} cols")
print(f"jne_branches  : {br.shape[0]:>8,} rows x {br.shape[1]} cols")
print(f"jne_shipments : {ship.shape[0]:>8,} rows x {ship.shape[1]} cols")

sep("DTYPES & HEAD")
for name, df in [("customers", cust), ("branches", br), ("shipments", ship)]:
    print(f"\n--- {name} ---")
    print(df.dtypes.to_string())
    print(df.head(3).to_string())

sep("MISSING VALUES")
for name, df in [("customers", cust), ("branches", br), ("shipments", ship)]:
    miss = df.isna().sum()
    miss = miss[miss > 0]
    print(f"\n--- {name} ---")
    if miss.empty:
        print("Tidak ada missing values")
    else:
        for c, v in miss.items():
            print(f"{c:<15} {v:>8,}  ({v/len(df)*100:.2f}%)")

sep("DUPLIKAT")
print(f"customers: duplikat customer_id = {cust['customer_id'].duplicated().sum():,}")
print(f"branches : duplikat branch_code = {br['branch_code'].duplicated().sum():,}")
print(f"shipments: duplikat awb_number  = {ship['awb_number'].duplicated().sum():,} dari {len(ship):,}")

sep("VALUE COUNTS - shipments")
for col in ["service_type", "payment_type", "status"]:
    print(f"\n--- {col} ---")
    vc = ship[col].value_counts(dropna=False)
    for k, v in vc.items():
        print(f"{str(k):<25} {v:>8,}  ({v/len(ship)*100:.2f}%)")

sep("VALUE COUNTS - customers")
print(cust["customer_type"].value_counts(dropna=False).to_string())

sep("VALUE COUNTS - branches.region")
print(br["region"].value_counts(dropna=False).to_string())

sep("NUMERIK & TANGGAL")
w = ship["weight_kg"]
print(f"weight_kg: min={w.min()}, max={w.max()}, mean={w.mean():.3f}, median={w.median():.3f}")
print(f"weight <= 0   : {(w <= 0).sum():,}")
print(f"weight > 100  : {(w > 100).sum():,}")

pu = pd.to_datetime(ship["pickup_date"], errors="coerce")
dv = pd.to_datetime(ship["delivered_date"], errors="coerce")
print(f"\npickup_date   : {pu.min()} s/d {pu.max()} | unparseable={pu.isna().sum():,}")
print(f"delivered_date: {dv.min()} s/d {dv.max()} | unparseable={dv.isna().sum():,}")

sep("LOGICAL ERROR CHECK")
bad = (ship["status"] == "Delivered") & (dv < pu)
print(f"Delivered tapi delivered_date < pickup_date : {bad.sum():,} ({bad.mean()*100:.2f}%)")
neg_dur = ((dv - pu).dt.total_seconds() < 0)
print(f"Semua status dgn durasi negatif             : {neg_dur.sum():,}")

sep("REFERENTIAL INTEGRITY")
orphan_sender = ~ship["sender_id"].isin(cust["customer_id"])
orphan_branch = ~ship["origin_branch"].isin(br["branch_code"])
print(f"sender_id tak ada di customers      : {orphan_sender.sum():,}")
print(f"origin_branch tak ada di branches   : {orphan_branch.sum():,}")
missing_ctype = ship[orphan_sender | ship["sender_id"].isna()]
print(f"shipment tanpa sender_id valid      : {missing_ctype.shape[0]:,}")
