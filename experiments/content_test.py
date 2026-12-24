"""Does what A calls change what B calls next? One test, chosen on people.

Plan: experiments/content-test-plan.md. Requires numpy.
"""
import argparse
import multiprocessing as mp
import os
import pickle
from collections import Counter

import numpy as np

import content_data as cd

LONG, K, BLOCK = 30.0, 10, 8
FROZEN = "no copy, no habit"


def cues(own, oth):
    """(k, j, i0): own call k starts within 30 s of the end of call k-1; j is the
    last call of the others that ended between them, i0 the first one. Calls are
    sorted by their ends."""
    e = np.array([r[1] for r in oth])
    out = []
    for k in range(1, len(own)):
        a, b = own[k - 1][1], own[k][0]
        j = np.searchsorted(e, b) - 1 if len(e) else -1
        if 0 < b - a <= LONG and j >= 0 and e[j] > a:
            out.append((k, j, np.searchsorted(e, a, "right")))
    return out


class Events:
    """All cue-target pairs of a data set [(date, calls A, calls B)], both ways round."""

    def __init__(self, recs, k=K, block=BLOCK):
        recs = [(d, sorted(a, key=lambda r: r[1]), sorted(b, key=lambda r: r[1])) for d, a, b in recs]
        top = {w: i for i, (w, _) in enumerate(Counter(r[2] for _, a, b in recs for r in a + b).most_common(k - 1))}
        self.names = [w for w, _ in sorted(top.items(), key=lambda x: x[1])] + ["other"]
        lab, ev, start, size = [], [], [], []
        for d, a, b in recs:
            pos = len(lab), len(lab) + len(a)
            lab += [top.get(r[2], k - 1) for r in a + b]
            for q, (own, oth) in enumerate(((a, b), (b, a))):
                po, pt = pos[q], pos[1 - q]
                # the cue sequence is cut into blocks; a short rest joins the last one
                nb = max(len(oth) // block, 1) if block else 1
                first = len(start)
                for i in range(nb):
                    start.append(pt + i * (block or 0))
                    size.append(block if i < nb - 1 else len(oth) - i * (block or 0))
                for c, j, i0 in cues(own, oth):
                    ev.append((d, po + c, po + c - 1, po + c - 2 if c > 1 else -1, pt + j,
                               pt + i0 - 1 if i0 else -1, first + (min(j // block, nb - 1) if block else 0),
                               q, own[c][0] - own[c - 1][1], own[c][0] - oth[j][1]))
        ev, self.lab = np.array(ev, float), np.array(lab)
        (day, y, p1, p2, self.j, old, self.b, q), t = ev[:, :8].astype(int).T, np.log(ev[:, 8:] + 0.05)
        self.k, self.n, self.day = k, len(ev), day
        self.start, self.size = np.array(start), np.array(size)
        hot = lambda i: np.eye(k)[self.lab[i]] * (i >= 0)[:, None]
        dq = (2 * day + q)[:, None] == np.arange(2 * day.max() + 2)
        # what B does by habit and situation: its last two calls, the call of A that
        # it had already heard before its own last call, the pauses, date and side
        X = np.hstack([hot(p1), hot(p2), hot(old), t, dq])
        Y = np.eye(k)[self.lab[y]]
        self.p1, self.y = self.lab[p1], self.lab[y]
        R = Y - X @ np.linalg.solve(X.T @ X + np.eye(X.shape[1]), X.T @ Y)
        self.R, self.q = R - R.mean(0), Y.mean(0) + 1 / self.n
        own = hot(p1).T @ Y + self.q
        self.habit = (own / own.sum(1, keepdims=True) - self.q) / np.sqrt(self.q)

    def cue(self, shift):
        s = self.start[self.b]
        return self.lab[s + (self.j - s + shift[self.b]) % self.size[self.b]]

    def shift(self, rng):
        return (rng.random(len(self.size)) * self.size).astype(int)


def without(Z, *rows):
    """Z with the direction rows[i] taken out of row i, one set after the other."""
    done = []
    for V in rows:
        for U in done:
            V = V - (V * U).sum(1, keepdims=True) * U
        V = V / np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-9)
        Z = Z - (Z * V).sum(1, keepdims=True) * V
        done.append(V)
    return Z


def table(e, c):
    """Leftovers of B's symbol summed by heard symbol: raw, scaled, and the scale."""
    S = np.zeros((e.k, e.k))
    np.add.at(S, c, e.R)
    D = np.sqrt(np.outer(np.bincount(c, minlength=e.k) / e.n + 1 / e.n, e.q) * e.n)
    return S, S / D, D


def scores(e, shift):
    """The frozen statistic and the others tried on symbols."""
    c, k = e.cue(shift), e.k
    (S, Z, D), out = table(e, c), {}
    out["pearson"] = (Z ** 2).sum()
    # A call credited to the wrong side looks like an answer that repeats B's own
    # habit. Remove, from each row, B's own way of going on after that symbol.
    copy = (np.eye(k) - e.q) / np.sqrt(e.q)
    out["no copy"] = (without(Z, copy) ** 2).sum()
    out["no habit"] = (without(Z, e.habit) ** 2).sum()
    out["no copy, no habit"] = (without(Z, copy, e.habit) ** 2).sum()
    out["frequent"] = (S ** 2).sum() / e.n
    out["half"] = (S ** 2 / D).sum()
    out["same"] = abs(np.trace(S))
    out["one axis"] = np.linalg.svd(Z, compute_uv=False)[0]
    Sd = np.zeros((e.day.max() + 1, k, k))
    np.add.at(Sd, (e.day, c), e.R)
    Sd /= np.sqrt(D)
    out["across dates"] = (Sd.sum(0) ** 2).sum() - (Sd ** 2).sum()
    N, g = np.zeros((k, k, k)), 0
    np.add.at(N, (e.p1, c, e.y), 1)
    for d in np.unique(e.day):
        t = e.day == d
        M = N.copy()
        np.add.at(M, (e.p1[t], c[t], e.y[t]), -1)
        A = M.sum((0, 1)) + 1
        A /= A.sum()
        b, C = M.sum(1) + 3 * A, M.sum(0) + 20 * A
        b, C = b / b.sum(1, keepdims=True), C / C.sum(1, keepdims=True)
        P = b[e.p1[t]] * (C[c[t]] / A) ** 0.7
        P /= P.sum(1, keepdims=True)
        i = np.arange(t.sum())
        g += np.log2(P[i, e.y[t]] / b[e.p1[t], e.y[t]]).sum()
    out["held-out bits"] = g / e.n
    return out


def largest(e, n=10):
    """The cells of the plain table farthest from chance."""
    Z = table(e, e.cue(np.zeros(len(e.size), int)))[1]
    return sorted(((Z[i, j], i, j) for i in range(e.k) for j in range(e.k)), key=lambda c: -abs(c[0]))[:n]


def test(recs, rng, turns=199, k=K, block=BLOCK):
    """p value per statistic: the labels of the heard sequence are turned within blocks."""
    e = Events(recs, k, block)
    real = scores(e, np.zeros(len(e.size), int))
    beat = Counter()
    for _ in range(turns):
        s = scores(e, e.shift(rng))
        beat.update(x for x in real if s[x] >= real[x] - 1e-12)
    return {x: (1 + beat[x]) / (turns + 1) for x in real}, e.n, real


# ------------------------------------------------------- samples of people
def window(a, b, n, rng):
    """A random stretch of a conversation holding n cue-target pairs (both ways)."""
    ends = sorted([a[k][0] for k, _, _ in cues(a, b)] + [b[k][0] for k, _, _ in cues(b, a)])
    if len(ends) < n:
        return None
    i = rng.integers(len(ends) - n + 1)
    hi, los = ends[i + n - 1], sorted(r[1] for r in a + b if r[1] < ends[i + n - 1])
    left, right = 0, len(los)                  # latest start that still holds n pairs
    while right - left > 1:
        mid = (left + right) // 2
        x, y = ([r for r in v if r[1] >= los[mid] and r[0] <= hi] for v in (a, b))
        left, right = (mid, right) if len(cues(x, y)) + len(cues(y, x)) >= n else (left, mid)
    return tuple([r for r in v if r[1] >= los[left] and r[0] <= hi] for v in (a, b))


def sample(corpus, groups, shape, rng, symbol="word", strangers=False):
    """People in the shape of a whale table: one group per date, one stretch per recording."""
    out, order = [], []
    while len(order) < len(shape):
        order += list(rng.permutation(len(groups)))
    pick = lambda x: list(x)[rng.integers(len(x))]
    for d, rec in enumerate(shape):
        for n in rec:
            for _ in range(500):
                talk = corpus[groups[order[d]]]
                talk = talk[pick(talk)]
                me = pick(talk)
                a = talk[me]
                if strangers:
                    talk = corpus[groups[(order[d] + 1 + rng.integers(len(groups) - 1)) % len(groups)]]
                    talk = talk[pick(talk)]
                    me = pick(talk)
                b = [r for w in talk if w != me for r in talk[w]]
                w = window(sorted(a, key=lambda r: r[1]), sorted(b, key=lambda r: r[1]), n, rng)
                if w:
                    out.append((d,) + tuple([(s, e, x[symbol]) for s, e, x in v] for v in w))
                    break
    return out


def swap(recs, share, rng):
    """Credit a share of the calls to the wrong side."""
    out = []
    for d, a, b in recs:
        fa, fb = rng.random(len(a)) < share, rng.random(len(b)) < share
        out.append((d, [r for r, f in zip(a, fa) if not f] + [r for r, f in zip(b, fb) if f],
                    [r for r, f in zip(b, fb) if not f] + [r for r, f in zip(a, fa) if f]))
    return out


# ---------------------------------------------------------------- whales
def whales(folder, which):
    """[(date, wearer, others)] with one tag per date (the one with most pairs)."""
    table, shape = cd.s19a(os.path.join(folder, "S19A", "s19a.csv"))
    if which == "S04":
        table = cd.s04(os.path.join(folder, "S04"), shape)
    by_end = lambda v: sorted(v, key=lambda r: r[1])
    size, tags = Counter(), {}
    for (tag, _), (a, b) in table.items():
        a, b = by_end(a), by_end(b)
        size[tag] += len(cues(a, b)) + len(cues(b, a))
    for tag in sorted(size):
        day = tag[:5]
        if which == "S04" or day not in tags or size[tag] > size[tags[day]]:
            tags[day if which != "S04" else tag] = tag
    dates = sorted({t[:5] for t in tags.values()})
    return [(dates.index(tag[:5]), by_end(a), by_end(b)) for (tag, _), (a, b) in sorted(table.items())
            if tag in tags.values() and cues(by_end(a), by_end(b)) + cues(by_end(b), by_end(a))]


def shape_of(recs):
    out = [[] for _ in range(1 + max(r[0] for r in recs))]
    for d, a, b in recs:
        n = len(cues(a, b)) + len(cues(b, a))
        out[d] += [30] * (n // 30) + [n % 30] * (n % 30 > 0)   # no conversation is that long
    return out


def unpaired(recs, rng):
    """Whale control: each wearer sequence beside other voices of other dates, laid
    end to end until they cover it. Every sequence keeps its own order and pauses."""
    out = []
    for d, a, b in recs:
        far = [r[2] for r in recs if r[0] != d and len(r[2]) >= 2]
        both = a + b
        t, end, new = min(r[0] for r in both), max(r[1] for r in both), []
        while t < end:
            v = far[rng.integers(len(far))]
            new += [(s + t - v[0][0], e + t - v[0][0], x) for s, e, x in v]
            t = new[-1][1] + 4
        new = sorted([r for r in new if r[1] <= end], key=lambda r: r[1])
        n = len(cues(a, b)) + len(cues(b, a))          # as many pairs as were recorded
        out.append((d, *(window(a, new, n, rng) or (a, new))))
    return [r for r in out if cues(r[1], r[2]) + cues(r[2], r[1])]


def answers(recs, share, rng):
    """Plant: with this chance a call takes the symbol paired with the one just heard.
    The pairing is one random code for all, and never a copy."""
    names = [x for x, _ in Counter(r[2] for _, a, b in recs for r in a + b).most_common(K - 1)]
    step = 1 + rng.integers(len(names) - 1)
    code = {x: names[(i + step) % len(names)] for i, x in enumerate(names)}
    out = []
    for d, a, b in recs:
        a, b, new = sorted(a, key=lambda r: r[1]), sorted(b, key=lambda r: r[1]), []
        for own, oth in ((a, b), (b, a)):
            v = list(own)
            for k, j, _ in cues(own, oth):
                if rng.random() < share and oth[j][2] in code:
                    v[k] = (own[k][0], own[k][1], code[oth[j][2]])
            new.append(v)
        out.append((d, *new))
    return out


def drift(recs, share, every, kind, rng):
    """Control: both sides draw this share of symbols from one shared mood that
    changes about once in `every` seconds. Nobody answers anybody. A mood is one
    symbol ('one'), a set of three ('three'), or a different one for each side ('sides')."""
    names = [x for x, _ in Counter(r[2] for _, a, b in recs for r in a + b).most_common(K - 1)]
    out = []
    for d, a, b in recs:
        t = min(r[0] for r in a + b)
        edge, mood = [t], [rng.integers(len(names))]
        while edge[-1] < max(r[1] for r in a + b):
            edge.append(edge[-1] + rng.exponential(every))
            mood.append(rng.integers(len(names)))
        new = []
        for side, v in enumerate((a, b)):
            add = lambda: {"one": 0, "three": 3 * rng.integers(3), "sides": 2 * side}[kind]
            new.append([(s, e, names[(mood[np.searchsorted(edge, s, "right") - 1] + add()) % len(names)]
                         if rng.random() < share else x) for s, e, x in v])
        out.append((d, *new))
    return out


# ---------------------------------------------------------------- driver
DATA = {}


def one(job):
    cell, i = job
    rng = np.random.default_rng([20261222, i])
    where, plant = cell["who"], cell.get("plant", ())
    if where in ("S19A", "S04", "both"):
        recs = unpaired(DATA[where], rng)
    else:
        corpus, groups = DATA[where[:-1]]
        recs = sample(corpus, groups[int(where[-1]) - 1], cell["shape"] * cell.get("times", 1), rng,
                      cell.get("symbol", "word"), cell.get("strangers", False))
    if plant:
        recs = {"answers": answers, "drift": drift, "swap": swap}[plant[0]](recs, *plant[1:], rng)
    return test(recs, rng, 99, cell.get("k", K), cell.get("block", BLOCK))


def rates(cells, draws, procs):
    """Share of draws with p <= 0.05, for every statistic."""
    with mp.get_context("fork").Pool(procs) as pool:   # workers read DATA
        for cell in cells:
            r = pool.map(one, [(cell, i) for i in range(draws)], chunksize=2)
            yield cell, round(np.mean([n for _, n, _ in r])), \
                {x: float(np.mean([p[x] <= 0.05 for p, _, _ in r])) for x in r[0][0]}


def load(folder, people):
    f = os.path.join(people, "people.pkl")            # our own cache, never shared
    if not os.path.exists(f):
        with open(f, "wb") as out:
            pickle.dump({"map": cd.people(os.path.join(people, "maptask/maptaskv2-2/Data/timed-units"), 4),
                         "ami": cd.people(os.path.join(folder, "SAMI/ami/words"), 6),
                         "icsi": cd.people(os.path.join(people, "icsi/ICSI/Words"), 6)}, out)
    with open(f, "rb") as inp:
        d = pickle.load(inp)
    split = {"map": cd.halves(d["map"]), "icsi": ([], sorted(d["icsi"])),
             "ami": cd.halves([g for g in d["ami"] if g[:3] in ("ES2", "IS1", "TS3")], ("ES2002", "IS1000", "TS3003"))}
    DATA.update({n: (d[n], split[n]) for n in d})
    for w in ("S19A", "S04"):
        DATA[w] = whales(folder, w)
    top = 1 + max(r[0] for r in DATA["S19A"])
    DATA["both"] = DATA["S19A"] + [(d + top, a, b) for d, a, b in DATA["S04"]]
    return {w: shape_of(DATA[w]) for w in ("S19A", "S04", "both")}


def cells(name, shape):
    a, b, c = shape["S19A"], shape["S04"], shape["both"]
    if name == "build":
        m = dict(who="map1", shape=a)
        w = dict(who="S19A")
        return [m, dict(m, k=6), dict(m, block=0), dict(m, block=4), dict(m, shape=b), dict(m, shape=c),
                dict(m, strangers=True), dict(m, symbol="size"), dict(m, symbol="kind"), dict(who="ami1", shape=a),
                w, dict(who="S04")] \
            + [dict(w, plant=("swap", x)) for x in (0.1, 0.25)] \
            + [dict(w, plant=("drift", x, t, k)) for x, t, k in ((0.5, 60, "one"), (0.5, 60, "three"),
                                                                (0.5, 60, "sides"), (0.5, 180, "sides"), (0.3, 60, "sides"))] \
            + [dict(w, plant=("answers", x)) for x in (0.05, 0.075, 0.1, 0.15)] \
            + [dict(who="S04", plant=("answers", x)) for x in (0.1, 0.2, 0.3)] \
            + [dict(who="both", plant=("answers", x)) for x in (0.075, 0.1)]
    out = []
    for w in ("map2", "ami2", "icsi2"):
        out += [dict(who=w, shape=a), dict(who=w, shape=b), dict(who=w, shape=a, strangers=True)]
    return out + [dict(who="map2", shape=c), dict(who="map2", shape=a, symbol="size"),
                  dict(who="map2", shape=a, strangers=True, plant=("swap", 0.1))] \
        + [dict(who=w, shape=a, times=t) for w in ("ami2", "icsi2") for t in (2, 4)]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("what", choices=["counts", "build", "confirm", "whales"])
    p.add_argument("--data", required=True, help="folder with S19A, S04 and SAMI")
    p.add_argument("--people", required=True, help="folder with maptask and icsi")
    p.add_argument("--draws", type=int, default=200)
    p.add_argument("--procs", type=int, default=2)
    o = p.parse_args()
    shape = load(o.data, o.people)
    if o.what == "counts":
        for w, s in shape.items():
            print(w, "dates", len(s), "pairs", sum(map(sum, s)), "by date", [sum(x) for x in s])
    elif o.what == "whales":                       # once, after the plan is public
        for w in ("S19A", "S04"):
            day = Counter({d: sum(x) for d, x in enumerate(shape[w])}).most_common(1)[0][0]
            rest = [(d - (d > day), a, b) for d, a, b in DATA[w] if d != day]
            for name, recs in ((w, DATA[w]), (w + " without its largest date", rest)):
                q, n, real = test(recs, np.random.default_rng(20261222), 1999)
                print(name, "pairs", n, "p %.4f" % q[FROZEN], "statistic %.1f" % real[FROZEN],
                      "| not decisive:", {x: round(v, 4) for x, v in q.items() if x != FROZEN})
            e = Events(DATA[w])
            seen = Counter(zip(e.cue(np.zeros(len(e.size), int)), e.y))
            for z, i, j in largest(e):
                print("   heard %s, next %s: %d times, %+.1f" % (e.names[i], e.names[j], seen[i, j], z))
    else:
        with open(os.path.join(o.people, o.what + ".csv"), "w", newline="") as f:
            for cell, n, r in rates(cells(o.what, shape), o.draws, o.procs):
                name = " ".join("%s=%s" % (k, "/".join(map(str, v)) if isinstance(v, tuple) else v)
                                for k, v in cell.items() if k != "shape")
                on = next((w for w in shape if cell.get("shape") == shape[w]), "")
                if f.tell() == 0:
                    f.write("setting,size of,pairs,draws," + ",".join('"%s"' % x for x in r) + "\n")
                f.write("%s,%s,%d,%d,%s\n" % (name, on, n, o.draws, ",".join("%.3f" % v for v in r.values())))
                f.flush()
                print(name, on, n, "%.3f" % r[FROZEN], flush=True)


if __name__ == "__main__":
    main()
