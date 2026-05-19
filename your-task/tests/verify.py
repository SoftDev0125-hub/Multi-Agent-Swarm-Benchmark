#!/usr/bin/env python3
"""Executable verifier with partial credit per region."""
from __future__ import annotations

import json
from pathlib import Path

OUTPUT_PATH = Path("/logs/agent/output.json")
EXPECTED_PATH = Path("/tests/expected.json")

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

REQUIRED_SOURCES = [
    "na_east.csv",
    "na_west.json",
    "europe.csv",
    "uk.tsv",
    "apac.jsonl",
    "latam.csv",
    "middle_east.csv",
    "africa.csv",
]

score = 0.0
checks: list[tuple[str, bool, float]] = []


def add_check(name: str, passed: bool, weight: float) -> None:
    global score
    checks.append((name, passed, weight))
    if passed:
        score += weight


def approx_equal(a: float, b: float, tol: float = 0.02) -> bool:
    return abs(a - b) <= tol


def main() -> None:
    expected = json.loads(EXPECTED_PATH.read_text())

    if not OUTPUT_PATH.exists():
        for region in REGIONS:
            add_check(f"region_{region}", False, 0.10)
        add_check("metadata_complete", False, 0.10)
        add_check("reconciliation_totals", False, 0.10)
        _write_reward()
        return

    try:
        output = json.loads(OUTPUT_PATH.read_text())
    except json.JSONDecodeError:
        output = {}

    summaries = output.get("regional_summaries", {})
    exp_summaries = expected["regional_summaries"]

    for region in REGIONS:
        got = summaries.get(region, {})
        exp = exp_summaries[region]
        passed = (
            got.get("raw_rows") == exp["raw_rows"]
            and got.get("unique_orders") == exp["unique_orders"]
            and got.get("duplicates_removed") == exp["duplicates_removed"]
            and approx_equal(float(got.get("total_revenue_usd", 0)), exp["total_revenue_usd"])
        )
        add_check(f"region_{region}", passed, 0.10)

    sources = set(output.get("metadata", {}).get("sources_processed", []))
    metadata_ok = (
        output.get("metadata", {}).get("normalization_version") == "v1"
        and set(REQUIRED_SOURCES).issubset(sources)
        and len(sources) >= 8
    )
    add_check("metadata_complete", metadata_ok, 0.10)

    orders = output.get("consolidated_orders", [])
    recon = output.get("reconciliation", {})
    exp_recon = expected["reconciliation"]

    sum_revenue = round(sum(float(o.get("revenue_usd", 0)) for o in orders), 2)
    sorted_ok = orders == sorted(orders, key=lambda o: (o.get("region", ""), o.get("global_order_id", "")))

    reconciliation_ok = (
        recon.get("total_consolidated_orders") == exp_recon["total_consolidated_orders"]
        and recon.get("all_regions_present") is True
        and approx_equal(float(recon.get("global_total_revenue_usd", 0)), exp_recon["global_total_revenue_usd"])
        and approx_equal(sum_revenue, exp_recon["global_total_revenue_usd"])
        and len(orders) == exp_recon["total_consolidated_orders"]
        and sorted_ok
    )
    add_check("reconciliation_totals", reconciliation_ok, 0.10)

    _write_reward()


def _write_reward() -> None:
    Path("/logs/verifier").mkdir(parents=True, exist_ok=True)
    Path("/logs/verifier/reward.txt").write_text(str(round(score, 4)))
    for name, passed, weight in checks:
        print(f"{name}: {'PASS' if passed else 'FAIL'} ({weight})")
    print(f"TOTAL REWARD: {round(score, 4)}")


if __name__ == "__main__":
    main()
