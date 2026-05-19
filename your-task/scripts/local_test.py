#!/usr/bin/env python3
from pathlib import Path
import json
import sys

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "solution"))
import reconcile

reconcile.INPUT_DIR = BASE / "environment" / "input_artifacts" / "regions"
out = BASE / "logs_agent" / "output.json"
reconcile.OUTPUT_PATH = out
reconcile.main()

# Inline verify
expected = json.loads((BASE / "tests" / "expected.json").read_text())
output = json.loads(out.read_text())
exp = expected["reconciliation"]
orders = output["consolidated_orders"]
sum_rev = round(sum(o["revenue_usd"] for o in orders), 2)
print("orders", len(orders), "expected", exp["total_consolidated_orders"])
print("sum_rev", sum_rev, "expected", exp["global_total_revenue_usd"])
for region, exp_s in expected["regional_summaries"].items():
    got = output["regional_summaries"].get(region, {})
    ok = got.get("unique_orders") == exp_s["unique_orders"] and abs(
        got.get("total_revenue_usd", 0) - exp_s["total_revenue_usd"]
    ) < 0.02
    print(region, "OK" if ok else "FAIL", got, exp_s)
