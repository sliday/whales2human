"""Development day of the grouping plan: AEON, Northeast Channel, 14 July 2023. Reads slow-groups-aeon.csv (click times of
22 voices, 17 files of 533 s; bearings are relative to the recorder). The day chose the rule, so these numbers test nothing."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
import slow_groups as G

V = defaultdict(list)
for r in csv.DictReader(open(Path(__file__).with_name("slow-groups-aeon.csv"))): V[r["file"], int(r["bearing"])].append(float(r["second"]))
rng = np.random.default_rng(20261222); gaps = np.concatenate([np.diff(t) / G.beat(np.array(t)) for t in V.values()])
print("gaps in beats:", " ".join(f"{a:.2f}:{n}" for n, a in zip(*np.histogram(gaps, np.arange(.8, 2.21, .05)))))
for (f, b), t in V.items():
    g = G.groups(np.array(t), G.beat(np.array(t)), 533.); e = G.encounter([G.voice(t, 533.)], rng)
    print(f, f"{b:4d}", f"beat {G.beat(np.array(t)):.2f}", "D  none" if e is None else f"D {e[0]:+5.1f}", g)
for name, sure in (("main", False), ("sure", True), ("sure, one usual deviation per voice (before 24 December 2026)", "voice"), ("sure, one pace per file (before 23 December 2026)", "file")):
    r = G.test([[G.voice(t, 533., sure=sure) for t in V.values()]]); print(f"as scored by the plan, {name}: D {r['mean']:+.2f} (p {r['p']:.4f})")
for cut in (1.1, 1.15, 1.2, 1.25, 1.3, 1.5):
    for sure in (False, True):
        R = [r for t in V.values() if (r := G.voice(t, 533., cut, sure))]; n = Counter(x for r in R for g in r for x in g)
        a, b = (G.encounter(R, rng, score=s) for s in (G.same, G.threes)); p = lambda e: (1 + (e[1] >= e[0]).sum()) / (G.DRAWS + 1)
        print(f"break over {cut} beats, {'sure' if sure else 'all '}: D {a[0]:+.1f} (p {p(a):.4f}), threes {n[3]} of {sum(n.values())}, D {b[0]:+.1f} (p {p(b):.4f})")
