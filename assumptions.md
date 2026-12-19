# Assumptions and decisions

- Preserve `order_id` as text; do not convert synthetic identifiers to numbers.
- Remove only exact full-row duplicates, keeping the first occurrence.
- Inspect repeated order IDs; do not deduplicate solely on matching IDs or amounts when row content differs.
- Parse dates strictly. Invalid dates are quarantined rather than guessed.
- Trim category labels and convert them to title case (for example, `home ` becomes `Home`).
- Missing `unit_price` rows are quarantined; no imputation is performed.
- A row is accepted only if its date is valid and unit price is present.
- Retain returned rows in the clean transaction file, but exclude them from gross sales, COGS and gross-profit totals by setting those calculated amounts to zero.
- Calculate simple gross profit as quantity × (unit_price − unit_cost) for non-returned accepted rows.
- No assumptions are made about taxes, shipping, discounts, overhead, refunds or partial returns because these are not described in the supplied fields.
