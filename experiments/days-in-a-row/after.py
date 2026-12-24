#!/usr/bin/env python3
"""Chosen after the score. How much of the spread can days of one run share before a likeness as low as the one seen gets rare? Needs numpy.
Run: python3 -I after.py"""
import importlib.util, math, pathlib
import numpy as np
spec = importlib.util.spec_from_file_location("runs", pathlib.Path(__file__).with_name("runs.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
print("Worlds of 20,000 with a likeness as low as the one seen or lower, %, by the part s that days of one run share")
print(" " * 34 + "seen  " + "".join(f"{s:7.1f}" for s in np.arange(0, 1.01, .1)))
for name, (_, days) in R.findings().items():
    if name.startswith("DAYS"):
        N, run, rng = R.Neighbours(list(days)), R.stays(list(days)), np.random.default_rng(2718)
        got, out = N.value(R.influence(days)[None])[0], []
        for s in np.arange(0, 1.01, .1):
            m = math.sqrt(s) * rng.normal(size=(20_000, run.max() + 1))[:, run] + math.sqrt(max(0, 1 - s)) * rng.normal(size=(20_000, len(run)))
            out.append(100 * (N.value(m) <= got).mean())
        print(f"  {name:32s}{got:+.3f}" + "".join(f"{x:7.1f}" for x in out))
