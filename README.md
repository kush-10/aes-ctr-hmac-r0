# AES-CTR+HMAC RISC Zero Benchmark

Standalone release repository for the AES-192 CTR plus HMAC-SHA256-192 RISC
Zero benchmark target.

The guest proves authenticated encryption inside the zkVM. The host verifies the
receipt, checks the committed ciphertext and tag against expected values, and can
emit benchmark JSON for repeatable measurement.

## Start Here

Run commands from this repository root.

```bash
make list
make risc0-prod
```

Run the benchmark report workflow:

```bash
make report-benchmark
```

Useful overrides:

```bash
make report-benchmark TRIALS=3
make report-benchmark BLOCKS=1,4,16
make report-benchmark LOCK_FLAGS=
NO_COLOR=1 make report-benchmark
```

Defaults:

- `TRIALS=5`
- `BLOCKS=1,4,16,64`
- `LOCK_FLAGS=--require-clean`

## Repository Layout

- `aesencryption`: AES-192 CTR and HMAC-SHA256-192 implementation.
- `host`: RISC Zero host runner and JSON benchmark output.
- `methods`: RISC Zero method build wrapper.
- `methods/guest`: guest program that commits ciphertext and tag.
- `scripts`: standalone benchmark campaign/report script.
- `artifacts`: generated benchmark outputs.
- `readme`: detailed command, layout, results, and security notes.
- `SECURITY_GAME.txt`: security-game notes for the benchmark construction.

## More Detail

- `readme/commands.md`: command usage and options.
- `readme/layout.md`: code layout and execution flow.
- `readme/results.md`: curated local benchmark result locations.
- `readme/security.md`: benchmark security assumptions and limits.
