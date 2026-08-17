"""
02_cleaning.py - ETL & cleansing dataset JNE (Capstone Modul 3)

Sumber : data/raw/   (READ-ONLY, tidak diubah)
Tujuan : data/processed/

Keputusan cleaning (disetujui user 2026-08-13, lihat docs/planning.md bag. 5):
1. Normalisasi service_type -> REG / YES / OKE (9 varian raw dipetakan).
2. Threshold SLA: YES<=1 hari, REG<=3 hari, OKE<=5 hari.
   Hanya dievaluasi utk status 'Delivered' dgn timeline valid.
3. Logical error (delivered_date < pickup_date) -> is_valid_timeline=False;
   baris TETAP dipertahankan, hanya dikeluarkan dari analisis durasi/SLA.
4. Anomali berat (<=0 kg atau >100 kg) -> kolom weight_anomaly;
   imputasi median-per-layanan ke weight_kg_clean; weight_kg asli dipertahankan.
5. customer_type missing -> 'Unknown'.
"""

import json
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
OUT = BASE / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

SLA_DAYS = {"YES": 1, "REG": 3, "OKE": 5}

SERVICE_MAP = {
    "REG": "REG",
    "reg": "REG",
    "Reguler": "REG",
    "YES": "YES",
    "yes": "YES",
    "Yakin Esok Sampai": "YES",
    "OKE": "OKE",
    "oke": "OKE",
    "Ongkos Kirim Ekonomis": "OKE",
}


def main() -> None:
    # ------------------------------------------------------------------ load
    cust = pd.read_csv(RAW / "jne_customers.csv")
    branch = pd.read_csv(RAW / "jne_branches.csv")
    ship = pd.read_csv(
        RAW / "jne_shipments.csv",
        parse_dates=["pickup_date", "delivered_date"],
    )

    report = {
        "input_rows": {
            "customers": len(cust),
            "branches": len(branch),
            "shipments": len(ship),
        }
    }

    # --------------------------------------- customers: missing customer_type
    n_missing_ct = int(cust["customer_type"].isna().sum())
    cust["customer_type"] = cust["customer_type"].fillna("Unknown")
    report["customers_type_missing_filled_unknown"] = n_missing_ct

    # --------------------------------------- shipments: normalisasi layanan
    ship["service_type_raw"] = ship["service_type"]
    ship["service_type"] = ship["service_type_raw"].map(SERVICE_MAP).fillna("UNKNOWN")
    report["service_type_mapping"] = (
        ship.groupby(["service_type_raw", "service_type"])
        .size()
        .reset_index(name="n")
        .to_dict("records")
    )
    n_unknown = int((ship["service_type"] == "UNKNOWN").sum())
    report["service_type_unknown_after_map"] = n_unknown
    if n_unknown:
        print(f"WARNING: {n_unknown} service_type tidak terpetakan!")

    # --------------------------------------- shipments: anomali berat
    w = ship["weight_kg"]
    ship["weight_anomaly"] = "ok"
    ship.loc[w <= 0, "weight_anomaly"] = "nonpositive"
    ship.loc[w > 100, "weight_anomaly"] = "over_100kg"
    report["weight_anomaly_counts"] = ship["weight_anomaly"].value_counts().to_dict()

    median_by_service = (
        ship.loc[ship["weight_anomaly"] == "ok"]
        .groupby("service_type")["weight_kg"]
        .median()
        .to_dict()
    )
    ship["weight_kg_clean"] = w.where(
        ship["weight_anomaly"] == "ok",
        ship["service_type"].map(median_by_service),
    )
    report["weight_median_per_service_kg"] = median_by_service

    # --------------------------------------- shipments: timeline & SLA
    ship["duration_hours"] = (
        (ship["delivered_date"] - ship["pickup_date"]).dt.total_seconds() / 3600
    ).round(1)
    ship["is_valid_timeline"] = ship["duration_hours"] >= 0
    report["logical_error_rows"] = int((~ship["is_valid_timeline"]).sum())

    ship["duration_days"] = (ship["duration_hours"] / 24).round(2)
    ship["sla_threshold_days"] = ship["service_type"].map(SLA_DAYS)

    sla_mask = (ship["status"] == "Delivered") & ship["is_valid_timeline"]
    ship["sla_miss"] = pd.Series(pd.NA, index=ship.index, dtype="boolean")
    ship.loc[sla_mask, "sla_miss"] = (
        ship.loc[sla_mask, "duration_days"] > ship.loc[sla_mask, "sla_threshold_days"]
    )
    report["sla_evaluated_rows"] = int(sla_mask.sum())
    report["sla_miss_by_service"] = (
        ship.loc[sla_mask]
        .groupby("service_type")["sla_miss"]
        .agg(miss="sum", total="count", rate="mean")
        .reset_index()
        .to_dict("records")
    )

    # --------------------------------------- enrichment dimensi
    ship = ship.merge(
        branch[["branch_code", "region"]],
        left_on="origin_branch",
        right_on="branch_code",
        how="left",
    ).drop(columns=["branch_code"])
    ship = ship.merge(
        cust.rename(columns={"city": "sender_city"})[
            ["customer_id", "sender_city", "customer_type"]
        ],
        left_on="sender_id",
        right_on="customer_id",
        how="left",
    ).drop(columns=["customer_id"])
    report["enrich_missing_region"] = int(ship["region"].isna().sum())
    report["enrich_missing_sender_city"] = int(ship["sender_city"].isna().sum())

    # --------------------------------------- quick insight RTS per payment
    report["rts_rate_by_payment"] = (
        ship.groupby("payment_type")["status"]
        .apply(lambda s: round((s == "RTS").mean(), 4))
        .to_dict()
    )

    # --------------------------------------- tulis output
    ship.to_csv(OUT / "jne_shipments_clean.csv", index=False)
    cust.to_csv(OUT / "jne_customers_clean.csv", index=False)
    branch.to_csv(OUT / "jne_branches_clean.csv", index=False)
    report["output_rows"] = {
        "shipments": len(ship),
        "customers": len(cust),
        "branches": len(branch),
    }
    (OUT / "cleaning_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8",
    )

    # --------------------------------------- ringkasan layar
    print("=" * 70)
    print("CLEANING SELESAI")
    print("=" * 70)
    print(f"shipments out : {len(ship):,} baris, {ship.shape[1]} kolom")
    print(f"customers out : {len(cust):,} baris (Unknown diisi: {n_missing_ct:,})")
    print(f"branches out  : {len(branch):,} baris")
    print(f"logical error : {report['logical_error_rows']:,} baris (is_valid_timeline=False)")
    print(f"SLA dievaluasi: {sla_mask.sum():,} paket Delivered valid")
    for r in report["sla_miss_by_service"]:
        print(
            f"  {r['service_type']}: miss {int(r['miss']):,}/{int(r['total']):,}"
            f" ({r['rate']*100:.1f}%)"
        )
    print("RTS rate :", report["rts_rate_by_payment"])
    print(f"Output    : {OUT}")


if __name__ == "__main__":
    main()