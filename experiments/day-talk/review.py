"""Checks asked for in the review of #1655, after the score. review.py CODAS.csv STATES.csv"""
import numpy as np

import day_talk as m

F, n = m.forms()
S = m.states()[0]
days = [d for b in m.BLOCKS for d in b]
used = {}
for r in m.table(1):
    used.setdefault(r["date"][4:], []).append(r["autovbycoda"] in ("a", "i"))
known = {d: sum(v) for d, v in used.items()}
print(f"codas with a vowel a or i: {sum(known.values())} of {sum(n.values())}, on the {len(days)} scored days "
      f"{sum(known[d] for d in days)} of {sum(n[d] for d in days)}, {min(known[d] for d in days)} to {max(known[d] for d in days)} a day")
print("   " + " ".join(f"{d}:{known[d]}/{n[d]}" for d in days))
rng = np.random.default_rng(5)


def show(name, X, y, b, k=slice(None)):
    r, p, each = m.test(X[:, k], y, b, rng)
    print(f"   {name:50s} {len(y)} days in {len(set(b))} blocks, r " + " ".join(f"{v:+.2f}" for v in r)
          + f", p {p:.3f}, alone " + " ".join(f"{v:.3f}" for v in each))


print("the days of the forecast, day > next day")
for b in m.BLOCKS:
    pairs = [f"{d}>{m.nextday(d)}" for d in b if m.nextday(d) in S and (m.nextday(d) in b or m.nextday(d) == "0218")]
    print("   " + " ".join(pairs) + (" alone in its block, drops out" if len(pairs) == 1 else ""))
print("next day, beyond the day itself")
show("as planned", *m.rows(F, S, 1))
G = {d: v for d, v in F.items() if d != "0217"}
show("without 17 > 18 February", *m.rows(G, S, 1))
print("without the vowel")
show("same day", *m.rows(F, S, 0), slice(0, 2))
show("next day", *m.rows(F, S, 1), slice(0, 2))
print("days with at least 10 codas of a known vowel")
G = {d: v for d, v in F.items() if known[d] >= 10}
show("same day", *m.rows(G, S, 0))
show("next day", *m.rows(G, S, 1))
