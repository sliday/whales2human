"""After review: without the tags that are missing from the list of tags used, other silences, how far the gap can be trusted. Usage: named.py clall.txt ListOfTagsUsed.txt"""
import importlib.util
import pathlib
import re
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
src = pathlib.Path(__file__).with_name("score.py").read_text()
for quiet in (120, 300, 600):
    g = {"__name__": "score", "sys": sys}
    exec(compile(src.replace("g > 300", f"g > {quiet}"), "score.py", "exec"), g)
    d = g["table"]()
    for word, k in (("all tags", d), ("named tags", d[d.place != "not named"].reset_index(drop=True)), ("tags not in the list", d[d.place == "not named"].reset_index(drop=True))):
        b, lo, hi = s.ci(k, s.inside(k, k.gap), s.inside(k, k.time))
        print(f"a hunt ends after {quiet} s of silence, {word}: {len(k)} hunts, {k.tag.nunique()} tags, slope {b:+.2f} (95% {lo:+.2f} to {hi:+.2f})", flush=True)
