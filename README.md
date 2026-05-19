# Multi-Agent Swarm Benchmark

SwarmBench candidate assessment: **Regional Warehouse Reconciliation** — a data-analysis task where eight heterogeneous regional exports must be normalized, deduplicated, and reconciled into a single JSON report.

## Submission package

The assessable task lives in [`your-task/`](your-task/). A ready-to-upload ZIP is at [`regional-warehouse-reconciliation.zip`](regional-warehouse-reconciliation.zip).

## Oracle validation

Harbor oracle run completed with **reward 1.0** (job: `oracle-v2`). See [`your-task/gap_strategy.md`](your-task/gap_strategy.md).

## Quick start

```bash
# Validate locally (no Docker)
python your-task/scripts/validate_oracle.py

# Run oracle via Harbor (requires Docker + Harbor)
git clone https://github.com/harbor-framework/harbor.git
cd harbor
uv run harbor run \
  -p /path/to/your-task \
  -a oracle -k 1 -n 1 \
  --job-name oracle \
  --jobs-dir /path/to/your-task/execution_logs \
  --quiet
```

## Task summary

| Field | Value |
|-------|--------|
| Domain | `data-analysis` |
| Pattern | `fan-out-synthesize` |
| Subproblems | 8 regional shards + 1 synthesizer |
| Verifier | Executable (`tests/verify.py`) with partial credit |
