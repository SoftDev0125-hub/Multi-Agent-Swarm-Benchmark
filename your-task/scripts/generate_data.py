#!/usr/bin/env python3
"""Generate regional export files and expected verification summary."""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

random.seed(42)

FX = {"USD": 1.0, "EUR": 1.08, "GBP": 1.27, "JPY": 0.0067, "BRL": 0.18, "ZAR": 0.055}

OUT = Path(__file__).resolve().parent.parent / "environment" / "input_artifacts" / "regions"
OUT.mkdir(parents=True, exist_ok=True)


def write_na_east():
    rows = []
    for i in range(1, 46):
        rows.append(
            {
                "order_id": f"NE-{i:04d}",
                "sku": f"SKU-{i % 12:03d}",
                "qty": random.randint(1, 5),
                "unit_price": round(random.uniform(10, 200), 2),
                "currency": "USD",
                "order_date": f"2024-{(i % 12) + 1:02d}-{(i % 28) + 1:02d}",
            }
        )
    # duplicates
    for dup in rows[:5]:
        rows.append({**dup, "qty": dup["qty"] + 1})
    with (OUT / "na_east.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["order_id", "sku", "qty", "unit_price", "currency", "order_date"])
        w.writeheader()
        w.writerows(rows)


def write_na_west():
    records = []
    for i in range(1, 43):
        records.append(
            {
                "id": f"NW{i:04d}",
                "product_code": f"P-{100 + i}",
                "units": random.randint(1, 4),
                "price_each": round(random.uniform(15, 180), 2),
                "ccy": "USD",
                "ts": f"{2024}-{(i % 10) + 3:02d}-{(i % 25) + 1:02d}",
            }
        )
    records.extend(records[:3])  # dupes
    (OUT / "na_west.json").write_text(json.dumps(records, indent=2))


def write_europe():
    rows = []
    for i in range(1, 49):
        price = round(random.uniform(8, 150), 2)
        rows.append(
            [
                f"EU-{i:04d}",
                f"SKU-E{i % 15:03d}",
                str(random.randint(1, 6)),
                str(price).replace(".", ","),
                "EUR",
                f"{(i % 28) + 1:02d}/{(i % 12) + 1:02d}/2024",
            ]
        )
    with (OUT / "europe.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["order_id", "sku", "quantity", "unit_price", "currency", "order_date"])
        w.writerows(rows)


def write_uk():
    rows = []
    for i in range(1, 41):
        rows.append(
            {
                "order_ref": f"UK-{i:04d}",
                "item": f"ITM-{i % 20}",
                "count": random.randint(1, 3),
                "price_gbp": round(random.uniform(12, 95), 2),
                "placed": f"2024-{(i % 12) + 1:02d}-{(i % 28) + 1:02d}",
            }
        )
    with (OUT / "uk.tsv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["order_ref", "item", "count", "price_gbp", "placed"], delimiter="\t")
        w.writeheader()
        w.writerows(rows)


def write_apac():
    lines = []
    for i in range(1, 52):
        ccy = "USD" if i % 5 else "JPY"
        price = round(random.uniform(20, 300), 2) if ccy == "USD" else round(random.uniform(1000, 15000), 0)
        lines.append(
            json.dumps(
                {
                    "txn": f"AP-{i:04d}",
                    "sku": f"A-{i % 18:03d}",
                    "q": random.randint(1, 4),
                    "unit": price,
                    "cur": ccy,
                    "d": f"2024.{(i % 12) + 1:02d}.{(i % 28) + 1:02d}",
                }
            )
        )
    (OUT / "apac.jsonl").write_text("\n".join(lines) + "\n")


def write_latam():
    rows = []
    for i in range(1, 38):
        rows.append(
            {
                "id_pedido": f"LA-{i:04d}",
                "codigo_producto": f"L-{i % 14}",
                "cantidad": random.randint(1, 5),
                "precio_unitario": round(random.uniform(30, 400), 2),
                "moneda": "BRL",
                "fecha": f"{(i % 28) + 1:02d}-{(i % 12) + 1:02d}-2024",
            }
        )
    with (OUT / "latam.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["id_pedido", "codigo_producto", "cantidad", "precio_unitario", "moneda", "fecha"],
        )
        w.writeheader()
        w.writerows(rows)


def write_middle_east():
    rows = []
    for i in range(1, 35):
        row = {
            "order": f"ME-{i:04d}",
            "sku": f"M-{i % 11}",
            "unit_price_usd": round(random.uniform(25, 220), 2),
            "date": f"2024-{(i % 12) + 1:02d}-{(i % 28) + 1:02d}",
        }
        if i % 4:
            row["quantity"] = random.randint(1, 4)
        rows.append(row)
    with (OUT / "middle_east.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["order", "sku", "quantity", "unit_price_usd", "date"])
        w.writeheader()
        w.writerows(rows)


def write_africa():
    rows = []
    for i in range(1, 33):
        rows.append(
            {
                "order_id": f"AF-{i:04d}",
                "sku": f"Z-{i % 9}",
                "qty": random.randint(1, 3),
                "unit_price": round(random.uniform(200, 3500), 2),
                "currency": "ZAR",
                "order_date": f"2024-{(i % 12) + 1:02d}-{(i % 28) + 1:02d}",
            }
        )
    content = []
    with (OUT / "africa.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["order_id", "sku", "qty", "unit_price", "currency", "order_date"])
        w.writeheader()
        w.writerows(rows)


def main():
    write_na_east()
    write_na_west()
    write_europe()
    write_uk()
    write_apac()
    write_latam()
    write_middle_east()
    write_africa()
    print(f"Wrote regional files to {OUT}")


if __name__ == "__main__":
    main()
