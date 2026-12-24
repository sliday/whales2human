"""Directional reanalysis of the T-1533 Map Task positive control."""
import argparse
import collections
import hashlib
import os
import re
import sys
import tempfile
import zipfile
from contextlib import contextmanager

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import content_data as cd
import content_test as ct

EXPECTED = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
SHAPE = [[22,16,2,18,7,6,14,13,13,7,3,30,14,30,30,30,30,30,30,30,4],
         [24,22,17], [5,5,3,1,3,1,18,24,30,4,8,5,6,13,12,2,8],
         [20,3,7,9,5,2,3,13,1,6,6], [6,1,3,2,8,8,13], [8,7],
         [17,2,28,3,4], [6,3,5,5,8,3], [12,8,7], [15,2], [11],
         [5,6], [11,1], [7,7]]


@contextmanager
def corpus_from_archive(archive):
    if hashlib.sha256(open(archive, "rb").read()).hexdigest() != EXPECTED:
        raise SystemExit("Map Task archive SHA-256 mismatch")
    with tempfile.TemporaryDirectory(prefix="w2h-map-", dir=os.path.dirname(archive)) as tmp:
        with zipfile.ZipFile(archive) as z:
            for name in z.namelist():
                if name.startswith(("maptaskv2-2/Data/timed-units/", "maptaskv2-2/Data/moves/")) and name.endswith(".xml"):
                    target = os.path.join(tmp, *name.split("/"))
                    os.makedirs(os.path.dirname(target), exist_ok=True)
                    with z.open(name) as src, open(target, "wb") as dst:
                        dst.write(src.read())
        path = os.path.join(tmp, "maptaskv2-2", "Data", "timed-units")
        yield cd.people(path, 4)


def sampled(corpus, groups, shape, rng):
    out, order, role_pairs, rec_groups = [], [], [], []
    while len(order) < len(shape):
        order += list(rng.permutation(len(groups)))
    pick = lambda x: list(x)[rng.integers(len(x))]
    for d, pieces in enumerate(shape):
        for n in pieces:
            for _ in range(500):
                group = groups[order[d]]
                talk = corpus[group]
                talk = talk[pick(talk)]
                ra = pick(talk)
                rb = next(w for w in talk if w != ra)
                a, b = talk[ra], talk[rb]
                window = ct.window(sorted(a, key=lambda r: r[1]),
                                   sorted(b, key=lambda r: r[1]), n, rng)
                if window:
                    a, b = window
                    rid = len(out)
                    out.append((d, [(s, e, x["word"]) for s, e, x in a],
                                [(s, e, x["word"]) for s, e, x in b]))
                    role_pairs.append((ra, rb))
                    rec_groups.append(group)
                    break
            else:
                raise SystemExit("Map Task sample failed to reach frozen pair count")
    return out, role_pairs, rec_groups


class EventBase:
    """T-1533 event representation with the source-record index retained."""
    def __init__(self, recs):
        top = {w: i for i, (w, _) in enumerate(
            collections.Counter(r[2] for _, a, b in recs for r in a + b).most_common(9))}
        self.k = 10
        self.lab, ev, start, size = [], [], [], []
        for d, a, b in recs:
            pos = len(self.lab), len(self.lab) + len(a)
            self.lab += [top.get(r[2], 9) for r in a + b]
            for q, (own, oth) in enumerate(((a, b), (b, a))):
                po, pt = pos[q], pos[1-q]
                nb = max(len(oth) // 8, 1)
                first = len(start)
                for i in range(nb):
                    start.append(pt + i * 8)
                    size.append(8 if i < nb - 1 else len(oth) - i * 8)
                for c, j, i0 in ct.cues(own, oth):
                    ev.append((d, po+c, po+c-1, po+c-2 if c > 1 else -1, pt+j,
                               pt+i0-1 if i0 else -1,
                               first + min(j//8, nb-1), q,
                               own[c][0]-own[c-1][1], own[c][0]-oth[j][1]))
        self.ev = np.asarray(ev, dtype=float)
        self.lab = np.asarray(self.lab, dtype=int)
        self.start, self.size = np.asarray(start), np.asarray(size)
        self.names = list(top)

    def cue(self, shift):
        s = self.start[self.b]
        return self.lab[s + (self.j-s+shift[self.b]) % self.size[self.b]]

    def shift(self, rng):
        return (rng.random(len(self.size)) * self.size).astype(int)


def refit(e, rows):
    import copy
    z = copy.copy(e)
    z.ev = np.asarray(rows, dtype=float)
    z.n = len(z.ev)
    day, y, p1, p2, j, old, block, side = z.ev[:, :8].astype(int).T
    t = np.log(z.ev[:, 8:] + 0.05)
    hot = lambda i: np.eye(z.k)[z.lab[i]] * (i >= 0)[:, None]
    dq = (2 * day + side)[:, None] == np.arange(2 * day.max() + 2)
    X = np.hstack([hot(p1), hot(p2), hot(old), t, dq])
    Y = np.eye(z.k)[z.lab[y]]
    R = Y - X @ np.linalg.solve(X.T @ X + np.eye(X.shape[1]), X.T @ Y)
    z.R, z.q = R - R.mean(0), Y.mean(0) + 1 / z.n
    own = hot(p1).T @ Y + z.q
    z.p1, z.y = z.lab[p1], z.lab[y]
    z.habit = (own / own.sum(1, keepdims=True) - z.q) / np.sqrt(z.q)
    z.day, z.j, z.b = day, j, block
    return z


def direction_score(e, indices, rng):
    part = refit(e, e.ev[indices])
    copy = (np.eye(part.k) - part.q) / np.sqrt(part.q)
    def frozen(shift):
        cue = part.cue(shift)
        Z = ct.table(part, cue)[1]
        return float((ct.without(Z, copy, part.habit) ** 2).sum())
    real = frozen(np.zeros(len(part.size), int))
    beat = 0
    for _ in range(99):
        if frozen(part.shift(rng)) >= real - 1e-12:
            beat += 1
    return (1 + beat) / 100


def sample_result(corpus, groups, i, excluded=None):
    excluded_index = groups.index(excluded) if excluded is not None else None
    if excluded is not None:
        groups = [g for g in groups if g != excluded]
    rng = np.random.default_rng([20261222, i])
    recs, roles, rec_groups = sampled(corpus, groups, SHAPE, rng)
    e = EventBase(recs)
    event_ids = [(ri, q) for ri, (_, a, b) in enumerate(recs)
                 for q, (own, oth) in enumerate(((a, b), (b, a)))
                 for _ in ct.cues(own, oth)]
    ev = e.ev
    rid = np.asarray([ri for ri, _ in event_ids], dtype=int)
    roles = np.asarray(roles)
    q = np.asarray([side for _, side in event_ids], dtype=int)
    target = np.asarray([roles[r, side] for r, side in event_ids])
    candidates = {role: np.flatnonzero(target == role) for role in ("f", "g")}
    m = min(map(len, candidates.values()))
    groups_by_role = {role: {rec_groups[rid[k]] for k in candidates[role]} for role in candidates}
    supported = len(groups_by_role["f"] & groups_by_role["g"])
    if m < 250 or supported < 6:
        return {"i": i, "m": m, "groups": supported, "ok": 0,
                "p_gf": "", "p_fg": "", "hit_gf": 0, "hit_fg": 0}
    pick_rng = np.random.default_rng([20261223, i])
    chosen = {role: pick_rng.choice(candidates[role], m, replace=False) for role in ("f", "g")}
    p = {}
    for d, role in enumerate(("f", "g")):
        turn_rng = np.random.default_rng([20261224, i, d] if excluded is None else
                                         [20261224, i, 2 + excluded_index, d])
        p[role] = direction_score(e, chosen[role], turn_rng)
    return {"i": i, "m": m, "groups": supported, "ok": 1,
            "p_gf": p["f"], "p_fg": p["g"],
            "hit_gf": int(p["f"] <= .05), "hit_fg": int(p["g"] <= .05)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", required=True)
    ap.add_argument("--samples", type=int, default=200)
    ap.add_argument("--turns", type=int, default=99)
    ap.add_argument("--output", default="experiments/task-role-control-samples.csv")
    ap.add_argument("--loo-output", default="experiments/task-role-control-loo.csv")
    args = ap.parse_args()
    if args.samples != 200 or args.turns != 99:
        raise SystemExit("frozen plan requires 200 samples and 99 turns")
    with corpus_from_archive(os.path.abspath(args.archive)) as corpus:
        groups = cd.halves(corpus)[1]
        out = [sample_result(corpus, groups, i) for i in range(200)]
        loo = {g: [sample_result(corpus, groups, i, g) for i in range(200)] for g in groups}
    import csv
    with open(args.output, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader(); w.writerows(out)
    with open(args.loo_output, "w", newline="", encoding="utf-8") as f:
        fields = ["excluded"] + list(out[0])
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for g, rows in loo.items():
            for row in rows:
                w.writerow({"excluded": g, **row})
    good = [r for r in out if r["ok"]]
    rate = lambda rows, key: sum(r[key] for r in rows if r["ok"]) / sum(r["ok"] for r in rows)
    a, b = rate(good, "hit_gf"), rate(good, "hit_fg")
    diffs = [rate(rows, "hit_gf") - rate(rows, "hit_fg") for rows in loo.values()
             if sum(r["ok"] for r in rows) >= 180]
    sign = sum((x > 0) == (a > b) for x in diffs)
    median = float(np.median(np.abs(diffs))) if diffs else 0
    asym = len(good) >= 180 and abs(a-b) >= .30 and sign >= 6 and median >= .20
    robust = len(good) >= 180 and min(a,b) >= .60 and abs(a-b) < .20
    print("coverage", len(good), "/ 200; min matched pairs", min(r["m"] for r in out))
    print("g->f", f"{a:.3f}", "f->g", f"{b:.3f}", "signed difference", f"{a-b:+.3f}")
    print("LOO differences", ",".join(f"{x:+.3f}" for x in diffs), "same sign", sign, "median abs", f"{median:.3f}")
    print("verdict", "ROLE_DIRECTION_DEPENDENCE" if asym else "ROLE_ROBUST" if robust else "INCONCLUSIVE")


if __name__ == "__main__":
    main()
