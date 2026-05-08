# AES-CTR+HMAC RISC Zero Benchmark

Standalone release repository for the final AES-192-CTR plus HMAC-SHA256-192
RISC Zero benchmark target.

The guest proves authenticated encryption inside the zkVM. The host verifies the
receipt, checks the committed ciphertext/tag against expected values, and emits
benchmark JSON for repeatable measurement.

## Requirements

- Rust and Cargo.
- RISC Zero toolchain support installed through the normal `rzup` workflow.
- Python 3 for the benchmark report command.

## Commands

Run a release proof:

```bash
make risc0-prod
```

Run the commit-locked multi-trial benchmark report:

```bash
make report-benchmark
```

Defaults:

- `TRIALS=5`
- `BLOCKS=1,4,16,64`
- `LOCK_FLAGS=--require-clean`

Examples:

```bash
make report-benchmark TRIALS=3
make report-benchmark LOCK_FLAGS=
NO_COLOR=1 make report-benchmark
```

Benchmark artifacts are written under `artifacts/benchmarks/<timestamp>/` and are
ignored by git. The terminal output includes mean/median proving time,
variability, confidence intervals, trace/user cycles, and nanoseconds per trace
cycle.

## Layout

- `aesencryption`: AES-192 CTR and HMAC-SHA256-192 implementation.
- `host`: RISC Zero host runner and JSON benchmark output.
- `methods`: RISC Zero guest method build wrapper.
- `methods/guest`: guest program that commits ciphertext and tag.
- `scripts/report_benchmark.py`: standalone benchmark campaign/report script.

## Security Notes

This repository uses fixed NIST-style test material for benchmarking. Production
use must provide fresh IVs/nonces, independent encryption/MAC keys, and an
external transport identity layer where sender identity matters.
