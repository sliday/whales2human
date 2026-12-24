"""If every tag's clock were off by up to one or two minutes. Chosen after the score. python3 -I after_clocks.py"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import up_together as u  # noqa: E402

d, lo, hi = u.load(u.MARCH)
rng = np.random.default_rng(9)
for off in (1, 2):
    p, n = [], []
    for _ in range(60):
        w = {k: v + rng.uniform(-off, off) for k, v in d.items()}
        r = u.joint(w, lo, hi)[1]
        n.append(r)
        p.append(u.tail(r, np.array([u.joint(u.deal(w, rng), lo, hi)[1] for _ in range(300)])))
    print(f"clocks off by up to {off} min: {np.median(n):.0f} cases begun apart ({min(n)} to {max(n)}), p at most .025 in {np.mean(np.array(p) <= .025):.0%} and at most .05 in {np.mean(np.array(p) <= .05):.0%} of 60 draws")
