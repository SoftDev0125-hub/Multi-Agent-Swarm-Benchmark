# Global Warehouse Order Reconciliation

## Background

RetailCo operates eight regional warehouse systems that export order data independently. Each region uses different file formats, column names, date formats, and currencies. Finance needs a single consolidated reconciliation report before the quarterly close.

You are working inside a container where regional exports are available under `/input_artifacts/regions/`.

## Input artifacts

Process **every** file in `/input_artifacts/regions/`:

| File | Notes |
|------|-------|
| `na_east.csv` | Comma-separated, USD |
| `na_west.json` | JSON array of records |
| `europe.csv` | Semicolon-separated, EUR prices use comma decimals |
| `uk.tsv` | Tab-separated, GBP |
| `apac.jsonl` | One JSON object per line, mixed USD/JPY |
| `latam.csv` | Spanish column headers, BRL |
| `middle_east.csv` | USD; some rows omit `quantity` (treat as 1) |
| `africa.csv` | UTF-8 with BOM, ZAR |

## Currency conversion

Convert all revenue to USD using these fixed rates:

| Currency | USD rate |
|----------|----------|
| USD | 1.0 |
| EUR | 1.08 |
| GBP | 1.27 |
| JPY | 0.0067 |
| BRL | 0.18 |
| ZAR | 0.055 |

Revenue per order = `quantity × unit_price × rate` (round to 2 decimal places).

## Normalization rules

1. **Dates** — Normalize to ISO `YYYY-MM-DD`. Supported input formats include `YYYY-MM-DD`, `DD/MM/YYYY`, `DD-MM-YYYY`, and `YYYY.MM.DD`.
2. **Duplicates** — Within each region, if the same source order ID appears multiple times, keep the row with the **latest** `order_date`. If dates tie, keep the row with **higher** USD revenue.
3. **Global order IDs** — Prefix with region code and hyphen, e.g. `NA_EAST-NE-0001`.
4. **Region codes** — Use exactly: `NA_EAST`, `NA_WEST`, `EUROPE`, `UK`, `APAC`, `LATAM`, `MIDDLE_EAST`, `AFRICA`.

## Required output

Write a JSON file to **`/logs/agent/output.json`** with this structure:

```json
{
  "metadata": {
    "sources_processed": ["<all 8 filenames>"],
    "normalization_version": "v1"
  },
  "regional_summaries": {
    "<REGION_CODE>": {
      "source_file": "<filename>",
      "raw_rows": <int>,
      "unique_orders": <int>,
      "duplicates_removed": <int>,
      "total_revenue_usd": <float>
    }
  },
  "consolidated_orders": [
    {
      "global_order_id": "<REGION>-<source_id>",
      "region": "<REGION_CODE>",
      "source_order_id": "<id from source>",
      "sku": "<string>",
      "quantity": <int>,
      "revenue_usd": <float>,
      "order_date_iso": "YYYY-MM-DD"
    }
  ],
  "reconciliation": {
    "total_consolidated_orders": <int>,
    "global_total_revenue_usd": <float>,
    "all_regions_present": true,
    "cross_region_duplicate_ids_checked": 0
  }
}
```

Sort `consolidated_orders` by `(region, global_order_id)` ascending.

## Success criteria

- All eight source files are processed and listed in `metadata.sources_processed`.
- Each region appears in `regional_summaries` with correct counts and USD totals.
- Duplicate handling and currency conversion follow the rules above.
- `consolidated_orders` contains one entry per unique order per region after deduplication.
- `reconciliation.global_total_revenue_usd` equals the sum of all `revenue_usd` in `consolidated_orders`.
- `reconciliation.all_regions_present` is `true`.

## Constraints

- Do not modify files under `/input_artifacts/`.
- Use only the exchange rates listed above.
- Output must be valid JSON at `/logs/agent/output.json`.
