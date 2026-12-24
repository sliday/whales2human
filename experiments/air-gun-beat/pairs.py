"""How many pairs of pauses stand behind the pause score, and how much of them comes from one day? python3 pairs.py, under a minute.

Asked for by @lwroo in review (#2184): one pair of pauses must not decide. Decides nothing. A day counts as the day of the shots and,
for whales laid under other shots, also as the day of the whale. Then the score once more without the day that holds most pairs.
"""

import collections

import numpy as np

import air_gun_beat as a
import replay

heard = [(r, s) for r in replay.heard(replay.HERE) if (s := a.react(r["tc"], r["shots"], r["period"]))]
day = [r["station"] + r["day"] for r, _ in heard]
rng = np.random.default_rng(a.SEED)
own, same = a.others(heard, day, rng)
top = a.more(heard, day, a.REACTIONS[2], rng)
fake = replay.deaf(replay.HERE)
groups = {
    "heard": [(s, (d,)) for (_, s), d in zip(heard, day)],
    "others": same,
    "planted on top": top,
    "deaf": [(c[0], d) for d, c in fake],
    "planted in deaf": [(c[2], d) for d, c in fake],
}
weigh = lambda items: [(s[1], s[2], d) for s, d in items if s]
for name, items in groups.items():
    items = weigh(items)
    total, count = sum(w for _, w, _ in items), sum(w > 0 for _, w, _ in items)
    line = f"{name}: {total} pairs in {count} of {len(items)} scores"
    for k, what in enumerate(("shots", "whale")[: len(items[0][2])]):
        by = collections.Counter()
        for _, w, d in items:
            by[d[k]] += w
        most, share = max(by.items(), key=lambda x: x[1])
        line += f"; days of the {what} {sum(v > 0 for v in by.values())}, the largest ({most}) holds {100 * share / total:.1f}%"
    print(line)
by = collections.Counter()
for (_, s), d in zip(heard, day):
    by[d] += s[2]
for most, _ in by.most_common(3):
    left = {k: [x for x in weigh(v) if most not in x[2]] for k, v in groups.items()}
    print(f"without {most}, the pause score")
    for what, parts in (
        ("heard over deaf", ((1, "heard"), (-1, "deaf"))),
        ("heard over others", ((1, "heard"), (-1, "others"))),
        ("what the planted reaction adds, over heard over deaf", ((1, "planted on top"), (-2, "heard"), (1, "deaf"))),
        ("planted in deaf over heard", ((1, "planted in deaf"), (-1, "heard"))),
    ):
        value, error = a.contrast(*((f, left[g]) for f, g in parts))
        print(f"  {what}: {value:+.4f} ± {error:.4f}, {value / error:+.2f} errors")
