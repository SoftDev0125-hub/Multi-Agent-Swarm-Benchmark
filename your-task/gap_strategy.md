# Gap Strategy

## Why Single-Agent Should Struggle

- Number of artifacts: 8 regional export files (CSV, TSV, JSON, JSONL) with different schemas
- Estimated input size: ~350 order rows across ~180 KB of heterogeneous tabular data
- Coverage pressure: Must process every file; skipping one region fails regional checks (10% credit each)
- Reconciliation pressure: FX conversion, date parsing, per-region deduplication, and global total consistency
- Expected failure mode: Incomplete artifact coverage, wrong delimiter/encoding handling (e.g. Europe semicolon, Africa BOM), missed duplicate rules, or inconsistent global totals under timeout

## Why Multi-Agent Should Succeed

- Natural subproblems: One normalization task per region/file format
- Sub-agent ownership plan: Each map agent owns a single file and produces shard summary + orders
- Reducer strategy: Synthesizer merges shards, verifies all 8 sources present, sorts orders, validates totals
- Why final synthesis is verifiable: Executable verifier checks per-region counts/revenue (partial credit) and global reconciliation fields

## Expected Score Pattern

- Oracle expected score: 1.0
- Single-agent expected score: 0.45–0.60 (likely misses 2–4 regions or miscalculates FX/dedup)
- Multi-agent expected score: 0.90–1.0
- Target gap: ≥ 40 percentage points (production target)

## Oracle Validation

- Oracle run completed: yes
- Oracle reward: 1.0
- Notes: Harbor oracle run (`harbor run -a oracle`) completed successfully in 2m 59s with mean reward 1.0 (job: `oracle-v2`). Dockerfile uses minimal `python:3.11-slim` (no apt packages) for fast builds.
