"""Would T-1079's test of alike moves after alike codas notice people? The rules are in plan.md.

  score.py ZIP --count              what is in the layers and what qualifies, nothing compared
  score.py ZIP --gate               strangers as they are and with planted answers
  score.py ZIP --score              people and strangers
  score.py ZIP --more               the variants that never decide
  score.py --self-check             needs no data

ZIP is ami_public_manual_1.6.2.zip.
"""
import argparse
import collections
import hashlib
import multiprocessing as mp
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "same-call"))
import same_call as whale  # noqa: E402

SHA = "b56e5babb2496b8795deeeda7e71178d7fbc9963f94276cf2a3f4b56ebbc9f9d"
ACTS = {1: 0, 2: 1, 3: 1, 4: 2, 9: 3, 12: 3, 14: 3, 15: 3, 16: 3, 6: 4, 7: 4, 5: 5, 8: 5, 11: 5, 13: 5}
NAME = "{http://nite.sourceforge.net/}id"
SPAN, JUST, DRAWS, SEED = 5.0, 3.0, 2000, 20261224
# calls and exchanges per date, by listener: one with three dates, one with two, the largest, eight others
THREE, TWO, BIG = [(108, 4), (225, 10), (251, 11)], [(40, 3), (29, 1)], (852, 16)
REST = [(54, 4), (20, 2), (74, 4), (115, 4), (87, 6), (37, 1), (154, 8), (25, 2)]
P = {}      # (meeting, person) -> dict(calls=array start, end, words, kind; layers=[intervals]*5; blind, lo, hi)


def timed(root):
    for e in root:
        if e.get("starttime") is not None and e.get("endtime") is not None:
            a, b = float(e.get("starttime")), float(e.get("endtime"))
            if b >= a:
                yield a, b, e.get("type") or ""


def runs(words, acts):
    """One person's words joined over pauses under 0.5 s: start, end, words, kind of the last word."""
    kind = {}
    for d in acts if acts is not None else ():
        k, span = 1, None
        for c in d:
            h = c.get("href", "")
            if c.tag.endswith("pointer") and "da-types" in h:
                k = ACTS[int(re.search(r"ami_da_(\d+)", h)[1])]
            elif c.tag.endswith("child"):
                ids = [int(x) for x in re.findall(r"\.[a-z]+(\d+)\)", h)]
                span = range(ids[0], ids[-1] + 1)
        kind.update(dict.fromkeys(span or (), k))
    said = []
    for w in words:
        if w.tag.endswith("w") and w.get("punc") != "true" and w.get("starttime") and w.get("endtime") and re.search(r"\w", w.text or ""):
            a, b = float(w.get("starttime")), float(w.get("endtime"))
            if b >= a:
                said.append((a, b, kind.get(int(re.search(r"(\d+)$", w.get(NAME))[1]), 1)))
    out = []
    for a, b, k in sorted(said):
        if out and a - out[-1][1] < .5:
            out[-1] = [out[-1][0], max(out[-1][1], b), out[-1][2] + 1, k]
        else:
            out.append([a, b, 1, k])
    return np.array(out, float).reshape(-1, 4)


def load(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != SHA:
        sys.exit("unexpected input")
    z = zipfile.ZipFile(path)
    names = [n for n in z.namelist() if n.endswith(".xml")]
    files = {}
    for n in names:
        folder, _, base = n.rpartition("/")
        part = base.split(".")
        if len(part) >= 4:
            files[folder.split("/")[-1], part[0], part[1]] = n

    def read(folder, m, w):
        n = files.get((folder, m, w))
        return None if n is None else ET.fromstring(z.read(n))
    heads = {m for f, m, w in files if f == "headGesture"}
    name = {(m.get("observation"), e.get("nxt_agent")): e.get("global_name")          # seats change hands between meetings
            for m in ET.fromstring(z.read("corpusResources/meetings.xml")) for e in m if e.tag.endswith("speaker")}
    for f, m, w in sorted(files):
        if f != "words" or m not in heads:
            continue
        q = {"calls": runs(read("words", m, w), read("dialogueActs", m, w)), "acts": (("dialogueActs", m, w) in files), "person": name[m, w]}
        head, move = (read(k, m, w) for k in ("headGesture", "movement"))
        h = list(timed(head)) if head is not None else []
        q["complete"] = bool(h) and move is not None
        if q["complete"]:
            body = list(timed(move))

            def pick(ok, events=h):
                return [(a, b) for a, b, k in events if ok(k)]
            q["layers"] = [pick(lambda k: k == "concord_signal"),
                           pick(lambda k: k not in ("concord_signal", "no_comm_head", "off_camera")),
                           pick(lambda k: k == "no_comm_head"),
                           pick(lambda k: k == "take_notes", body),
                           pick(lambda k: k not in ("take_notes", "sit", "off_camera"), body)]
            q["blind"] = pick(lambda k: k == "off_camera") + pick(lambda k: k == "off_camera", body)
            q["lo"], q["hi"] = (g(f(v[i] for v in e) for e in (h, body)) for g, f, i in ((max, min, 0), (min, max, 1)))
            q["types"] = [collections.Counter(k for _, _, k in v) for v in (h, body)]
        P[m, w] = q


def cover(events):
    """Seconds covered by the union of events up to any time."""
    merged = []
    for a, b in sorted(events):
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(b, merged[-1][1])
        else:
            merged.append([a, b])
    if not merged:
        return lambda t: np.zeros(np.shape(t))
    a, b = np.array(merged, float).T
    t, total = np.column_stack([a, b]).ravel(), np.repeat(np.cumsum(b - a), 2)
    total[::2] -= b - a
    return lambda x: np.interp(x, t, total)


def shares(layers, a, b):
    return np.column_stack([(f(b) - f(a)) / (b - a) for f in layers])


def usable(q, calls):
    a, b = calls[:, 0] - 15, calls[:, 1] + 5
    ok = (a >= q["lo"]) & (b <= q["hi"])
    for x, y in q["blind"]:
        ok &= ~((x < b) & (y > a))
    return ok


def silent(q, calls):
    own = cover([(a, b) for a, b in q["calls"][:, :2]])
    return own(calls[:, 1] + 5) - own(calls[:, 0]) <= 0


def heard(m, w):
    v = np.concatenate([q["calls"] for (n, o), q in P.items() if n == m and o != w])
    return v[np.argsort(v[:, 0], kind="stable")]


def place(n, sizes, rng):
    """Rows of consecutive calls for each exchange, spare calls spread at random between them."""
    if sum(sizes) > n:
        sizes = [int(s * n / sum(sizes)) for s in sizes]
    sizes = [s for s in sizes if s >= whale.LEAST]
    cuts = np.sort(rng.integers(0, n - sum(sizes) + 1, len(sizes)))
    return [np.arange(c + d, c + d + s) for c, d, s in zip(cuts, np.r_[0, np.cumsum(sizes)[:-1]], sizes)]


def split(total, parts):
    return [total // parts + (i < total % parts) for i in range(parts)]


def draw(rng, strangers=False):
    """One sample: for each date, the listener's record, the calls heard and the rows of each exchange."""
    groups = collections.defaultdict(lambda: collections.defaultdict(list))
    for (m, w), q in sorted(P.items()):
        if q["complete"]:
            groups[m[:-1]][q["person"]].append((m, w))
    free = sorted(groups)

    def person(need):
        ok = [g for g in free if any(len(v) >= need for v in groups[g].values())]
        if not ok:
            raise SystemExit(f"no group left with {need} meetings")
        g = ok[rng.integers(len(ok))]
        free.remove(g)
        w = [w for w, v in groups[g].items() if len(v) >= need]
        w = w[rng.integers(len(w))]
        return w, [groups[g][w][i] for i in rng.permutation(len(groups[g][w]))]
    jobs = []
    for need, dates in ((3, THREE), (2, TWO)):
        w, ms = person(need)
        jobs += [(w, [m], *d, "") for m, d in zip(ms, dates)]
    w, ms = person(1)
    jobs.append((w, sorted(ms), *BIG, whale.LARGEST))
    for d in REST:
        w, ms = person(1)
        jobs.append((w, ms[:1], *d, ""))
    donors = [k for k in sorted({m for m, _ in P}) if k[:-1] in free]
    out = []
    for j, (who, ms, total, parts, date) in enumerate(jobs):
        views = []
        for m, w in ms:
            q = P[m, w]
            if strangers:
                d = donors[rng.integers(len(donors))]
                v = heard(d, sorted(o for n, o in P if n == d)[rng.integers(4)])
            else:
                v = heard(m, w)
            views.append((q, v, np.flatnonzero(usable(q, v))))
        n = np.array([len(v[2]) for v in views])
        want = parts * n / max(n.sum(), 1)
        number = np.floor(want).astype(int)
        number[np.argsort(number - want, kind="stable")[:parts - number.sum()]] += 1
        sizes, at = split(total, parts), 0
        for (q, v, k), c in zip(views, number):
            out.append({"who": who, "date": date or f"d{j:02}", "q": q, "heard": v,
                        "rows": [k[r] for r in place(len(k), sizes[at:at + c], rng)] if c else []})
            at += c
    return out


def plant(sample, how, rng):
    kinds = rng.choice(6, 3, replace=False)
    middle = np.median(np.concatenate([d["heard"][np.concatenate(d["rows"])][:, 1] - d["heard"][np.concatenate(d["rows"])][:, 0]
                                       for d in sample if d["rows"]]))
    for d in sample:
        v = d["heard"]
        hit = np.isin(v[:, 3], kinds) if how == "kind" else v[:, 1] - v[:, 0] < middle
        end = v[hit & (rng.random(len(v)) < .3), 1]
        layers = list(d["q"]["layers"])
        layers[0] = layers[0] + [(e + .5, e + 2) for e in end]
        d["q"] = {**d["q"], "layers": layers}


def view(d, rows, at, first):
    q, end = d["q"], [np.sort(v[:, 1]) for v in (d["q"]["calls"], d["heard"])]
    layers = [cover(e) for e in q["layers"]]
    now, near, far = shares(layers, at - JUST, at), shares(layers, at - SPAN, at), shares(layers, at - 2 * SPAN, at - SPAN)
    count = [np.log1p(np.searchsorted(e, at) - np.searchsorted(e, at - 60)) for e in end]
    return (shares(layers, at, at + SPAN) - now,
            np.column_stack([now, near, far, *count, np.log1p(np.maximum(at - first, 0)), np.log1p(np.maximum(at, 0))]))


def table(sample, merge=False, quiet=False, start=False):
    """Codas in the form same_call.py expects, with outcome and past after and before each call."""
    part, ex = collections.defaultdict(list), 0
    for d in sample:
        if merge:
            a = d["q"]["layers"]
            d = {**d, "q": {**d["q"], "layers": [a[0] + a[1]] * 3 + a[3:]}}
        for r in d["rows"]:
            v = d["heard"][r]
            m = silent(d["q"], v) if quiet else np.ones(len(r), bool)
            if m.sum() < whale.LEAST:
                continue
            first, v, r = v[0, 0], v[m], r[m]
            for name, at in (("after", v[:, 0] if start else v[:, 1]), ("before", v[:, 0] - SPAN)):
                y, x = view(d, r, at, first)
                part[name + "y"].append(y)
                part[name + "x"].append(x)
            part["call"].append(v)
            part["date"].append([d["date"]] * len(r))
            part["who"].append([d["who"]] * len(r))
            part["ex"].append([ex] * len(r))
            ex += 1
    return {k: np.concatenate(v) for k, v in part.items()}


def roots(c):
    """same_call.pairs without building the table of all pairs: likeness = F F', by pivoted Cholesky to 1e-10,
    centred by exchange and weighted by listener."""
    x = c.gaps
    left, cols = np.ones(len(x)), []
    while left.max() > 1e-10:
        i = int(left.argmax())
        k = np.exp(-((x - x[i]) ** 2).sum(1) / (2 * whale.SCALE ** 2))
        for f in cols:
            k = k - f * f[i]
        cols.append(k / np.sqrt(left[i]))
        left = np.maximum(left - cols[-1] ** 2, 0)
    group = np.unique(c.whale, return_inverse=True)[1]
    return whale.centred(np.column_stack(cols), c.exchange) / np.sqrt(np.bincount(group)[group])[:, None], group


def products(k, e, idx):
    """same_call.align for such roots: all pairs minus the pairs inside one listener."""
    f, group = k
    out = np.zeros((idx.shape[1], e.shape[1]))
    whole = 0
    for g in range(group.max() + 1):
        m = group == g
        v = np.tensordot(f[m].T, e[idx[m]], 1)
        whole, out = whole + v, out - (v ** 2).sum(0)
    return out + (whole ** 2).sum(0)


SLOW = whale.pairs, whale.align
whale.pairs, whale.align = roots, products


def left_over(y, x, who):
    """same_call.surprise without the numbers that never vary among the listeners the forecast is fitted on.
    Their spread is zero, and dividing by it would turn rounding noise into a forecast."""
    out, names = np.zeros_like(y), np.unique(who)
    use = np.array([x[who != q].std(0) > 1e-9 for q in names])
    for kept in np.unique(use, axis=0):                  # listeners who keep the same numbers are fitted in one call
        me = np.isin(who, names[(use == kept).all(1)])
        out[me] = whale.surprise(y, x[:, kept], who)[me]
    return out


def judge(t, how, rng, scale=.25):
    call = t["call"]
    if how == "kind":
        marks, whale.SCALE = 100 * np.eye(6)[call[:, 3].astype(int)], .1
    else:
        marks, whale.SCALE = np.log(np.column_stack([np.maximum(call[:, 1] - call[:, 0], .05), call[:, 2]])), scale
    c = whale.Codas(t["date"], t["who"], t["ex"], marks, call[:, 0], call[:, 3])
    e = [left_over(t[v + "y"], t[v + "x"], c.whale) for v in ("after", "before")]
    rest = t["date"] != whale.LARGEST
    flat = [min(len({w for w in np.unique(t["who"][m]) if np.ptp(t[v + "y"][m & (t["who"] == w), i]) > 0})
                for v in ("after", "before") for m in (rest, rest | True)) < 2 for i in range(5)]
    for v in e:                                      # seen in fewer than two listeners, it has no pairs
        v[:, flat] = v[:, [2]]
    r = whale.rule(*e, c, DRAWS, rng)
    assert np.isfinite(np.concatenate([r["z"], r["z before"], r["rest"]["z"], r["rest"]["z before"]])).all(), "a measure never occurs"
    return r


def one(job):
    s, what, how, options = job
    use = {"people": 0, "strangers": 1, "planted": 2, "unplanted": 3}[what]
    rng = np.random.default_rng([SEED, s, use])
    sample = draw(rng, what != "people")
    if what == "planted":
        plant(sample, how, rng)
    judged = {k: options[k] for k in ("scale",) if k in options}
    t = table(sample, **{k: v for k, v in options.items() if k not in judged})
    r = judge(t, how, np.random.default_rng([SEED, s, use, 9]), **judged)
    top = int(np.argmax(r["z"]))
    return s, len(t["call"]), t["ex"].max() + 1, r["p"], r["p excess"][top], r["rest"]["p each"][top], top, *map(bool, r["holds"])


def sweep(pool, samples, what, how, **options):
    rows = pool.map(one, [(s, what, how, options) for s in range(samples)], chunksize=1)
    a = np.array(rows, float)
    ok = a[:, 7:]
    print(f"{what:10}{how:5}{str(options or ''):18} yes {ok.all(1).sum():3} of {samples}  steps {' '.join(f'{v:3.0f}' for v in ok.sum(0))}"
          f"  p>.05 {(a[:, 3] > .05).sum():3}  calls {a[:, 1].mean():6.0f}  exchanges {a[:, 2].mean():4.1f}"
          f"  largest measure {np.bincount(a[:, 6].astype(int), minlength=5)}", flush=True)
    return rows


def count():
    done = {k: q for k, q in P.items() if q["complete"]}
    print(f"{len({m for m, _ in P})} meetings with head gestures, {len(P)} people-meetings, {len(done)} with all layers,",
          f"{len({m[:-1] for m, _ in done})} groups; dialogue acts for {sum(q['acts'] for q in P.values())}")
    for i, name in enumerate(("head", "movement")):
        print(name, dict(sum((q["types"][i] for q in done.values()), collections.Counter())))
    n = [usable(q, heard(m, w)).sum() for (m, w), q in done.items()]
    reach = [sum(len(r) for d in draw(np.random.default_rng([SEED, s, 0])) for r in d["rows"]) / 2071 for s in range(100)]
    print(f"share of 2,071 calls reached by a sample: mean {np.mean(reach):.2f}, {min(reach):.2f} to {max(reach):.2f}")
    print("usable calls per listener and meeting: median", np.median(n), "least", min(n), "most", max(n))
    kinds = np.bincount(np.concatenate([q["calls"][:, 3] for q in P.values()]).astype(int), minlength=6)
    print("calls by kind", kinds)


def self_check():
    f = cover([(1, 2), (1.5, 3), (5, 6)])
    assert np.allclose(f(np.array([0, 1.5, 2.5, 4, 5.5, 9])), [0, .5, 1.5, 2, 2.5, 3])
    assert split(852, 16) == [54] * 4 + [53] * 12
    rng = np.random.default_rng(0)
    for n in (400, 90, 30):
        r = place(n, [20, 20, 20], rng)
        flat = np.concatenate(r)
        assert (np.diff(flat) > 0).all() and flat[-1] < n
    assert sum(a for a, _ in THREE + TWO + [BIG] + REST) == 2071 and sum(b for _, b in THREE + TWO + [BIG] + REST) == 76
    # people without any answer, then with one kind of remark followed by a nod
    for g in range(15):
        for m in "abc":
            for w in "ABCD":
                a = np.cumsum(rng.exponential(9, 260)) + 20
                v = np.column_stack([a, a + rng.uniform(.3, 3, 260), rng.integers(1, 9, 260), rng.integers(0, 6, 260)])
                layers = [[(x, x + 1) for x in np.sort(rng.uniform(0, 2500, 120))] for _ in range(5)]
                P[f"G{g:02}{m}", w] = {"calls": v, "acts": True, "complete": True, "layers": layers, "blind": [(300, 310)], "lo": 0, "hi": 2500, "person": f"G{g:02}{w}"}
    t = table(draw(np.random.default_rng(1)))
    for how in ("kind", "form"):
        new = judge(t, how, np.random.default_rng(2))
        whale.pairs, whale.align = SLOW
        old = judge(t, how, np.random.default_rng(2))
        whale.pairs, whale.align = roots, products
        assert np.allclose(new["z"], old["z"], atol=1e-5) and new["p"] == old["p"] and new["holds"] == old["holds"]
    print("self-check", one((0, "planted", "kind", {})), one((0, "unplanted", "kind", {})))


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("zip", nargs="?")
    for k in ("count", "gate", "score", "more", "self-check"):
        a.add_argument("--" + k, action="store_true")
    a.add_argument("--only", choices=["kind", "form"])
    a.add_argument("--procs", type=int, default=4)
    a = a.parse_args()
    if a.self_check:
        self_check()
        sys.exit()
    load(a.zip)
    if a.count:
        count()
    with mp.get_context("fork").Pool(a.procs) as pool:
        for how in [a.only] if a.only else ["kind", "form"]:
            if a.gate:
                sweep(pool, 40, "unplanted", how)
                sweep(pool, 40, "planted", how)
            if a.score:
                sweep(pool, 100, "people", how)
                sweep(pool, 100, "strangers", how)
            if a.more:
                for o in ({"merge": True}, {"quiet": True}, {"start": True}):
                    sweep(pool, 100, "people", how, **o)
                    sweep(pool, 100, "strangers", how, **o)
                for o in ({"scale": .1}, {"scale": .5}) if how == "form" else ():
                    sweep(pool, 100, "people", how, **o)
