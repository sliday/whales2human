"""T-1546 against strangers, made after the score of strangers.py. python replay_1546.py S06

For every real pair two tags of different dates take its place. The second record is laid so that one dive of each whale begins in the same
second at some moment of the first three hours, the best start a common rhythm could have. Then joint departures from hour 3 on are counted."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "after-tagging"))
import after_tagging as t  # noqa: E402


def main():
    go = {k: t.leave(k, *v) for k, v in t.load(sys.argv[1]).items()}
    own = {k: v - t.ADD[k] for k, v in go.items()}                     # seconds since each tag's own start
    pairs = [(x, y) for x, y in t.PAIRS if len(go[x]) and len(go[y])]
    real = [t.joint(go, 3, 99, None, w) for w in (10, 60, 120)]
    cases = sum(((go[x] - max(t.ADD[x], t.ADD[y])) / 3600 >= 3).sum() for x, y in pairs)
    rng, out = np.random.default_rng(1), []
    names = [k for k in own if len(own[k]) >= 4]
    for aligned in (True, False):
        out = []
        while len(out) < 4000:
            hit, n = np.zeros(3), 0
            while n < cases:                                           # as many late departures as in the real pairs
                a, b = rng.choice(names, 2, replace=False)
                if a[:8] == b[:8]:
                    continue
                u, v = own[a], own[b]
                if aligned:
                    e, f = u[u < 10800], v[v < 10800]
                    if not len(e) or not len(f):
                        continue
                    v = v + rng.choice(e) - rng.choice(f)
                else:
                    v = v + rng.uniform(-3900, 3900)
                late = u[(u >= 10800) & (u <= v[-1])][:cases - n]
                if len(late):
                    d = abs(late[:, None] - v).min(1)
                    hit += [(d <= w).sum() for w in (10, 60, 120)]
                    n += len(late)
            out.append(hit)
        out = np.array(out)
        print("one dive of each begun together in the first 3 hours" if aligned else "records laid at random")
        for w, r, o in zip((10, 60, 120), real, out.T):
            print(f"  within {w:3d} s: companions {r} of {cases}, strangers {o.mean():.2f} (95% to {np.percentile(o, 95):.0f}), as many in {(1 + (o >= r).sum()) / 4001:.4f}")


if __name__ == "__main__":
    main()
