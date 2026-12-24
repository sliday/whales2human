"""Would the two omnibus listener tests notice people talking?

Runs the T-866 test (when does the wearer call next?) and the T-896 test
(what does it call next?) on human meetings with the words removed.
Plan: experiments/human-control-plan.md. Written without importing the
earlier programs. Requires numpy.
"""
import csv
import glob
import hashlib
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

import numpy as np

RETAG_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DAYS = {"sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24",
        "sw114b": "2014-04-24", "sw119a": "2014-04-29", "sw119b": "2014-04-29",
        "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw078b": "2015-03-19",
        "sw078c": "2015-03-19", "sw085a": "2015-03-26", "sw090a": "2015-03-31",
        "sw090b": "2015-03-31"}
BIG = "2015-03-02"
BIN, LONG, RIDGE, NEED = 0.25, 30.0, 1.0, 0.02
EDGES = np.array([0, 0.5, 1, 2, 4, 8, np.inf])
WHALE_CUTS = (4, 5, 6, 7, 8)          # classes <=3, 4, 5, 6, 7, >=8

# ---------------------------------------------------------------- inputs
# An event is (start, end, count, duration, first act, last act); acts are -1
# for whales. A recording is dict(day, own=[events], other=[events], lo, hi).


def whale_recordings(path):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != RETAG_SHA:
        sys.exit("retagged table: checksum mismatch")
    recs = {}
    for r in csv.DictReader(raw.decode("utf-8").splitlines()):
        if r["Tag"] not in DAYS or r["Focal"] not in ("0.0", "1.0"):
            continue
        n = int(float(r["nClicks"]))
        g = [float(r["ICI%d" % k]) for k in range(1, min(n, 41))]
        whole = len(g) == n - 1 and all(x > 0 for x in g)
        d = sum(g) if whole else float(r["Duration"])
        # T-866 sums the positive gaps; the two agree when the row is whole
        s = float(r["TsTo"])
        rec = recs.setdefault((r["Tag"], r["REC"]), dict(day=DAYS[r["Tag"]], own=[], other=[]))
        rec["own" if r["Focal"] == "1.0" else "other"].append((s, s + d, n, d, -1, -1))
    return [finish(r) for r in recs.values()]


def finish(rec, lo=None, hi=None):
    rec["own"].sort(key=lambda e: e[0])
    rec["other"].sort(key=lambda e: e[0])
    ev = rec["own"] + rec["other"]
    rec["lo"] = min(e[0] for e in ev) if lo is None else lo
    rec["hi"] = max(e[1] for e in ev) if hi is None else hi
    return rec




NAME = "{http://nite.sourceforge.net/}"

# Six groups of the corpus's own dialogue acts, fixed before scoring:
# 0 backchannel, 1 stall or fragment, 2 inform, 3 assess or comment,
# 4 suggest or offer, 5 ask for something.
ACTS = {1: 0, 2: 1, 3: 1, 4: 2, 9: 3, 12: 3, 14: 3, 15: 3, 16: 3, 6: 4, 7: 4, 5: 5, 8: 5, 11: 5, 13: 5}


def act_of_words(path):
    """Word number -> act group, from the corpus's dialogue-act file."""
    out = {}
    if not os.path.exists(path):
        return out
    for d in ET.parse(path).getroot():
        kind = span = None
        for c in d:
            h = c.get("href", "")
            if c.tag.endswith("pointer") and "da-types" in h:
                kind = ACTS[int(re.search(r"ami_da_(\d+)", h).group(1))]
            elif c.tag.endswith("child"):
                ids = [int(x) for x in re.findall(r"\.[a-z]+(\d+)\)", h)]
                span = (ids[0], ids[-1])
        if span is not None:
            for i in range(span[0], span[1] + 1):
                out[i] = 1 if kind is None else kind
    return out


def spoken_runs(path, pause):
    """One speaker's words joined into runs separated by at least `pause` s."""
    acts = act_of_words(path.replace(os.sep + "words" + os.sep, os.sep + "dialogueActs" + os.sep)
                        .replace(".words.xml", ".dialog-act.xml"))
    runs = []
    for w in ET.parse(path).getroot():
        if not w.tag.endswith("w") or w.get("punc") == "true":
            continue
        if w.get("starttime") is None or w.get("endtime") is None:
            continue
        s, e = float(w.get("starttime")), float(w.get("endtime"))
        if not e >= s or not re.search(r"\w", w.text or ""):
            continue
        num = int(re.search(r"(\d+)$", w.get(NAME + "id")).group(1))
        runs.append((s, e, acts.get(num, 1)))
    runs.sort()
    out = []
    for s, e, k in runs:
        if out and s - out[-1][1] < pause:
            out[-1][1] = max(out[-1][1], e)
            out[-1][2] += 1
            out[-1][4] = k
        else:
            out.append([s, e, 1, k, k])
    return [(s, e, n, e - s, f, l) for s, e, n, f, l in out]


def people(ami):
    """(meeting, channel letter) -> stable participant name."""
    who = {}
    for m in ET.parse(os.path.join(ami, "corpusResources", "meetings.xml")).getroot():
        for sp in m:
            if sp.tag.endswith("speaker"):
                who[(m.get("observation"), sp.get("nxt_agent"))] = sp.get("global_name")
    return who


def meetings(ami, groups, pause):
    who = people(ami)
    out = {}
    for g in groups:
        for f in sorted(glob.glob(os.path.join(ami, "words", g + "*.words.xml"))):
            m, a = os.path.basename(f).split(".")[:2]
            out.setdefault(g, {}).setdefault(m, {})[who[(m, a)]] = spoken_runs(f, pause)
    return out


# ------------------------------------------------------------- features
def eligible(own):
    keep = []
    for k in range(1, len(own)):
        gap = own[k][0] - own[k - 1][1]
        if 0 < gap <= LONG:
            keep.append(k)
    return keep


def arr(ev):
    a = np.array(ev, float).reshape(-1, 6)
    return a[np.argsort(a[:, 0], kind="stable")]


def shifted(rec, rng):
    a = arr(rec["other"])
    span = rec["hi"] - rec["lo"]
    if len(a) and span > 0:
        off = rng.uniform(0.25, 0.75) * span
        s = (a[:, 0] - rec["lo"] + off) % span + rec["lo"]
        a = np.column_stack([s, s + a[:, 1] - a[:, 0], a[:, 2:]])
        a = a[np.argsort(s, kind="stable")]
    return a


def relabelled(rec, rng):
    a = arr(rec["other"])
    a[:, 2:] = a[rng.permutation(len(a)), 2:]
    return a


def when_own(recs):
    """Own-history rows for every 0.25 s step; returns H, X, y, gap id, times."""
    H, X, y, gid, tt, rid, days = [], [], [], [], [], [], []
    for ri, r in enumerate(recs):
        own = r["own"]
        st = np.array([e[0] for e in own])
        for k in eligible(own):
            p = own[k - 1]
            gap = own[k][0] - p[1]
            nb = int(gap // BIN) + 1
            rel = BIN * np.arange(nb)
            t = p[1] + rel
            H.append(((rel[:, None] >= EDGES[:-1]) & (rel[:, None] < EDGES[1:])).astype(float))
            back = p[0] - own[k - 2][1] if k >= 2 else -1
            known = 0 < back <= LONG
            n60 = np.searchsorted(st, t, "left") - np.searchsorted(st, t - 60, "left")
            X.append(np.column_stack([np.full(nb, math.log(p[2])), np.full(nb, math.log(max(p[3], 1e-3))),
                                      np.full(nb, math.log(back) if known else 0.0),
                                      np.full(nb, 0.0 if known else 1.0), np.log1p(n60)]))
            v = np.zeros(nb)
            v[-1] = 1
            y.append(v)
            gid.append(np.full(nb, len(days)))
            tt.append(t)
            rid.append(np.full(nb, ri))
            days.append(r["day"])
    c = np.concatenate
    return c(H), c(X), c(y), c(gid), c(tt), c(rid), np.array(days)


def when_other(a, t):
    """Slow (2), timing (5) and form (2) columns from the other voices."""
    z = np.zeros((len(t), 9))
    z[:, 1] = 1
    if not len(a):
        return z
    s, e = a[:, 0], a[:, 1]
    i = np.searchsorted(s, t, "left")
    c = i - np.searchsorted(s, t - 30, "left")
    z[:, 0], z[:, 1] = np.log1p(c), c == 0
    top = np.concatenate([[-np.inf], np.maximum.accumulate(e)])
    z[:, 2] = top[i] > t
    o = np.argsort(e, kind="stable")
    j = np.searchsorted(e[o], t, "right")
    has = j > 0
    last = o[np.maximum(j - 1, 0)]
    ago = np.where(has, t - e[last], np.inf)
    for q, (lo, hi) in enumerate(((0, 1), (1, 2), (2, 4), (4, 8))):
        z[:, 3 + q] = (ago >= lo) & (ago < hi)
    near = has & (ago < 30)
    z[:, 7] = np.where(near, np.log(a[last, 2]), 0)
    z[:, 8] = np.where(near, np.log(np.maximum(a[last, 3], 1e-3)), 0)
    return z


def hot(c, k=6):
    m = np.zeros((len(c), k))
    ok = c >= 0
    m[np.flatnonzero(ok), c[ok]] = 1
    return m


def classes(e, cuts):
    """Class of the wearer's own event: by size, or by its first act."""
    return int(e[4]) if cuts == "act" else int(np.searchsorted(cuts, e[2], "right"))


def what_own(recs, cuts):
    row, rid = [], []
    for ri, r in enumerate(recs):
        own = r["own"]
        for k in eligible(own):
            p, q = own[k - 1], own[k]
            two = own[k - 2] if k >= 2 else None
            row.append((p[0], p[1], p[2], p[3], q[0], classes(p, cuts), classes(q, cuts),
                        classes(two, cuts) if two else -1))
            rid.append(ri)
    row = np.array(row, float)
    p1, y, p2 = row[:, 5].astype(int), row[:, 6].astype(int), row[:, 7].astype(int)
    X = np.column_stack([hot(p1), hot(p2), p2 < 0, np.log(row[:, 4] - row[:, 1]),
                         np.log(np.maximum(row[:, 3], 1e-3))])
    return X, y, row, np.array(rid), p1


def what_other(a, row, p1, cuts):
    n = len(row)
    slow, heard, plac = np.zeros((n, 2)), np.zeros((n, 9)), np.zeros((n, 10))
    slow[:, 1] = 1
    plac[:, 9] = 1
    if not len(a):
        return slow, heard, plac
    s, e = a[:, 0], a[:, 1]
    t, pe = row[:, 4], row[:, 1]
    slow[:, 0] = np.log1p(np.searchsorted(s, t, "left") - np.searchsorted(s, t - 60, "left"))
    o = np.argsort(e, kind="stable")
    j = np.searchsorted(e[o], t, "left") - 1
    cue = o[np.maximum(j, 0)]
    ok = (j >= 0) & (e[cue] > pe)
    slow[:, 1] = ~ok
    cc = a[:, 5].astype(int) if cuts == "act" else np.searchsorted(cuts, a[:, 2], "right")

    def block(ix, dist):
        return np.column_stack([hot(cc[ix]), np.log(np.maximum(a[ix, 3], 1e-3)), cc[ix] == p1,
                                np.log(np.maximum(dist, 1e-3))])
    heard[ok] = block(cue, t - e[cue])[ok]
    m = np.minimum(np.searchsorted(s, t, "right"), len(s) - 1)
    ok = (s[m] > t) & (s[m] <= t + LONG)
    plac[ok, :9] = block(m, s[m] - t)[ok]
    plac[ok, 9] = 0
    return slow, heard, plac


# --------------------------------------------------------------- models
def zscale(X, tr):
    mu, sd = X[tr].mean(0), X[tr].std(0)
    sd = np.where(sd == 0, 1, sd)
    return (X - mu) / sd


def fit_bits_binary(H, X, y, tr, te, warm=None, key=None):
    """Ridge logistic by Newton steps; levels in H are not penalised."""
    D = np.hstack([H, zscale(X, tr)])
    A, b = D[tr], y[tr]
    pen = np.r_[np.full(H.shape[1], 1e-9), np.full(X.shape[1], RIDGE)]
    w = np.zeros(D.shape[1])
    w[:H.shape[1]] = math.log(b.mean() / (1 - b.mean()))
    if warm is not None and key in warm:
        w = warm[key].copy()          # same optimum, fewer steps

    def loss(v):
        z = A @ v
        return np.sum(np.logaddexp(0, z) - b * z) + 0.5 * np.sum(pen * v * v)
    now = loss(w)
    for _ in range(60):
        p = 1 / (1 + np.exp(-(A @ w)))
        g = A.T @ (p - b) + pen * w
        h = (A * (p * (1 - p))[:, None]).T @ A + np.diag(pen)
        step = np.linalg.solve(h, g)
        f = 1.0
        while loss(w - f * step) > now + 1e-12 and f > 1e-6:
            f /= 2
        w = w - f * step
        new = loss(w)
        if now - new < 1e-7:
            break
        now = new
    if warm is not None:
        warm.setdefault(key, w)
    z = D[te] @ w
    return (y[te] * z - np.logaddexp(0, z)) / math.log(2)


def fit_bits_classes(X, y, tr, te, warm=None, key=None, k=6):
    Z = np.hstack([np.ones((len(X), 1)), zscale(X, tr)])
    A, d = Z[tr], Z.shape[1]
    Y = np.eye(k)[y[tr]][:, 1:]
    pen = np.tile(np.r_[1e-3, np.full(d - 1, RIDGE)], k - 1)
    w = np.zeros((k - 1) * d)
    if warm is not None and key in warm:
        w = warm[key].copy()

    def lp(M, v):
        E = np.hstack([np.zeros((len(M), 1)), M @ v.reshape(k - 1, d).T])
        return E - np.logaddexp.reduce(E, axis=1)[:, None]
    ytr = y[tr]
    loss = lambda v: -lp(A, v)[np.arange(len(ytr)), ytr].sum() + 0.5 * np.sum(pen * v * v)
    now = loss(w)
    for _ in range(80):
        P = np.exp(lp(A, w))[:, 1:]
        g = ((P - Y).T @ A).ravel() + pen * w
        h = np.empty((len(w), len(w)))
        for i in range(k - 1):
            for j in range(i, k - 1):
                c = P[:, i] * ((i == j) - P[:, j])
                b = (A * c[:, None]).T @ A
                h[i * d:(i + 1) * d, j * d:(j + 1) * d] = b
                h[j * d:(j + 1) * d, i * d:(i + 1) * d] = b.T
        step = np.linalg.solve(h + np.diag(pen), g)
        f = 1.0
        while loss(w - f * step) > now + 1e-12 and f > 1e-6:
            f /= 2
        w = w - f * step
        new = loss(w)
        if now - new < 1e-7:
            break
        now = new
    if warm is not None:
        warm.setdefault(key, w)
    return lp(Z[te], w)[np.arange(len(y[te])), y[te]] / math.log(2)


def day_means(v, days):
    u = sorted(set(days))
    return np.array([v[days == d].mean() for d in u])


def when_scores(H, X, y, gid, days, need, warm):
    """Held-out bits per gap for each requested set of columns."""
    dd, out = days[gid], {}
    for name, M in need.items():
        v = np.zeros(len(days))
        for d in sorted(set(days)):
            te = dd == d
            np.add.at(v, gid[te], fit_bits_binary(H, M, y, ~te, te, warm, (name, d)))
        out[name] = v
    return out


def what_scores(y, days, need, warm):
    out = {}
    for name, M in need.items():
        v = np.zeros(len(y))
        for d in sorted(set(days)):
            te = days == d
            v[te] = fit_bits_classes(M, y, ~te, te, warm, (name, d))
        out[name] = v
    return out


def verdict(per_day, big, nulls, extra=True):
    m = per_day.mean()
    if m < NEED:
        return "fails"
    if nulls is not None and not m > np.quantile(nulls, 0.95):
        return "fails"
    if (per_day > 0).sum() >= math.ceil(5 * len(per_day) / 7) and np.delete(per_day, big).mean() > 0:
        return "supported" if extra else "shared state"
    return "inconclusive"


def run_when(recs, big, nnull, rng):
    H, X, y, gid, t, rid, days = when_own(recs)

    def other(streams):
        Z = np.empty((len(t), 9))
        for ri in np.unique(rid):
            m = rid == ri
            Z[m] = when_other(streams[ri], t[m])
        return Z

    def models(Z):
        return {"M1": np.hstack([X, Z[:, :2]]), "M2": np.hstack([X, Z[:, :7]]), "M3": np.hstack([X, Z])}
    warm = {}
    L = when_scores(H, X, y, gid, days, dict(M0=X, **models(other([arr(r["other"]) for r in recs]))), warm)
    comp = dict(omnibus=("M3", "M0"), timing=("M2", "M1"), form=("M3", "M2"))
    per = {c: day_means(L[a] - L[b], days) for c, (a, b) in comp.items()}
    null = {c: [] for c in comp}
    go = {c: per[c].mean() >= NEED for c in comp}
    for _ in range(nnull):
        if go["omnibus"] or go["timing"]:
            N = when_scores(H, X, y, gid, days, models(other([shifted(r, rng) for r in recs])), warm)
            N["M0"] = L["M0"]
            for c in ("omnibus", "timing"):
                a, b = comp[c]
                null[c].append(day_means(N[a] - N[b], days).mean())
        if go["form"]:
            M = models(other([relabelled(r, rng) for r in recs]))
            N = when_scores(H, X, y, gid, days, dict(M3=M["M3"]), warm)
            null["form"].append(day_means(N["M3"] - L["M2"], days).mean())
    return {c: (per[c], verdict(per[c], big, null[c] or None), null[c]) for c in comp}, len(days), len(y)


def run_what(recs, big, nnull, rng, cuts=WHALE_CUTS):
    X, y, row, rid, p1 = what_own(recs, cuts)
    days = np.array([recs[i]["day"] for i in rid])

    def other(streams):
        S, Hd, P = np.empty((len(y), 2)), np.empty((len(y), 9)), np.empty((len(y), 10))
        for ri in np.unique(rid):
            m = rid == ri
            S[m], Hd[m], P[m] = what_other(streams[ri], row[m], p1[m], cuts)
        return S, Hd, P
    S, Hd, P = other([arr(r["other"]) for r in recs])
    warm = {}
    L = what_scores(y, days, dict(M0=X, M1=np.hstack([X, S]), M2=np.hstack([X, S, Hd]), P=np.hstack([X, S, P])), warm)
    per = day_means(L["M2"] - L["M1"], days)
    plac = day_means(L["P"] - L["M1"], days)
    null = []
    if per.mean() >= NEED:
        for _ in range(nnull):
            s, h, _ = other([shifted(r, rng) for r in recs])
            N = what_scores(y, days, dict(M1=np.hstack([X, s]), M2=np.hstack([X, s, h])), warm)
            null.append(day_means(N["M2"] - N["M1"], days).mean())
    v = verdict(per, big, null or None, per.mean() > plac.mean())
    return per, plac, v, null, np.bincount(y, minlength=6)


# ------------------------------------------------ people cut to whale size
def whale_shape(recs):
    """Eligible gaps per recording for each whale date, in recording order."""
    shape = {}
    for r in recs:
        n = len(eligible(r["own"]))
        if n:
            shape.setdefault(r["day"], []).append(n)
    return [shape[d] for d in sorted(shape)], sorted(shape).index(BIG)


def cut_person(days, person, sizes, rng, strangers=None):
    """Cut one person's consecutive runs into recordings holding `sizes`
    eligible gaps. `days` maps meeting -> {name: runs}. With `strangers`
    (the same mapping for another group) the other voices come from there."""
    ms = [m for m in sorted(days) if person in days[m]]
    order = [(m, days[m][person]) for m in ms]
    where = [(i, k) for i, (_, own) in enumerate(order) for k in range(len(own))]
    for _ in range(60):
        i, k = where[rng.integers(len(where))]
        recs, todo = [], list(sizes)
        while todo and i < len(order):
            m, own = order[i]
            j, got = k, 0
            while j + 1 < len(own) and got < todo[0]:
                j += 1
                got += 0 < own[j][0] - own[j - 1][1] <= LONG
            if got < todo[0]:
                i, k = i + 1, 0
                continue
            lo = own[k - 1][1] if k else 0.0
            hi = own[j + 1][0] if j + 1 < len(own) else own[j][1] + 1.0
            if strangers is None:
                src = [e for p, ev in days[m].items() if p != person for e in ev]
            else:
                sm = sorted(strangers)[i % len(strangers)]
                names = sorted(strangers[sm])
                src = [e for p in names[1:] for e in strangers[sm][p]]
            recs.append(finish(dict(day=None, own=own[k:j + 1], other=[e for e in src if lo <= e[0] < hi]), lo, hi))
            todo.pop(0)
            k = j + 1
            if k >= len(own):
                i, k = i + 1, 0
        if not todo:
            return recs
    return None


def human_sample(M, shape, rng, repeats=1, strange=False):
    """One made-up 'whale data set' of people: every date slot is a different
    group of participants. Returns None if a slot cannot be filled."""
    names = [g for g in sorted(M)]
    names = [names[i] for i in rng.permutation(len(names))]
    slots = [(d, s, c) for c in range(repeats) for d, s in enumerate(shape)]
    out, used = [], set()
    for d, sizes, c in sorted(slots, key=lambda x: -sum(x[1])):
        done = False
        for g in names:
            if g in used:
                continue
            folk = sorted({p for m in M[g].values() for p in m})
            folk = [p for p in folk if sum(len(eligible(m[p])) for m in M[g].values() if p in m) >= sum(sizes)]
            for p in [folk[i] for i in rng.permutation(len(folk))]:
                other = None
                if strange:
                    rest = [x for x in names if x != g]
                    other = M[rest[rng.integers(len(rest))]]
                recs = cut_person(M[g], p, sizes, rng, other)
                if recs:
                    for r in recs:
                        r["day"] = "%d-%02d" % (d, c)
                        r["who"] = (g, p)
                    out += recs
                    used.add(g)
                    done = True
                    break
            if done:
                break
        if not done:
            return None
    return out


def plant(recs, share, what, rng):
    """Write replies into a world that has none. what='when': a run starts
    0.4 s after the other voice's latest end in the gap. what='what': a run
    takes the size and acts of the latest run heard in the gap."""
    for r in recs:
        o = arr(r["other"])
        own = r["own"]
        for k in range(1, len(own)):
            pe, s = own[k - 1][1], own[k][0]
            c = o[(o[:, 1] > pe) & (o[:, 1] < s)] if len(o) else o
            if not len(c) or s - pe > LONG or rng.random() >= share:
                continue
            q = c[np.argmax(c[:, 1])]
            e = own[k]
            if what == "when":
                t = q[1] + 0.4
                if t < s:
                    own[k] = (t, t + e[1] - e[0]) + tuple(e[2:])
            else:
                own[k] = (e[0], e[1], int(q[2]), e[3], int(q[5]), int(q[5]))
    return recs


SIZE_CUTS = (2, 3, 4, 8, 18)          # sixths of run length in the three trial groups
TRIAL = ["ES2002", "IS1000", "TS3003"]
SCORED = (["ES20%02d" % i for i in range(3, 17)] + ["IS10%02d" % i for i in range(1, 10)]
          + ["TS30%02d" % i for i in range(4, 13)])


def one(recs, tests, nnull, rng, repeats=1, bigday=3):
    big = [bigday * repeats + c for c in range(repeats)]
    out = {}
    if "when" in tests:
        w, n, bins = run_when(recs, big, nnull, rng)
        out.update({"when " + c: (float(v[0].mean()), v[1], v[0].round(4).tolist()) for c, v in w.items()})
    for t, cuts in (("size", SIZE_CUTS), ("whale classes", WHALE_CUTS), ("act", "act")):
        if t in tests:
            per, plac, v, _, _ = run_what(recs, big, nnull, rng, cuts)
            out["what " + t] = (float(per.mean()), v, per.round(4).tolist(), float(plac.mean()))
    return out


def main():
    import argparse
    import json
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["whales", "planted", "people", "strangers"])
    ap.add_argument("--retag", required=True, help="S19A retagged table")
    ap.add_argument("--ami", help="unpacked AMI manual annotations 1.6.2")
    ap.add_argument("--tests", default="when,size,whale classes,act")
    ap.add_argument("--draws", type=int, default=100)
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--shifts", type=int, default=39)
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--pause", type=float, default=0.5)
    ap.add_argument("--share", type=float, default=0.3)
    ap.add_argument("--plant", default="when", choices=["when", "what"])
    ap.add_argument("--no-near", action="store_true",
                    help="drop other runs that start within 0.5 s of an own start")
    a = ap.parse_args()
    whales = whale_recordings(a.retag)
    shape, big = whale_shape(whales)
    if a.job == "whales":
        rng = np.random.default_rng(1)
        for k, v in one(whales, ["when", "whale classes"], a.shifts, rng, 1, big).items():
            print(k, "%+.4f" % v[0], v[1], v[2])
        return
    M = meetings(a.ami, SCORED, a.pause)
    for i in range(a.first, a.first + a.draws):
        rng = np.random.default_rng([2026, 12, 22, a.repeats, i])
        recs = human_sample(M, shape, rng, a.repeats, a.job != "people")
        if recs is None:
            print(json.dumps(dict(draw=i, empty=True)), flush=True)
            continue
        if a.job == "planted":
            recs = plant(recs, a.share, a.plant, rng)
        if a.no_near:
            for r in recs:
                st = np.array([e[0] for e in r["own"]])
                r["other"] = [e for e in r["other"] if np.abs(st - e[0]).min() >= 0.5]
        out = one(recs, a.tests.split(","), a.shifts, rng, a.repeats, big)
        print(json.dumps(dict(draw=i, who=sorted({"/".join(r["who"]) for r in recs}), **out)), flush=True)


if __name__ == "__main__":
    main()
