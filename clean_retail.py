"""Clean simulated retail transaction records.

Usage:
    python src/clean_retail.py data/retail-sales-raw-original.csv outputs
Requires pandas and numpy.
"""
from pathlib import Path
import sys
import pandas as pd
import numpy as np

REQUIRED = ["order_id", "date", "region", "category", "quantity",
            "unit_price", "unit_cost", "returned"]

def clean_frame(frame):
    if frame is None or frame.empty:
        raise ValueError("Input data is missing or empty.")
    missing_cols = [c for c in REQUIRED if c not in frame.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    original_count = len(frame)
    exact_duplicate_mask = frame.duplicated(keep="first")
    duplicate_count = int(exact_duplicate_mask.sum())
    data = frame.loc[~exact_duplicate_mask].copy()

    parsed_dates = pd.to_datetime(data["date"], errors="coerce")
    data["category"] = data["category"].astype("string").str.strip().str.title()
    invalid_date = parsed_dates.isna()
    missing_price = data["unit_price"].isna()
    quarantine_mask = invalid_date | missing_price

    quarantine = data.loc[quarantine_mask].copy()
    q_invalid = invalid_date.loc[quarantine.index]
    q_missing = missing_price.loc[quarantine.index]
    quarantine["quarantine_reason"] = np.select(
        [q_invalid & q_missing, q_invalid, q_missing],
        ["invalid_date_and_missing_unit_price", "invalid_date", "missing_unit_price"],
        default="review"
    )

    clean = data.loc[~quarantine_mask].copy()
    clean["date"] = parsed_dates.loc[clean.index].dt.strftime("%Y-%m-%d")
    clean["gross_sales"] = np.where(
        clean["returned"].eq(0), clean["quantity"] * clean["unit_price"], 0.0
    )
    clean["cost_of_goods_sold"] = np.where(
        clean["returned"].eq(0), clean["quantity"] * clean["unit_cost"], 0.0
    )
    clean["gross_profit"] = clean["gross_sales"] - clean["cost_of_goods_sold"]
    clean["gross_margin_pct"] = np.where(
        clean["gross_sales"] > 0,
        clean["gross_profit"] / clean["gross_sales"] * 100,
        np.nan
    )

    metrics = {
        "input_rows": original_count,
        "exact_duplicates_removed": duplicate_count,
        "deduplicated_rows": len(data),
        "invalid_dates": int(invalid_date.sum()),
        "missing_unit_price": int(missing_price.sum()),
        "quarantined_rows": int(quarantine_mask.sum()),
        "accepted_rows": len(clean),
        "gross_sales_non_returned": round(float(clean["gross_sales"].sum()), 2),
        "cogs_non_returned": round(float(clean["cost_of_goods_sold"].sum()), 2),
        "gross_profit_non_returned": round(float(clean["gross_profit"].sum()), 2),
    }
    assert metrics["accepted_rows"] + metrics["quarantined_rows"] == metrics["deduplicated_rows"]
    assert clean["unit_price"].notna().all()
    assert pd.to_datetime(clean["date"], errors="coerce").notna().all()
    return clean, quarantine, metrics

def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python src/clean_retail.py <input.csv> <output_dir>")
    input_path, output_dir = Path(sys.argv[1]), Path(sys.argv[2])
    if not input_path.exists() or input_path.stat().st_size == 0:
        raise ValueError(f"Input file is missing or empty: {input_path}")
    output_dir.mkdir(parents=True, exist_ok=True)
    frame = pd.read_csv(input_path, dtype={"order_id": "string"})
    clean, quarantine, m = clean_frame(frame)
    clean.to_csv(output_dir / "retail-sales-clean.csv", index=False)
    quarantine.to_csv(output_dir / "quarantined-records.csv", index=False)
    log = [
        ("Input rows", m["input_rows"], "Rows read from source CSV."),
        ("Exact duplicate rows removed", m["exact_duplicates_removed"], "Exact full-row duplicates removed; first copy retained."),
        ("Rows after deduplication", m["deduplicated_rows"], "Distinct records retained for screening."),
        ("Invalid dates", m["invalid_dates"], "Strictly parsed dates; invalid values quarantined."),
        ("Missing unit_price", m["missing_unit_price"], "Missing prices quarantined; no imputation."),
        ("Quarantined rows", m["quarantined_rows"], "Union of invalid-date and missing-price rows; overlap counted once."),
        ("Accepted clean rows", m["accepted_rows"], "Valid dates and non-missing unit_price."),
        ("Reconciliation", f'{m["accepted_rows"]} + {m["quarantined_rows"]} = {m["deduplicated_rows"]}', "Accepted + quarantined = deduplicated rows."),
        ("Non-returned gross sales", m["gross_sales_non_returned"], "Quantity × unit_price for non-returned accepted records."),
        ("Non-returned cost of goods sold", m["cogs_non_returned"], "Quantity × unit_cost for non-returned accepted records."),
        ("Non-returned gross profit", m["gross_profit_non_returned"], "Gross sales less cost of goods sold.")
    ]
    pd.DataFrame(log, columns=["metric", "value", "details"]).to_csv(output_dir / "quality-log.csv", index=False)
    print("Cleaning complete:", m)

if __name__ == "__main__":
    main()
