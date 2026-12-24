"""Do two voices change the kind of coda at the same time? Plan: experiments/joint-switch-plan.md

python3 -I experiments/joint_switch.py --dialogues CSV [--count | --simulate N]
"""
import argparse
import os
import sys
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agreement_scale import load, plant  # noqa: E402

MIN_CALLS, MIN_PAIRS = 4, 20


class Steps:
    """A step runs from one call of a voice to its next. Two steps of two voices are paired if they
    share more than half of the shorter one."""

    def __init__(self, rows):
        voice = defaultdict(list)
        for i, r in enumerate(rows):
            voice[r["rec"], r["who"]].append(i)
        self.voices = [sorted(v, key=lambda i: rows[i]["t"]) for v in voice.values() if len(v) >= MIN_CALLS]
        rec = [rows[v[0]]["rec"] for v in self.voices]
        self.turn = [k for k in range(len(rec)) if k and rec[k] in rec[:k]]        # every voice but the first of an episode
        self.start, a, b, gap, first, date = [], [], [], [], [], []
        for v in self.voices:
            self.start.append(len(a))
            t = [rows[i]["t"] for i in v]
            a += v[:-1]
            b += v[1:]
            gap += list(np.diff(t))
            first += [j < 3 for j in range(len(v) - 1)]
            date += [rows[v[0]]["date"]] * (len(v) - 1)
        self.a, self.b, self.gap = np.array(a), np.array(b), np.array(gap)
        self.t0 = np.array([rows[i]["t"] for i in a])
        self.t1 = np.array([rows[i]["t"] for i in b])
        pairs = []
        for x in range(len(rec)):
            for y in range(x + 1, len(rec)):
                if rec[x] == rec[y]:
                    i = np.arange(self.start[x], self.start[x] + len(self.voices[x]) - 1)
                    j = np.arange(self.start[y], self.start[y] + len(self.voices[y]) - 1)
                    both = np.minimum(self.t1[i][:, None], self.t1[j]) - np.maximum(self.t0[i][:, None], self.t0[j])
                    p, q = np.nonzero(both > .5 * np.minimum(self.gap[i][:, None], self.gap[j]))
                    pairs += list(zip(i[p], j[q]))
        self.pairs = np.array(pairs).T
        self.date = np.array(date)[self.pairs[0]]
        n = Counter(self.date)
        self.dates = sorted(d for d in n if n[d] >= MIN_PAIRS)
        self.n = {d: n[d] for d in self.dates}
        self.owner = np.repeat(np.arange(len(rec)), [len(v) - 1 for v in self.voices])
        self.X = np.column_stack([np.ones(len(gap)), np.log(self.gap), first])

    def expected(self, change):
        """Chance of a change from the length of the step, the first three steps and the voice's own rate."""
        rate = np.bincount(self.owner, change) + .5
        rate /= np.bincount(self.owner) + 1
        X = np.column_stack([self.X, np.log(rate / (1 - rate))[self.owner]])
        w = np.zeros(X.shape[1])
        for _ in range(12):
            p = 1 / (1 + np.exp(-X @ w))
            w += np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + 1e-3 * np.eye(len(w)), X.T @ (change - p) - 1e-3 * w)
        return 1 / (1 + np.exp(-X @ w))

    def score(self, code, each=False):
        """Correlation of unexpected changes in paired steps, first over all pairs, then by date, and how often two voices that
        both change arrive at the same kind."""
        c = (code[self.a] != code[self.b]) * 1.
        p = self.expected(c)
        z = c - p
        i, j = self.pairs
        both = (c[i] * c[j]) > 0
        same = code[self.b[i]] == code[self.b[j]]
        z = z[i] * z[j] / np.sqrt((p[i] * (1 - p[i])).mean() * (p[j] * (1 - p[j])).mean())
        if each:
            return z
        r = np.array([z.mean()] + [z[self.date == d].mean() for d in self.dates])
        return r, (same & both).sum() / max(both.sum(), 1), c[j][c[i] > 0].mean() - c[j][c[i] == 0].mean(), int(both.sum())

    def rotated(self, code, rng):
        """The other voices keep their times and the order of their kinds, started elsewhere."""
        out = code.copy()
        for k in self.turn:
            v = self.voices[k]
            out[v] = np.roll(code[v], rng.integers(1, len(v)))
        return out

    def test(self, kinds, runs, rng):
        code = np.unique(kinds, return_inverse=True)[1]
        real = self.score(code)
        null = [self.score(self.rotated(code, rng)) for _ in range(runs)]
        m = np.array([(x[0][0], x[1], x[2]) for x in null])
        x = np.array([real[0][0], real[1], real[2]])
        return real, m, (1 + (m >= x - 1e-12).sum(0)) / (runs + 1)


WORLDS = {"voices apart": {}, "mix of the episode": dict(day=.3, episode=.6),
          "mix changes for all every 60 s": dict(day=.3, episode=.8, mood=60), "mix changes for all every 20 s": dict(day=.3, episode=.8, mood=20),
          "5% copy": dict(pull=.05), "10% copy": dict(pull=.1), "20% copy": dict(pull=.2),
          "10% of changes shared": .1, "20% of changes shared": .2, "40% of changes shared": .4, "60% of changes shared": .6}


def together(rows, rng, share):
    """Each voice changes on its own. In a share of its changes every other voice of the episode
    also changes at its next call, each to a kind of its own choice."""
    names, n = zip(*Counter(r["kind"] for r in rows).items())
    n = np.array(n) / sum(n)
    cum = np.cumsum(n)
    last, due, out = {}, set(), [None] * len(rows)
    who = defaultdict(set)
    for r in rows:
        who[r["rec"]].add(r["who"])
    for i in sorted(range(len(rows)), key=lambda i: (rows[i]["rec"], rows[i]["t"])):
        v = rows[i]["rec"], rows[i]["who"]
        k = last.get(v)
        called = v in due
        if k is None or called or rng.random() < .3:
            new = k
            while new == k:
                new = names[min(np.searchsorted(cum, rng.random()), len(names) - 1)]
            if k is not None and not called and rng.random() < share:
                due |= {(v[0], w) for w in who[v[0]] if w != v[1]}
            k = new
        due.discard(v)
        out[i] = last[v] = k
    return out


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--dialogues", required=True)
    a.add_argument("--count", action="store_true")
    a.add_argument("--simulate", type=int, default=0)
    a.add_argument("--world", help="simulate only worlds whose name contains this")
    a.add_argument("--kinds", choices=("plan", "count", "fine"), default="plan")
    a.add_argument("--dates", action="store_true", help="post hoc: the seven other dates with 20 pairs or more, and the five with fewer")
    a.add_argument("--two-voices", action="store_true", help="post hoc: only episodes with exactly two voices, each with 4 calls or more")
    a = a.parse_args()
    rows = load(a.dialogues, a.kinds)
    if a.dates:
        many = set(Steps(rows).dates) - {"sw061"}
        for name, keep in (("dates with 20 pairs or more", lambda d: d in many), ("dates with fewer", lambda d: d not in many and d != "sw061")):
            s = Steps(rows)                            # the model is fitted to all dates, as in the planned test
            on = np.array([keep(d) for d in s.date])
            z = s.score(np.unique([r["kind"] for r in rows], return_inverse=True)[1], True)
            print(f"{name}: {', '.join(sorted(set(s.date[on])))}: {on.sum()} pairs, correlation {z[on].mean():+.3f}")
        return
    if a.two_voices:
        who = defaultdict(Counter)
        for r in rows:
            who[r["rec"]][r["who"]] += 1
        rows = [r for r in rows if len(who[r["rec"]]) == 2 and min(who[r["rec"]].values()) >= MIN_CALLS]
        many = set(Steps(load(a.dialogues, a.kinds)).dates) - {"sw061"}
        for name, part in (("seven dates with 20 pairs or more", [r for r in rows if r["date"] in many]), ("twelve other dates", [r for r in rows if r["date"] != "sw061"]), ("2 March 2015", [r for r in rows if r["date"] == "sw061"]), ("all dates", rows)):
            s = Steps(part)
            real, m, p = s.test([r["kind"] for r in part], 2000, np.random.default_rng(1))
            print(f"{name}: {len({r['rec'] for r in part})} episodes, {s.pairs.shape[1]} pairs, correlation {real[0][0]:+.3f}, rotated {m[:, 0].mean():+.3f}, p {p[0]:.4f}")
        return
    s = Steps(rows)
    print(f"{len(s.a)} steps of {len(s.voices)} voices, {s.pairs.shape[1]} pairs of steps, by date { {str(d): n for d, n in s.n.items()} }")
    if a.count:
        return
    if a.simulate:
        for name, par in WORLDS.items():
            if a.world and a.world not in name:
                continue
            res = []
            for k in range(a.simulate):
                rng = np.random.default_rng(k)
                kinds = together(rows, rng, par) if isinstance(par, float) else plant(rows, rng, own=.7, **par)
                real, m, p = s.test(kinds, 100, rng)
                res.append((real[0][0], p[0] < .05, p[1] < .05))
            res = np.array(res)
            print(f"{name:32s} correlation {np.median(res[:, 0]):+.3f}, joint change found {int(res[:, 1].sum())}, same goal found {int(res[:, 2].sum())} of {a.simulate}", flush=True)
        return
    real, m, p = s.test([r["kind"] for r in rows], 2000, np.random.default_rng(1))
    r = real[0][1:]
    b = np.random.default_rng(2).choice(r, (4000, len(r))).mean(1)
    print(f"joint change: correlation {real[0][0]:+.3f}; dates equal {r.mean():+.3f} [{np.quantile(b, .025):+.3f}, {np.quantile(b, .975):+.3f}], {(r > 0).sum()}/{len(r)} dates, pooled after rotation {m[:, 0].mean():+.3f}, p {p[0]:.4f}")
    print(f"the other voice changes {100 * real[2]:+.1f} points more often when one does, rotated {100 * m[:, 2].mean():+.1f}, p {p[2]:.4f}")
    print(f"same kind after a joint change: {real[1]:.3f} of {real[3]}, rotated {m[:, 1].mean():.3f}, p {p[1]:.4f}")
    print("  " + ", ".join(f"{d} {x:+.2f}" for d, x in zip(s.dates, r)))


if __name__ == "__main__":
    main()
