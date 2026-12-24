"""Plan 16: change one rule of the published program at a time. Usage: t16.py EXPERIMENTS_FOLDER DIALOGUES_CSV"""
import sys
from collections import Counter
import numpy as np
sys.path.insert(0, sys.argv[1])
import agreement_scale as a
import joint_switch as j


def run(label, scale="published"):
    rows = a.load(sys.argv[2])
    s = j.Steps(rows)
    code = np.unique([r["kind"] for r in rows], return_inverse=True)[1]
    c = (code[s.a] != code[s.b]) * 1.
    p = s.expected(c); z = c - p; x, y = s.pairs
    if scale == "published":
        d = np.sqrt((p[x] * (1 - p[x])).mean() * (p[y] * (1 - p[y])).mean())
    else:
        d = (z[x] ** 2 + z[y] ** 2).mean() / 2
    both = c[x] * c[y] > 0
    same = (code[s.b[x]] == code[s.b[y]])[both].mean()
    print(f"{label:62s} voices {len(s.voices)} steps {len(c)} pairs {len(x)} changes {int(c.sum())} joint {both.sum()} "
          f"same kind {same:.3f} correlation {(z[x] * z[y]).mean() / d:+.6f}")
    return rows


rows = run("published program")
print("   calls of more than 10 clicks:", sum(len(r["gaps"]) > 9 for r in rows), "of", len(rows))
run("scale by the squared surprises of the paired steps", "squares")
old = a.kind
def kind(gaps, rule="plan"):
    if max(gaps) < 1.5 * min(gaps):
        return f"{len(gaps) + 1}R"
    cut = (max(gaps) * min(gaps)) ** .5
    return f"{len(gaps) + 1}" + "".join("L" if g > cut else "s" for g in gaps)
a.kind = kind
run("calls of more than 10 clicks keep their own kinds")
run("both", "squares")
