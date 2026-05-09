# Results

Benchmark outputs are written below `artifacts/benchmarks/<timestamp>/`.

Current curated local run:

```text
artifacts/benchmarks/20260508-210521Z
```

That run contains:

- `run_manifest.json`: benchmark metadata.
- `raw`: per-target/trial JSON records.
- `logs`: captured stdout and stderr logs.

Regenerate results with:

```bash
make report-benchmark TRIALS=5
```
