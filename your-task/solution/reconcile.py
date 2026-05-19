#!/usr/bin/env python3
"""Oracle reconciliation logic — normalizes all regional exports."""
from __future__ import annotations

import csv
import json
import re
from datetime import datetime
from pathlib import Path

INPUT_DIR = Path("/input_artifacts/regions")
OUTPUT_PATH = Path("/logs/agent/output.json")

FX = {"USD": 1.0, "EUR": 1.08, "GBP": 1.27, "JPY": 0.0067, "BRL": 0.18, "ZAR": 0.055}

REGIONS = [
    ("NA_EAST", "na_east.csv", "csv_standard"),
    ("NA_WEST", "na_west.json", "json_west"),
    ("EUROPE", "europe.csv", "csv_semicolon_eur"),
    ("UK", "uk.tsv", "tsv_gbp"),
    ("APAC", "apac.jsonl", "jsonl_mixed"),
    ("LATAM", "latam.csv", "csv_spanish"),
    ("MIDDLE_EAST", "middle_east.csv", "csv_partial_qty"),
    ("AFRICA", "africa.csv", "csv_zar_bom"),
]


def parse_date(value: str) -> str:
    value = value.strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y.%m.%d"):
        try:
            return datetime.strptime(value, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    raise ValueError(f"Unparseable date: {value}")


def to_usd(amount: float, currency: str) -> float:
    rate = FX.get(currency.upper())
    if rate is None:
        raise ValueError(f"Unknown currency: {currency}")
    return round(amount * rate, 2)


def dedupe_orders(orders: list[dict]) -> tuple[list[dict], int]:
    best: dict[str, dict] = {}
    for o in orders:
        oid = o["source_order_id"]
        if oid not in best or o["order_date_iso"] >= best[oid]["order_date_iso"]:
            if oid in best and o["order_date_iso"] == best[oid]["order_date_iso"]:
                if o["revenue_usd"] > best[oid]["revenue_usd"]:
                    best[oid] = o
            else:
                best[oid] = o
    deduped = list(best.values())
    return deduped, len(orders) - len(deduped)


def load_region(region_code: str, filename: str, fmt: str) -> tuple[list[dict], int]:
    path = INPUT_DIR / filename
    raw_rows = 0
    orders: list[dict] = []

    if fmt == "csv_standard":
        with path.open(newline="") as f:
            for row in csv.DictReader(f):
                raw_rows += 1
                qty = int(row["qty"])
                rev = to_usd(qty * float(row["unit_price"]), row["currency"])
                orders.append(
                    {
                        "global_order_id": f"{region_code}-{row['order_id']}",
                        "region": region_code,
                        "source_order_id": row["order_id"],
                        "sku": row["sku"],
                        "quantity": qty,
                        "revenue_usd": rev,
                        "order_date_iso": parse_date(row["order_date"]),
                    }
                )

    elif fmt == "json_west":
        data = json.loads(path.read_text())
        for row in data:
            raw_rows += 1
            qty = int(row["units"])
            rev = to_usd(qty * float(row["price_each"]), row["ccy"])
            orders.append(
                {
                    "global_order_id": f"{region_code}-{row['id']}",
                    "region": region_code,
                    "source_order_id": row["id"],
                    "sku": row["product_code"],
                    "quantity": qty,
                    "revenue_usd": rev,
                    "order_date_iso": parse_date(row["ts"]),
                }
            )

    elif fmt == "csv_semicolon_eur":
        with path.open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter=";"):
                raw_rows += 1
                qty = int(row["quantity"])
                price = float(str(row["unit_price"]).replace(",", "."))
                rev = to_usd(qty * price, row["currency"])
                orders.append(
                    {
                        "global_order_id": f"{region_code}-{row['order_id']}",
                        "region": region_code,
                        "source_order_id": row["order_id"],
                        "sku": row["sku"],
                        "quantity": qty,
                        "revenue_usd": rev,
                        "order_date_iso": parse_date(row["order_date"]),
                    }
                )

    elif fmt == "tsv_gbp":
        with path.open(newline="") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                raw_rows += 1
                qty = int(row["count"])
                rev = to_usd(qty * float(row["price_gbp"]), "GBP")
                orders.append(
                    {
                        "global_order_id": f"{region_code}-{row['order_ref']}",
                        "region": region_code,
                        "source_order_id": row["order_ref"],
                        "sku": row["item"],
                        "quantity": qty,
                        "revenue_usd": rev,
                        "order_date_iso": parse_date(row["placed"]),
                    }
                )

    elif fmt == "jsonl_mixed":
        for line in path.read_text().splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            raw_rows += 1
            qty = int(row["q"])
            rev = to_usd(qty * float(row["unit"]), row["cur"])
            orders.append(
                {
                    "global_order_id": f"{region_code}-{row['txn']}",
                    "region": region_code,
                    "source_order_id": row["txn"],
                    "sku": row["sku"],
                    "quantity": qty,
                    "revenue_usd": rev,
                    "order_date_iso": parse_date(row["d"]),
                }
            )

    elif fmt == "csv_spanish":
        with path.open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                raw_rows += 1
                qty = int(row["cantidad"])
                rev = to_usd(qty * float(row["precio_unitario"]), row["moneda"])
                orders.append(
                    {
                        "global_order_id": f"{region_code}-{row['id_pedido']}",
                        "region": region_code,
                        "source_order_id": row["id_pedido"],
                        "sku": row["codigo_producto"],
                        "quantity": qty,
                        "revenue_usd": rev,
                        "order_date_iso": parse_date(row["fecha"]),
                    }
                )

    elif fmt == "csv_partial_qty":
        with path.open(newline="") as f:
            for row in csv.DictReader(f):
                raw_rows += 1
                qty = int(row["quantity"]) if row.get("quantity") else 1
                rev = to_usd(qty * float(row["unit_price_usd"]), "USD")
                orders.append(
                    {
                        "global_order_id": f"{region_code}-{row['order']}",
                        "region": region_code,
                        "source_order_id": row["order"],
                        "sku": row["sku"],
                        "quantity": qty,
                        "revenue_usd": rev,
                        "order_date_iso": parse_date(row["date"]),
                    }
                )

    elif fmt == "csv_zar_bom":
        with path.open(newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                raw_rows += 1
                qty = int(row["qty"])
                rev = to_usd(qty * float(row["unit_price"]), row["currency"])
                orders.append(
                    {
                        "global_order_id": f"{region_code}-{row['order_id']}",
                        "region": region_code,
                        "source_order_id": row["order_id"],
                        "sku": row["sku"],
                        "quantity": qty,
                        "revenue_usd": rev,
                        "order_date_iso": parse_date(row["order_date"]),
                    }
                )

    else:
        raise ValueError(f"Unknown format: {fmt}")

    return orders, raw_rows


def main():
    regional_summaries = {}
    consolidated = []
    sources_processed = []

    for region_code, filename, fmt in REGIONS:
        orders, raw_rows = load_region(region_code, filename, fmt)
        deduped, dupes_removed = dedupe_orders(orders)
        total_rev = round(sum(o["revenue_usd"] for o in deduped), 2)
        regional_summaries[region_code] = {
            "source_file": filename,
            "raw_rows": raw_rows,
            "unique_orders": len(deduped),
            "duplicates_removed": dupes_removed,
            "total_revenue_usd": total_rev,
        }
        consolidated.extend(deduped)
        sources_processed.append(filename)

    consolidated.sort(key=lambda o: (o["region"], o["global_order_id"]))
    global_total = round(sum(o["revenue_usd"] for o in consolidated), 2)

    output = {
        "metadata": {
            "sources_processed": sources_processed,
            "normalization_version": "v1",
        },
        "regional_summaries": regional_summaries,
        "consolidated_orders": consolidated,
        "reconciliation": {
            "total_consolidated_orders": len(consolidated),
            "global_total_revenue_usd": global_total,
            "all_regions_present": len(regional_summaries) == 8,
            "cross_region_duplicate_ids_checked": 0,
        },
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
