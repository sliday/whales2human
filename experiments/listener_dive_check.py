"""Independent check for the T01 deeper endpoint (listener_dive.py).

Reuses the published F05 processing (listener.py) for eligibility, but independently
recomputes the deeper-endpoint outcome and the max-depth diagnostic with separate
logic (does not import listener_dive.py). Asserts the F05 guard, the zero-outcome
count and the depth diagnostic. Requires the external S06 sensor files.

Usage (NumPy + SciPy):
    python3 -I experiments/listener_dive_check.py "$D"
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import listener

SECOND = listener.SECOND


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    args = ap.parse_args()
    src = listener.dialogues(args.root)
    events = []
    for g in listener.VIEWS:
        events.extend(listener.select(args.root, g[0], src[g[0]], False, False, False))
    fails = []

    def check(label, got, want):
        ok = got == want if isinstance(want, int) else abs(got - want) < 0.05
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}: got {got}, want {want}")
        if not ok:
            fails.append(label)

    check("F05 windows", len(events), 37)
    check("F05 deeper>=3m/20s", sum(e.delta >= 3 for e in events), 2)

    cache = {}
    outcomes = 0
    covered = 0
    diag = {60: [], 120: [], 300: []}
    for e in events:
        if e.tag not in cache:
            cache[e.tag] = listener.sensors(args.root, e.tag)
        day, depth, pitch = cache[e.tag]
        b = e.fifth // (SECOND // 10)
        # independent deeper-endpoint: cross >=30 within 600, sustain 600 after
        if b + 1200 < len(depth) and np.isfinite(depth[b:b + 1201]).all():
            covered += 1
            seg = depth[b:b + 1201]
            idx = np.where(seg[:601] >= 30)[0]
            if idx.size:
                c = idx[0]
                if c + 600 < len(seg) and bool((seg[c:c + 601] >= 30).all()):
                    outcomes += 1
        for sec in (60, 120, 300):
            n = sec * 10
            if b + n < len(depth) and np.isfinite(depth[b:b + n + 1]).all():
                diag[sec].append(depth[b:b + n + 1].max())

    print("Deeper endpoint:")
    check("covered windows", covered, 37)
    check("dive outcomes", outcomes, 0)
    print("Depth diagnostic:")
    check("60s reach>=30m", sum(v >= 30 for v in diag[60]), 0)
    check("60s max depth", max(diag[60]), 27.2)
    check("120s reach>=30m", sum(v >= 30 for v in diag[120]), 3)
    check("300s reach>=30m", sum(v >= 30 for v in diag[300]), 4)
    check("300s reach>=100m", sum(v >= 100 for v in diag[300]), 4)

    if fails:
        print(f"\nFAIL: {len(fails)} checks disagreed: {fails}")
        raise SystemExit(1)
    print("\nOK: independent recount agrees on every decisive count.")


if __name__ == "__main__":
    main()
