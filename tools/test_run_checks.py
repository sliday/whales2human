"""Offline tests for tools/run_checks.py.

Usage:
    python3 -I tools/test_run_checks.py
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().with_name("run_checks.py")
REPO_ROOT = Path(__file__).resolve().parents[1]


def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def main() -> None:
    # 1. --list prints curated checks
    ls = run([sys.executable, "-I", str(TOOL), "--list"])
    assert ls.returncode == 0
    for expected in (
        "tools/test_ledger_pilot.py",
        "tools/test_pr_hygiene.py",
        "tools/test_corpus_hygiene.py",
        "tools/test_replays.py",
    ):
        assert expected in ls.stdout, f"missing {expected} in {ls.stdout}"

    # 2. --only filters cleanly and returns 2 on no match
    filt = run([sys.executable, "-I", str(TOOL), "--root", str(REPO_ROOT), "--only", "check_whale_guides"])
    assert filt.returncode == 0 and "1/1 curated offline checks passed (partial list)." in filt.stdout, f"{filt.stdout} {filt.stderr}"

    nomatch = run([sys.executable, "-I", str(TOOL), "--only", "no-such-check-xyz"])
    assert nomatch.returncode == 2

    # 3. Missing script fails nonzero
    with tempfile.TemporaryDirectory() as tmp:
        miss = run([sys.executable, "-I", str(TOOL), "--root", tmp, "--only", "check_whale_guides"])
        assert miss.returncode == 1 and "MISSING" in miss.stderr

    # 4. Failing check script returns exit code 1
    with tempfile.TemporaryDirectory() as tmp2:
        tdir = Path(tmp2) / "tools"
        tdir.mkdir()
        (tdir / "check_whale_guides.py").write_text("import sys; sys.exit(3)\n", encoding="utf-8")
        fail = run([sys.executable, "-I", str(TOOL), "--root", tmp2, "--only", "check_whale_guides"])
        assert fail.returncode == 1 and "FAIL" in fail.stderr and "0/1 curated offline checks passed" in fail.stdout

    print("All run_checks tests passed.")


if __name__ == "__main__":
    main()
