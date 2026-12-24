"""Chosen AFTER the score. Was the size of 4 or more adults really too rare to test?
Made-up whales tuned to the pooled counts of 4 or more (213 steps, 63 days, 102 stretches), and to those of
the wrong trial that led to the choice of 3.   python3 -I power4.py PHOTOS.xlsx"""
import importlib.util
import os
import random
import sys

spec = importlib.util.spec_from_file_location("afternoon", os.path.join(os.path.dirname(os.path.abspath(__file__)), "afternoon.py"))
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
days = A.load(sys.argv[1])
rng = random.Random(4)
for label, args in (("trial before the plan", dict(base=-5.3, spread=1.7, bout=4.0)),
                    ("tuned to 4 or more adults", dict(base=-5.35, spread=1.75, bout=2.1))):
    for slope, name in ((0, "no clock"), (A.PUBLISHED, "2.9 times")):
        yes = on = whole = pieces = 0
        for _ in range(300):
            cells = A.invent(rng, days, slope=slope, **args)
            yes += A.verdict(A.fit(cells, A.MAIN)) == "CLOCK"
            on += sum(c["y"] for c in cells)
            whole += len({c["day"] for c in cells if c["y"]})
            pieces += sum(c["y"] and not (i and cells[i - 1]["y"] and cells[i - 1]["run"] == c["run"]) for i, c in enumerate(cells))
        print("%-28s %-10s CLOCK %5.1f%%   steps %.0f, days %.0f, stretches %.0f" % (
            label, name, yes / 3, on / 300, whole / 300, pieces / 300), flush=True)
