"""Could the twenty retired reply tests on S01 have found an effect? See reply-power-plan.md.

python3 -I experiments/reply_power.py --dialogues CSV --test rare_invites [--reproduce] [--link .3] [--shared 0|1] [--worlds 60]

Imports each test's own program for its cases, baseline, cues, shuffles and rotations. The cues stay as recorded. Replies are drawn from
the fitted baseline plus a link to the cue of chosen strength, and the corrected rule of the series is applied to each drawn data set
with its own 419 shuffles and 419 rotations. The model is refitted by a faster routine that --reproduce compares with the original.
"""
import argparse
import importlib
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
TESTS = """regular_invites fast_invites rare_invites quick_answer_quick_return speedup_invites opener_invites opening_pause_invites
floor_holding stereotyped_run interrupted_yields switch_contagion matched_repeats long_coda_long_pause rare_answers_rare count_direction
cross_transition tempo_following regularity_following ending_following change_following""".split()
TOP = 12


class Test:
    def __init__(self, name, path):
        self.m = m = importlib.import_module(name)
        recs = m.read(Path(path))
        freq = m.frequencies(recs)
        self.cs = cs = m.collect(recs, m.DEV, freq, Counter())
        self.views = {t: v for t, v in m.views_of(recs, freq, cs).items() if any(c["tag"] == t for c in cs)}
        self.y = np.array([c["y"] for c in cs], float)
        self.X = np.array([c["base"] for c in cs], float)
        self.tag = np.array([c["tag"] for c in cs])
        self.cue = m.cue_values(cs).astype(float)
        by_row = {c["row"]: c for calls in recs.values() for c in calls}
        onset = []                                   # the other role's next start: cases that share it share one reply
        for c in cs:
            me = by_row[c["row"]]
            later = [o["row"] for o in m.others_of(recs[c["rec"]], me) if o["start"] > me["end"]]
            onset.append(later[0] if later else -c["row"])
        self.cluster = np.unique(onset, return_inverse=True)[1]
        self.folds = []
        for t in self.views:
            tr, te = np.flatnonzero(self.tag != t), np.flatnonzero(self.tag == t)
            mu, sd = self.X[tr].mean(0), self.X[tr].std(0)
            sd[sd == 0] = 1
            self.folds.append((t, tr, te, np.column_stack([np.ones(len(cs)), (self.X - mu) / sd])))

    def cues(self, orders):
        """Cue values [fold, order, case]. Only rarity differs between folds."""
        out, seen = [], {}
        for v in self.views.values():
            if id(v) not in seen:
                seen[id(v)] = np.array([self.m.cue_values(v, o) for o in orders], float)
            out.append(seen[id(v)])
        return out

    def start(self, y):
        """Baseline loss and starting weights for each fold."""
        out = []
        for t, tr, te, Z in self.folds:
            if self.m.KIND == "multiclass":
                out.append((((self.classes(tr, te, y, None) - np.eye(5)[y[te].astype(int)]) ** 2).sum(1).mean(), None))
                continue
            w = self.fit(Z[tr], None, y[tr], None)[0]
            p = Z[te] @ w
            out.append((((self.squash(p) - y[te]) ** 2).mean(), w))
        return out

    def squash(self, v):
        return 1 / (1 + np.exp(-np.clip(v, -500, 500))) if self.m.KIND == "binary" else v

    def fit(self, Z, F, y, w0):
        """Ridge fit of Z plus one extra column for each row of F. Returns weights [row, column]."""
        k, b = Z.shape[1], 1 if F is None else len(F)
        q = k + (F is not None)
        pen = np.full(q, self.m.RIDGE)
        pen[0] = 0
        w = np.zeros((b, q))
        if w0 is not None:
            w[:, :k] = w0
        for _ in range(60 if self.m.KIND == "binary" else 1):
            eta = w[:, :k] @ Z.T + (0 if F is None else w[:, k:] * F)
            p = self.squash(eta)
            v = p * (1 - p) if self.m.KIND == "binary" else np.ones_like(p)
            e = y - p
            H = np.empty((b, q, q))
            i, j = np.triu_indices(k)
            ZZ = Z[:, i] * Z[:, j] if F is None or self.ZZ is None else self.ZZ
            H[:, i, j] = H[:, j, i] = v @ ZZ
            g = np.empty((b, q))
            g[:, :k] = e @ Z
            if F is not None:
                H[:, :k, k] = H[:, k, :k] = (v * F) @ Z
                H[:, k, k] = (v * F * F).sum(1)
                g[:, k] = (e * F).sum(1)
            step = np.linalg.solve(H + np.diag(pen), (g - pen * w)[..., None])[..., 0]
            w += step
            if np.abs(step).max() < 1e-4:            # the error left after such a step is near 1e-8
                break
        return w

    ZZ = None

    def classes(self, tr, te, y, f):
        """The smoothed tables of the class test."""
        b, y = self.X[:, 0].astype(int), y.astype(int)
        base = np.ones((5, 5))
        np.add.at(base, (b[tr], y[tr]), 1)
        pb = (base / base.sum(1, keepdims=True))[b[te]]
        if f is None:
            return pb
        joint = np.zeros((5, 5, 5))
        np.add.at(joint, (b[tr], f[tr], y[tr]), 1)
        j = joint[b[te], f[te]]
        return (j + 5 * pb) / (j.sum(1, keepdims=True) + 5)

    def gains(self, y, orders, begun):
        """Gain [order, fold]."""
        out = []
        for (t, tr, te, Z), F, (loss, w0) in zip(self.folds, self.cues(orders), begun):
            if self.m.KIND == "multiclass":
                truth = np.eye(5)[y[te].astype(int)]
                out.append([loss - ((self.classes(tr, te, y, f.astype(int)) - truth) ** 2).sum(1).mean() for f in F])
                continue
            mu, sd = F[:, tr].mean(1, keepdims=True), F[:, tr].std(1, keepdims=True)
            sd[sd == 0] = 1
            F = (F - mu) / sd
            Zt = Z[tr]
            i, j = np.triu_indices(Zt.shape[1])
            self.ZZ = Zt[:, i] * Zt[:, j]
            w = self.fit(Zt, F[:, tr], y[tr], w0)
            p = self.squash(w[:, :-1] @ Z[te].T + w[:, -1:] * F[:, te])
            out.append(loss - ((p - y[te]) ** 2).mean(1))
        self.ZZ = None
        return np.array(out).T

    def coefficient(self, y):
        if self.m.KIND == "multiclass":
            return 1.
        Z = np.column_stack([np.ones(len(y)), (self.X - self.X.mean(0)) / np.where(self.X.std(0) == 0, 1, self.X.std(0))])
        return float(self.fit(Z, ((self.cue - self.cue.mean()) / self.cue.std())[None], y, None)[0, -1])

    def slope(self, y, keep=None):
        """Coefficient of the cue per standard deviation over all cases, fitted to the cases in `keep`."""
        keep = np.ones(len(y), bool) if keep is None else keep
        Z = np.column_stack([np.ones(len(y)), (self.X - self.X.mean(0)) / np.where(self.X.std(0) == 0, 1, self.X.std(0))])
        z = (self.cue - self.cue.mean()) / self.cue.std()
        return float(self.fit(Z[keep], z[None, keep], y[keep], None)[0, -1])

    def link(self, y):
        """Partial correlation of cue and reply beyond the baseline. Its square is the share of squared error the cue removes."""
        X = np.column_stack([np.ones(len(y)), self.X])
        if self.m.KIND == "multiclass":              # reply of the caller's class or not, beyond the recipient's last class
            X = np.eye(5)[self.X[:, 0].astype(int)]
            X = np.column_stack([X, np.eye(5)[self.cue.astype(int)][:, 1:]])
            c = (np.eye(5)[self.cue.astype(int)] - 0)
            own = np.eye(5)[y.astype(int)]
            ref = np.array([own[self.X[:, 0] == b].mean(0) if (self.X[:, 0] == b).any() else np.zeros(5) for b in range(5)])[self.X[:, 0].astype(int)]
            cr = np.array([c[self.X[:, 0] == b].mean(0) if (self.X[:, 0] == b).any() else np.zeros(5) for b in range(5)])[self.X[:, 0].astype(int)]
            u, v = own - ref, c - cr
            return float((u * v).sum() / ((u * u).sum() * (v * v).sum()) ** .5)
        v, u = (a - X @ np.linalg.lstsq(X, a, rcond=None)[0] for a in (self.cue, y))
        return float(v @ u / (v @ v * (u @ u)) ** .5)

    def draw(self, w, shared, rng):
        """New replies for every case: baseline as fitted, cue effect w, chance shared by cases with one next start or not."""
        n = len(self.y)
        u = rng.random(self.cluster.max() + 1)[self.cluster] if shared else rng.random(n)
        z = (self.cue - self.cue.mean()) / self.cue.std()
        if self.m.KIND == "multiclass":
            b = self.X[:, 0].astype(int)
            t = np.ones((5, 5))
            np.add.at(t, (b, self.y.astype(int)), 1)
            p = t[b] * np.exp(w * (np.arange(5) == self.cue[:, None]))
            return np.minimum((u[:, None] > np.cumsum(p / p.sum(1, keepdims=True), 1)).sum(1), 4).astype(float)
        if not hasattr(self, "base"):
            Z = np.column_stack([np.ones(n), (self.X - self.X.mean(0)) / np.where(self.X.std(0) == 0, 1, self.X.std(0))])
            self.base = Z @ self.fit(Z, None, self.y, None)[0]
            self.rest = np.sort(self.y - self.base)
        if self.m.KIND == "binary":
            a, b = -30., 30.
            for _ in range(40):                      # keep the overall share of replies
                c = (a + b) / 2
                a, b = (c, b) if self.squash(self.base + w * z + c).mean() < self.y.mean() else (a, c)
            return (u < self.squash(self.base + w * z + c)).astype(float)
        return self.base + w * self.rest.std() * z + self.rest[(u * n).astype(int)]

    def strength(self, link, shared, start=9):
        """Cue effect at which the median link of drawn replies equals the wanted one, or gives the strongest link if none does."""
        if link == 0:
            return 0.
        reach = lambda w: np.median([self.link(self.draw(w, shared, np.random.default_rng([start, k]))) for k in range(21)])
        grid = np.append(np.arange(.25, 3, .25), np.arange(3, TOP + 1))      # the link can fall again when the effect is huge
        a = 0.
        for b in grid:
            if reach(b) >= link:
                break
            a = b
        else:
            return grid[int(np.argmax([reach(b) for b in grid]))]
        for _ in range(12):
            c = (a + b) / 2
            a, b = (c, b) if reach(c) < link else (a, c)
        return (a + b) / 2

    def beats(self, y, begun, gain, how, rng):
        """None of 419 random orders does as well, so that p = 1/420 = .05/21. Stops at the first."""
        for size in (19, 40, *[60] * 6):
            if (self.gains(y, [how(self.cs, rng) for _ in range(size)], begun).mean(1) >= gain).any():
                return False
        return True

    def verdict(self, y, rng):
        begun = self.start(y)
        g = self.gains(y, [np.arange(len(y))], begun)[0]
        if g.mean() <= 0 or self.coefficient(y) <= 0:
            return "FAIL", g.mean()
        if (g > 0).sum() >= 5 and self.beats(y, begun, g.mean(), self.m.shuffle, rng) and self.beats(y, begun, g.mean(), self.m.rotate, rng):
            return "SUPPORT", g.mean()
        return "INCONCLUSIVE", g.mean()


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--dialogues", required=True)
    a.add_argument("--test", choices=TESTS, required=True)
    a.add_argument("--reproduce", action="store_true")
    a.add_argument("--link", type=float, default=.3)
    a.add_argument("--effect", type=float, help="post hoc: fixed change in log odds per standard deviation of the cue instead of --link")
    a.add_argument("--shared", type=int, choices=(0, 1), default=1)
    a.add_argument("--worlds", type=int, default=60)
    a.add_argument("--gain-only", action="store_true", help="after review: count only worlds whose gain is no better than the real one, without shuffles")
    a.add_argument("--calibration", type=int, default=9, help="after review: another random start for the 21 draws that set the effect")
    a.add_argument("--slopes", action="store_true", help="after review: coefficients of the real and the drawn replies, all dates and without each date")
    a = a.parse_args()
    t = Test(a.test, a.dialogues)
    begun = t.start(t.y)
    real = t.gains(t.y, [np.arange(len(t.y))], begun)[0]
    if a.reproduce:
        fs, rng = t.m.folds(t.views), np.random.default_rng(3)
        orders = [np.arange(len(t.y))] + [t.m.shuffle(t.cs, rng) for _ in range(4)] + [t.m.rotate(t.cs, rng) for _ in range(4)]
        old = np.array([[b - x for b, x, _, _ in t.m.lodo(fs, o).values()] for o in orders])
        print(f"{a.test}: {t.m.KIND}, {len(t.y)} cases, {t.cluster.max() + 1} next starts, gain {real.mean():+.5f}, {(real > 0).sum()}/{len(real)} dates, "
              f"link {t.link(t.y):+.3f}, largest difference from the original program {np.abs(t.gains(t.y, orders, begun) - old).max():.1e}")
        return
    w = t.strength(a.link, a.shared, a.calibration) if a.effect is None else a.effect
    name = f"{a.test}: {f'link {a.link}' if a.effect is None else 'fixed effect'}, next start {'shared' if a.shared else 'ignored'}"
    if a.slopes:
        sets = {"all": np.ones(len(t.y), bool)} | {d: t.tag != d for d in t.views}
        worlds = [t.draw(w, a.shared, np.random.default_rng([k, int(100 * a.link), a.shared])) for k in range(a.worlds)]
        for d, keep in sets.items():
            r = t.slope(t.y, keep)
            s = np.array([t.slope(y, keep) for y in worlds])
            print(f"{name}: {'all dates' if d == 'all' else 'without ' + t.m.DEV[d]}, {keep.sum()} cases, real {r:+.3f} (odds x{np.exp(r):.2f}), "
                  f"drawn median {np.median(s):+.3f}, lowest {s.min():+.3f}, no higher than the real one {(s <= r).sum()} of {a.worlds}", flush=True)
        return
    out, low, links, sixty, lost = Counter(), 0, [], 0, []
    for k in range(a.worlds):
        rng = np.random.default_rng([k, int(100 * a.link), a.shared])
        y = t.draw(w, a.shared, rng)
        if a.gain_only:
            try:
                low += t.gains(y, [np.arange(len(y))], t.start(y))[0].mean() <= real.mean()
            except np.linalg.LinAlgError:            # the logistic fit of this world has no solution in 60 steps
                lost.append(k)
            sixty = low if k == 59 else sixty
            continue
        v, g = t.verdict(y, rng)
        out[v] += 1
        low += g <= real.mean()
        links.append(t.link(y))
    if a.gain_only:
        print(f"{name}: effect {w:.2f}, gain no better than the real one {low} of {a.worlds}, {sixty} of the first 60" + (f", not fitted {len(lost)}: {lost}" if lost else ""), flush=True)
        return
    print(f"{name}: effect {w:.2f}, link reached {np.median(links):+.3f}, SUPPORT {out['SUPPORT']}, INCONCLUSIVE {out['INCONCLUSIVE']}, "
          f"FAIL {out['FAIL']} of {a.worlds}, gain no better than the real one {low}", flush=True)


if __name__ == "__main__":
    main()
