#!/usr/bin/env python3

import argparse
import hashlib
import json
import math
import os
import platform
import statistics
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


T_CRITICAL_975 = {
    1: 12.706,
    2: 4.303,
    3: 3.182,
    4: 2.776,
    5: 2.571,
    6: 2.447,
    7: 2.365,
    8: 2.306,
    9: 2.262,
    10: 2.228,
    11: 2.201,
    12: 2.179,
    13: 2.160,
    14: 2.145,
    15: 2.131,
    16: 2.120,
    17: 2.110,
    18: 2.101,
    19: 2.093,
    20: 2.086,
    21: 2.080,
    22: 2.074,
    23: 2.069,
    24: 2.064,
    25: 2.060,
    26: 2.056,
    27: 2.052,
    28: 2.048,
    29: 2.045,
    30: 2.042,
}


def color_enabled() -> bool:
    return "NO_COLOR" not in os.environ


def c(text: str, code: str) -> str:
    if not color_enabled():
        return text
    return f"\033[{code}m{text}\033[0m"


def utc_now_compact() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%SZ")


def command_output(command: list[str], cwd: Path):
    try:
        proc = subprocess.run(
            command,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout.strip()


def git_metadata(repo_root: Path) -> dict:
    status = command_output(["git", "status", "--short"], repo_root)
    commit = command_output(["git", "rev-parse", "HEAD"], repo_root)
    branch = command_output(["git", "rev-parse", "--abbrev-ref", "HEAD"], repo_root)
    return {
        "commit": commit,
        "short_commit": commit[:12] if commit else None,
        "branch": branch,
        "dirty": bool(status),
        "status_short": status.splitlines() if status else [],
    }


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_blocks(value: str) -> list[int]:
    blocks = []
    for part in value.replace(",", " ").split():
        block = int(part)
        if block < 1:
            raise ValueError("block counts must be >= 1")
        blocks.append(block)
    if not blocks:
        raise ValueError("at least one block count is required")
    return blocks


def try_parse_json(stdout: str):
    text = stdout.strip()
    if not text:
        return None
    for line in reversed(text.splitlines()):
        try:
            return json.loads(line)
        except json.JSONDecodeError:
            continue
    return None


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2), encoding="utf-8")


def run_trial(blocks: int, trial: int, trials: int, run_dir: Path, repo_root: Path) -> dict:
    benchmark_id = f"aes-ctr-hmac-{blocks}blk"
    command = ["cargo", "run", "-p", "host", "--release", "--", "--json", "--blocks", str(blocks)]
    logs_dir = run_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    stdout_path = logs_dir / f"{benchmark_id}.trial{trial}.stdout.log"
    stderr_path = logs_dir / f"{benchmark_id}.trial{trial}.stderr.log"

    print(f"[bench] {benchmark_id} trial {trial}/{trials}")
    started = datetime.now(timezone.utc)
    record = {
        "timestamp_utc": started.isoformat(),
        "benchmark_id": benchmark_id,
        "trial": trial,
        "command": command,
        "stdout_path": str(stdout_path.relative_to(repo_root)),
        "stderr_path": str(stderr_path.relative_to(repo_root)),
    }

    proc = subprocess.run(command, cwd=repo_root, capture_output=True, text=True, check=False)
    stdout_path.write_text(proc.stdout, encoding="utf-8")
    stderr_path.write_text(proc.stderr, encoding="utf-8")

    if proc.returncode != 0:
        record.update({"status": "error", "return_code": proc.returncode, "metrics": None})
        return record

    payload = try_parse_json(proc.stdout)
    if payload is None:
        record.update({"status": "parse_error", "return_code": proc.returncode, "metrics": None})
        return record

    record.update({"status": "ok", "return_code": proc.returncode, "metrics": payload})
    return record


def t_critical_975(sample_count: int) -> float:
    if sample_count <= 1:
        return 0.0
    return T_CRITICAL_975.get(sample_count - 1, 1.96)


def stat_block(values: list[float]) -> dict:
    if not values:
        return {}
    count = len(values)
    mean = statistics.fmean(values)
    stddev = statistics.stdev(values) if count > 1 else 0.0
    sem = stddev / math.sqrt(count) if count > 1 else 0.0
    margin = t_critical_975(count) * sem
    return {
        "count": count,
        "mean": mean,
        "median": statistics.median(values),
        "stddev": stddev,
        "sem": sem,
        "ci95_lower": mean - margin,
        "ci95_upper": mean + margin,
        "min": min(values),
        "max": max(values),
    }


def aggregate(records: list[dict]) -> list[dict]:
    grouped = {}
    for record in records:
        benchmark_id = record["benchmark_id"]
        item = grouped.setdefault(
            benchmark_id,
            {
                "benchmark_id": benchmark_id,
                "success_count": 0,
                "error_count": 0,
                "timings": {"prove_seconds": [], "verify_seconds": [], "total_seconds": []},
                "cycles": {"total_cycles": [], "user_cycles": [], "paging_cycles": [], "reserved_cycles": []},
                "params": {},
            },
        )
        if record.get("status") != "ok":
            item["error_count"] += 1
            continue
        item["success_count"] += 1
        metric = record["metrics"]
        item["params"] = metric.get("params", {})
        for key in item["timings"]:
            value = metric.get("timings", {}).get(key)
            if value is not None:
                item["timings"][key].append(float(value))
        for key in item["cycles"]:
            value = metric.get("cycles", {}).get(key)
            if value is not None:
                item["cycles"][key].append(float(value))

    rows = []
    for item in grouped.values():
        rows.append(
            {
                "benchmark_id": item["benchmark_id"],
                "success_count": item["success_count"],
                "error_count": item["error_count"],
                "params": item["params"],
                "timings": {key: stat_block(values) for key, values in item["timings"].items()},
                "cycles": {key: stat_block(values) for key, values in item["cycles"].items()},
            }
        )
    rows.sort(key=lambda row: row["params"].get("num_blocks", 0))
    return rows


def stat_value(row: dict, family: str, metric: str, name: str):
    return row.get(family, {}).get(metric, {}).get(name)


def fmt_seconds(value) -> str:
    return "-" if value is None else f"{float(value):.3f}"


def fmt_int(value) -> str:
    return "-" if value is None else f"{int(round(float(value))):,}"


def fmt_ci(block: dict) -> str:
    if not block:
        return "-"
    return f"{fmt_seconds(block.get('ci95_lower'))}..{fmt_seconds(block.get('ci95_upper'))}"


def ns_per_trace_cycle(row: dict):
    total_seconds = stat_value(row, "timings", "total_seconds", "median")
    total_cycles = stat_value(row, "cycles", "total_cycles", "median")
    if total_seconds is None or not total_cycles:
        return None
    return float(total_seconds) * 1_000_000_000.0 / float(total_cycles)


def table(headers: list[str], rows: list[list[str]]) -> None:
    widths = [len(header) for header in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))
    border = "+" + "+".join("-" * (width + 2) for width in widths) + "+"
    print(c(border, "36"))
    print(c("| " + " | ".join(header.ljust(widths[i]) for i, header in enumerate(headers)) + " |", "1;36"))
    print(c(border, "36"))
    for row in rows:
        print("| " + " | ".join(cell.ljust(widths[i]) for i, cell in enumerate(row)) + " |")
    print(c(border, "36"))


def print_summary(rows: list[dict], run_dir: Path, repo_root: Path, git_meta: dict) -> None:
    dirty = "dirty" if git_meta.get("dirty") else "clean"
    commit = git_meta.get("short_commit") or "unknown"
    print(c("AES-CTR+HMAC Report Benchmark", "1;35"))
    print(f"Commit lock : {c(commit, '1;32')} ({dirty})")
    print(f"Run dir     : {run_dir.relative_to(repo_root)}")
    print()
    table(
        ["Benchmark", "n", "Mean Prove s", "Median s", "Stddev s", "95% CI s", "Trace Cycles", "User Cycles", "ns/Trace Cyc"],
        [
            [
                row["benchmark_id"],
                str(row["success_count"]),
                fmt_seconds(stat_value(row, "timings", "prove_seconds", "mean")),
                fmt_seconds(stat_value(row, "timings", "prove_seconds", "median")),
                fmt_seconds(stat_value(row, "timings", "prove_seconds", "stddev")),
                fmt_ci(row.get("timings", {}).get("prove_seconds", {})),
                fmt_int(stat_value(row, "cycles", "total_cycles", "median")),
                fmt_int(stat_value(row, "cycles", "user_cycles", "median")),
                "-" if ns_per_trace_cycle(row) is None else f"{ns_per_trace_cycle(row):.1f}",
            ]
            for row in rows
        ],
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run standalone AES-CTR+HMAC benchmark report")
    parser.add_argument("--trials", type=int, default=5)
    parser.add_argument("--blocks", default="1,4,16,64")
    parser.add_argument("--require-clean", action="store_true")
    args = parser.parse_args()

    if args.trials < 1:
        parser.error("--trials must be >= 1")

    repo_root = Path(__file__).resolve().parents[1]
    blocks = parse_blocks(args.blocks)
    git_meta = git_metadata(repo_root)
    if args.require_clean and git_meta["dirty"]:
        print("[bench] refusing to run: git working tree is dirty", file=sys.stderr)
        for line in git_meta["status_short"]:
            print(f"[bench] dirty: {line}", file=sys.stderr)
        return 2

    run_id = utc_now_compact()
    run_dir = repo_root / "artifacts" / "benchmarks" / run_id
    raw_dir = run_dir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    manifest = {
        "run_id": run_id,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "trials": args.trials,
        "blocks": blocks,
        "platform": {"system": platform.system(), "release": platform.release(), "machine": platform.machine()},
        "benchmark_lock": {
            "require_clean": args.require_clean,
            "git": git_meta,
            "script_sha256": file_sha256(Path(__file__).resolve()),
            "tools": {
                "cargo": command_output(["cargo", "--version"], repo_root),
                "rustc": command_output(["rustc", "--version"], repo_root),
                "python3": command_output(["python3", "--version"], repo_root),
            },
        },
    }
    write_json(run_dir / "run_manifest.json", manifest)

    records = []
    for trial in range(1, args.trials + 1):
        for block_count in blocks:
            record = run_trial(block_count, trial, args.trials, run_dir, repo_root)
            records.append(record)
            write_json(raw_dir / f"{record['benchmark_id']}.trial{trial}.json", record)

    rows = aggregate(records)
    aggregate_payload = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "run_dir": str(run_dir.relative_to(repo_root)),
        "benchmarks": rows,
    }
    write_json(run_dir / "aggregated.json", aggregate_payload)
    print_summary(rows, run_dir, repo_root, git_meta)
    return 0 if all(record.get("status") == "ok" for record in records) else 1


if __name__ == "__main__":
    raise SystemExit(main())
