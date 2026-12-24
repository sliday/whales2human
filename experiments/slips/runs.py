"""After review: how many different short calls stand behind the broken pairs? Usage: runs.py S19A.csv"""
import importlib.util
import pathlib
import sys

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
data, side = s.calls(sys.argv[1]), {}
for (day, w), v in data.items():
    alike = lambda c: sum(len(c) == len(g) and s.far(c, g) < s.LIMIT for _, g, _ in v)
    for i, ((t, a, _), (u, b, _)) in enumerate(zip(v, v[1:])):
        if 0 < u - t - sum(a) < s.WAIT and len(a) != len(b):
            short, full, at = (a, b, i) if len(a) < len(b) else (b, a, i + 1)
            if s.relation(short, full) == "front" and alike(full) >= 2 * alike(short):
                side.setdefault((day, w, at), set()).add("before" if at == i else "after")
print(f"broken pairs {sum(map(len, side.values()))}, different short calls {len(side)}: between two full calls {sum(len(x) == 2 for x in side.values())}, only before one {sum(x == {'before'} for x in side.values())}, only after one {sum(x == {'after'} for x in side.values())}")
