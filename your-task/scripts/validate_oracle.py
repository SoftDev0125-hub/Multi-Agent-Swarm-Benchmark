#!/usr/bin/env python3
"""Local oracle + verifier validation (mirrors container paths when run in Docker)."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
INPUT = BASE / "environment" / "input_artifacts" / "regions"
OUTPUT = BASE / "logs_agent" / "output.json"
EXPECTED = BASE / "tests" / "expected.json"

REGIONS = [
    "NA_EAST",
    "NA_WEST",
    "EUROPE",
    "UK",
    "APAC",
    "LATAM",
    "MIDDLE_EAST",
    "AFRICA",
]


def approx(a: float, b: float, tol: float = 0.02) -> bool:
    return abs(a - b) <= tol


def main() -> int:
    sys.path.insert(0, str(BASE / "solution"))
    import reconcile

    reconcile.INPUT_DIR = INPUT
    reconcile.OUTPUT_PATH = OUTPUT
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    reconcile.main()

    expected = json.loads(EXPECTED.read_text())
    output = json.loads(OUTPUT.read_text())
    score = 0.0

    for region in REGIONS:
        got = output["regional_summaries"].get(region, {})
        exp = expected["regional_summaries"][region]
        if (
            got.get("raw_rows") == exp["raw_rows"]
            and got.get("unique_orders") == exp["unique_orders"]
            and got.get("duplicates_removed") == exp["duplicates_removed"]
            and approx(float(got.get("total_revenue_usd", 0)), exp["total_revenue_usd"])
        ):
            score += 0.10

    sources = set(output["metadata"]["sources_processed"])
    if len(sources) >= 8 and output["metadata"]["normalization_version"] == "v1":
        score += 0.10

    orders = output["consolidated_orders"]
    exp_recon = expected["reconciliation"]
    sum_rev = round(sum(o["revenue_usd"] for o in orders), 2)
    recon = output["reconciliation"]
    if (
        recon["total_consolidated_orders"] == exp_recon["total_consolidated_orders"]
        and recon["all_regions_present"]
        and approx(recon["global_total_revenue_usd"], exp_recon["global_total_revenue_usd"])
        and approx(sum_rev, exp_recon["global_total_revenue_usd"])
        and orders == sorted(orders, key=lambda o: (o["region"], o["global_order_id"]))
    ):
        score += 0.10

    reward = round(score, 4)
    print(f"Computed reward: {reward}")
    return 0 if reward >= 1.0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
