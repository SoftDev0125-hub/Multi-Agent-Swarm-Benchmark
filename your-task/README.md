# Regional Warehouse Reconciliation (SwarmBench)

SwarmBench data-analysis task: reconcile eight heterogeneous regional order exports into a single JSON report.

## Quick validation (no Docker)

```bash
python scripts/validate_oracle.py
# Expected: Computed reward: 1.0
```

## Harbor oracle run

1. Start Docker Desktop.
2. Clone Harbor: `git clone https://github.com/harbor-framework/harbor.git`
3. From the `harbor` directory:

```bash
uv run harbor run \
  -p /path/to/your-task \
  -a oracle \
  -k 1 \
  -n 1 \
  --job-name "oracle" \
  --jobs-dir /path/to/your-task/execution_logs \
  --quiet
```

Expected: `reward = 1.0`

## Submission ZIP

Include only the required task files (exclude `execution_logs/`, `scripts/`, `logs_agent/`, `README.md` unless your submission allows extras).
