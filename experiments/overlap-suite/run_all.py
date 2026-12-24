#!/usr/bin/env python3
"""Replay runner for all 50 overlap-suite tasks (T01-T50) in deterministic order.

Usage:
    python3 -I experiments/overlap-suite/run_all.py /path/to/inputs
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys


def main() -> None:
    ap = argparse.ArgumentParser(description="Run all 50 overlap-suite tasks (T01-T50).")
    ap.add_argument("inputs_root", type=Path, help="External data root containing S19A and S06")
    ap.add_argument("--out-dir", type=Path, default=None, help="Output directory for JSON results")
    args = ap.parse_args()

    suite = Path(__file__).resolve().parent
    tasks_dir = suite / "tasks"
    out_dir = args.out_dir if args.out_dir is not None else (suite / "results")
    out_dir.mkdir(parents=True, exist_ok=True)

    for i in range(1, 51):
        script = tasks_dir / f"t{i:02d}.py"
        out_json = out_dir / f"t{i:02d}.json"
        cmd = [sys.executable, "-I", str(script), str(args.inputs_root), "--out", str(out_json)]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            sys.stderr.write(f"[FAIL] t{i:02d}.py exited {proc.returncode}\n{proc.stderr}\n")
            sys.exit(proc.returncode)
        line = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else f"T{i:02d} OK"
        print(line)

    fwer = json.loads((suite / "results" / "fwer_summary.json").read_text())
    print("\n=== 50-TASK REPLAY COMPLETE ===")
    print(f"Combined verdict: {fwer['verdict']} | scored={fwer['n_scored_hypotheses']} | "
          f"FWER<0.05={len(fwer['fwer_p_lt_05_combined'])} | "
          f"FDR<0.05(combined)={len(fwer['fdr_q_lt_05_combined'])}")


if __name__ == "__main__":
    main()
