"""Added after the score (24 December 2026): the frozen count of partner_silence.py without chosen dates.

  python -I partner_silence_exposed.py clall.txt
"""
import pathlib
import sys

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import partner_silence as frozen

VARIANTS = {
    "all": (),
    "without 182, 186, 241": ("sw17_182", "sw17_186", "sw19_241"),
    "without every date with an exposed whale": ("sw05_199", "sw17_182", "sw17_186", "sw19_241", "sw19_259"),
    "without 182, 186": ("sw17_182", "sw17_186"),
}

groups = {day: frozen.cases(tags) for day, tags in frozen.read(sys.argv[1]).items()}
for name, drop in VARIANTS.items():
    use = {day: rows for day, rows in groups.items() if day not in drop}
    means = frozen.by_date(use)
    rows = [r for day in means for r in use[day]]
    ended = sum(r["y"] for r in rows)
    v = np.array(list(means.values()))
    half = t.ppf(.975, len(v) - 1) * v.std(ddof=1) / len(v) ** .5
    print(f"{name}: {ended:.0f}/{len(rows)} vs {ended - frozen.excess(rows).sum():.2f}, {len(v)} dates, "
          f"mean {v.mean():+.4f} ({v.mean() - half:+.3f} to {v.mean() + half:+.3f}), p {frozen.flip(v):.4f}")
