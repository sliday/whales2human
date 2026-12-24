"""After the score: Dominica 2018 without worksheets that show the same calls from the other tag (sw140b 19, 21, 26). Usage: may.py S782M_codas.csv S02_pacific.csv S04_DIR"""
import importlib.util
import pathlib
import re

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
old = s.glob.glob
s.glob.glob = lambda p: [f for f in old(p) if not re.search(r"sw140b_Coda_(19|21|26)\.", f)]
U = s.units("Dominica 2018")
for word, k in (("first call", 1), ("first two calls", 2), ("first three calls", 3)):
    m, _, p, _, _, up, n = s.score(U, k, n=5000)
    print(f"{len(U)} worksheets, {word}: {m:+.2f} clicks against the others, one-sided p {p:.4f}; by date " + ", ".join(f"{t} {s.score([(a, v) for a, v in U if a == t], k, n=5000)[0]:+.2f} ({sum(a == t for a, _ in U)})" for t in sorted({a for a, _ in U})))
