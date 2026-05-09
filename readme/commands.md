# Commands

Run commands from this repository root.

## Available Targets

```bash
make list
```

## Development Mode

Run the host with RISC Zero dev mode enabled and write pprof data below
`artifacts/pprof`:

```bash
make risc0-dev
```

## Release Proof

Run the host in release/proving mode:

```bash
make risc0-prod
```

## Benchmark Report

Run the standalone multi-trial benchmark report:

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
make report-benchmark BLOCKS=1,4,16
make report-benchmark LOCK_FLAGS=
NO_COLOR=1 make report-benchmark
```

Benchmark artifacts are written below `artifacts/benchmarks/<timestamp>/`.

## Cleanup

Clean Rust build outputs:

```bash
make clean
```
