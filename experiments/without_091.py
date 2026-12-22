"""The T-429 movement tests again without 1 April 2015. Its coda clock was in doubt and has since been cleared.

python3 experiments/without_091.py "$D", same inputs as heard_call.py and stillness.py.
"""
import sys
from pathlib import Path

import numpy as np

import heard_call
import stillness

root, DATE = Path(sys.argv[1]), "15_091"
sets = [s for s in heard_call.select(heard_call.load(root))[0] if s["date"] != DATE]
dates = np.array([s["date"] for s in sets])
for name, c in (("After the call", heard_call.C), ("Before the call", heard_call.C - 10 * heard_call.EARLIER)):
    u, _ = heard_call.report(name, sets, c)
    print(f"  whole dates p={heard_call.whole(u, dates):.4f}")
tags, spent, _ = stillness.read(root)
group, done = stillness.linked(tags), stillness.times(tags, spent)
for name in ("fresh", "voice", "rest"):
    sets, _ = stillness.select(tags, spent, name, done=done if name == "rest" else None)
    kept = [s for s in sets if s["date"] != DATE]
    print(f"{name}: {len(kept)} of {len(sets)} calls")
    stillness.score(kept, group)
