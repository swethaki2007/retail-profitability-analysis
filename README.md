# Retail Profitability — Transaction Cleaning

## Project scope
This is a simulated retail-data cleaning exercise. The supplied dataset is fictional practice data, not a real client dataset. The task brief asks for inspection of duplicate order IDs, invalid dates and missing prices, plus a clean CSV, quality log, validation evidence and reproducible documentation.

## Inputs
- `data/retail-sales-raw-original.csv` — unchanged copy of the supplied 525-row, 8-field CSV.
- `data/data-dictionary.xlsx` is the supplied field dictionary (also retained in the project root package when delivered).
- `data/validation-template-original.csv` — unchanged copy of the supplied validation template.

The field dictionary describes `order_id` as a synthetic identifier, `date` as ISO date/time, and the remaining fields as fictional retail values. `returned` is represented as 0/1 in the supplied file.

## Tools and setup
Python 3, pandas and numpy.

```bash
pip install pandas numpy
python src/clean_retail.py data/retail-sales-raw-original.csv outputs
```

## Workflow and decisions
1. Read the original CSV while preserving `order_id` as text.
2. Count and remove exact full-row duplicates, retaining the first copy. Repeated `order_id` values were inspected; in this file the repeated IDs correspond to exact duplicate rows. Distinct transactions are not removed merely because their amounts match.
3. Parse dates strictly with `pandas.to_datetime(..., errors="coerce")`. Unparseable dates are quarantined.
4. Trim category whitespace and standardise category labels to title case.
5. Quarantine records with missing `unit_price`; no price is imputed.
6. Keep accepted rows only when both date is valid and `unit_price` is present. The quarantined file includes a reason field.
7. For accepted, non-returned records (`returned == 0`), calculate `gross_sales = quantity × unit_price`, `cost_of_goods_sold = quantity × unit_cost`, and `gross_profit = gross_sales - cost_of_goods_sold`. Returned records remain in the clean dataset but have zero sales/COGS/profit in these calculated fields.

## Assumptions
- Exact duplicate means all original field values match; first occurrence is retained.
- A missing unit price makes the row unsuitable for the requested sales calculation, so it is quarantined rather than estimated.
- A date that cannot be parsed is invalid and quarantined.
- `returned == 1` is treated as returned and excluded from sales/profit totals. The source does not specify partial returns, refunds, taxes, shipping, discounts or return timing.
- `unit_cost` is used as the unit cost for a simple gross-profit calculation. No overhead or operating expenses are supplied.

## Outputs
- `outputs/retail-sales-clean.csv` — accepted, cleaned records plus derived profitability fields.
- `outputs/quarantined-records.csv` — rows excluded from the clean dataset, with reason.
- `outputs/quality-log.csv` — counts, reconciliation and headline calculations.
- `outputs/validation-results.csv` — three required validation cases, expected and observed outcomes, and evidence references.

## Validation
The normal-data case reconciles accepted and quarantined rows to the deduplicated row count. The missing/empty-input case is checked by the `clean_frame` guard and CLI input check. The constraint case verifies that missing prices and invalid dates do not enter the clean output. See `outputs/validation-results.csv` and assertions in `src/clean_retail.py`.

## Limitations
This is data preparation for a simulated exercise, not audited financial reporting. Profitability is limited to gross profit based on supplied unit prices and unit costs. There is no external enrichment, no inferred replacement prices, and no claim that the dataset represents a real retailer. The script does not infer whether duplicate order IDs with differing row contents are legitimate split lines or conflicts; those would require business rules or review.
