"""Which of the dives cut in T-428 turns its verdict? Written after the review of #2417 by @siriusfreak. one_dive.py DATA

Uses the functions of experiments/dive_depth_check.py and the moments of floating.py."""
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1])]
import dive_depth_check as d
import floating
from scipy.io import loadmat

root, pin = Path(sys.argv[1]), d.pins()
rows, dates = d.read(root, pin)
flag = d.dups(rows, dates)
cases, _ = d.cohort(root, pin, rows, dates, flag)
key = lambda c: (c["tag"], c["k"])


def verdict(use):
    """the plan's rule: supported if G1 to G4 pass, refuted if G1 fails and the residual or the coefficient points the other way"""
    use = [dict(c) for c in use]
    res, co, a, b = d.loo(use, d.DEV)
    cue = [c for c in res if c["n_other"] > 0]
    r, up = np.mean([c["y"] - c["pb"] for c in cue]), sum(w > 0 for _, w in co)
    n = {}
    for c in cue:
        n[c["date"]] = n.get(c["date"], 0) + 1
    top = sorted(n, key=lambda x: (-n[x], x))[0]
    _, _, a3, b3 = d.loo([dict(c) for c in use if c["date"] != top], [x for x in d.DEV if x != top])
    won = sum(np.mean([(c["y"] - c["pb"]) ** 2 - (c["y"] - c["pf"]) ** 2 for c in res if c["date"] == x]) > 0 for x in n)
    ok = [a > b, r > 0 and up >= 5, a3 > b3, won >= len(n) / 2]
    word = "supported" if all(ok) else "refuted" if a <= b and (r <= 0 or up < len(co) / 2) else "inconclusive"
    return f"{len(use)} dives, gain {a - b:+.1f}, coefficient above zero in {up} of {len(co)}, residual {r:+.1f}, G3 {a3 - b3:+.0f}, G4 {won}/{len(n)}: {word}", word


whole = [c for c in cases if not c["blocked"] and c["date"] in d.DEV]
gone = []
for c in whole:
    tag = next((x for x in floating.OFF if x.endswith(c["tag"])), None)
    if not tag:
        continue
    m = loadmat(root / f"S06/{tag}prh10.mat", variable_names=["p", "fs"])
    p, fs, off = np.ravel(m["p"]).astype(float), float(np.ravel(m["fs"])[0]), floating.OFF[tag]
    s, i, e = d.descents(p)[c["k"]]
    if e / fs > off:
        gone.append(c)
        deep = i + int(np.argmax(p[i:e + 1]))
        print(f"{tag} dive {c['k']}: starts {i / fs:.0f} s, tag off {off} s at {p[int(off * fs)]:.0f} m, greatest depth {c['y']:.0f} m {off - deep / fs:+.0f} s before that, previous dive {c['prev_max']:.0f} m, codas heard {c['n_other']}")
left = [c for c in whole if key(c) not in {key(g) for g in gone}]
print("as published        ", verdict(whole)[0])
print("cut                 ", verdict(left)[0])
for g in gone:
    print(f"only {g['tag']} taken out ", verdict([c for c in whole if key(c) != key(g)])[0])
for g in gone:
    print(f"cut, but {g['tag']} kept  ", verdict(left + [g])[0])
MORE = {"sw14_114a": 27988, "sw15_078c": 36143, "sw15_090a": 36851, "sw15_100a": 20510, "sw16_103a": 22118, "sw16_115a": 16776,
        "sw16_115b": 2908, "sw16_133b": 16260, "sw16_134a": 13194}   # nine more off times, T-1632 by way of #1953 at 9d685c7a4


def cut(path, *a, variable_names=None, **k):
    m, tag = loadmat(path, variable_names=["p", "fs"]), Path(path).name[:9]
    if tag in OFF:
        m["p"] = m["p"][:int(OFF[tag] * float(np.ravel(m["fs"])[0]))]
    return m


for name, OFF in (("16 records cut", floating.OFF), ("25 records cut", {**floating.OFF, **MORE})):
    d.loadmat = cut
    now = [c for c in d.cohort(root, pin, rows, dates, flag)[0] if not c["blocked"]]
    print(name + "     ", verdict([c for c in now if c["date"] in d.DEV])[0], "| dives on the later dates", sum(c["date"] not in d.DEV for c in now))
rng, quiet = np.random.default_rng(1), [c for c in whole if not c["n_other"]]
n = {}
for _ in range(1000):
    out = {key(quiet[j]) for j in rng.choice(len(quiet), len(gone), replace=False)}
    k = verdict([c for c in whole if key(c) not in out])[1], any(key(g) in out for g in gone if g["tag"] == "061b")
    n[k] = n.get(k, 0) + 1
print(f"{len(gone)} random dives without a coda taken out, 1,000 times (verdict, whether the dive of 061b is among them):", dict(sorted(n.items())))
