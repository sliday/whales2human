"""Caller-dive held test. Scorer for experiments/caller-dive-plan.md.

At every eligible wearer coda deeper than 10 m: does the W02 fast opening
(first to fifth click < 0.5 s) add log-likelihood for "still away from <=10 m
1,200 s after the fifth click" beyond a movement rival? Fit on development
dates, scored once on the held-out dates.

    python3 -I experiments/caller_dive.py RETAG.csv S06_DIR [EXTRA_SHA256_LIST] --dev
    python3 -I experiments/caller_dive.py RETAG.csv S06_DIR [EXTRA_SHA256_LIST] --held

--dev  runs development leave-one-date-out only (no held-out outcome read).
--held fits on all development codas and scores the held-out tags.
Prints S19A line numbers (header = line 1) and derived values only.
"""
import csv
import hashlib
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter
from scipy.optimize import minimize

HERE = Path(os.path.dirname(os.path.abspath(__file__)))
RETAG_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV_TAGS = ["sw106a", "sw106b", "sw114b", "sw119a", "sw119b", "sw061b", "sw078a",
            "sw078b", "sw078c", "sw085a", "sw090a", "sw090b"]
HELD_TAGS = ["sw091a", "sw091b", "sw097a", "sw100a", "sw100b", "sw103a", "sw115b",
             "sw133a", "sw134a"]
DEV_FLAGS = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
             "sw106a": 30655, "sw106b": 32175, "sw114b": 23390,
             "sw119a": 33470, "sw119b": 31620}  # copied from dive.py
YEAR = {"106": 14, "114": 14, "119": 14, "103": 16, "115": 16, "133": 16, "134": 16}
MONTH = {"מרץ": 3, "אפר": 4, "אפר׳": 4, "אפריל": 4, "מאי": 5}
HORIZON, COVER = 1200, 1205
RIVAL = ["depth", "vz", "pitch", "hspeed", "log_elapsed", "maxdepth"]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def known_hashes(extra):
    known = {}
    lists = [HERE / "inputs.sha256"] + ([Path(extra)] if extra else [])
    for lst in lists:
        for line in lst.read_text().splitlines():
            parts = line.split()
            if len(parts) == 2:
                known[Path(parts[1]).name] = parts[0]
    return known


def parse_date(s):
    d, m, y = s.split("-")
    m = MONTH.get(m, m)
    return f"{y}-{int(m):02d}-{int(d):02d}"


def load_rows(path):
    if sha(path) != RETAG_SHA:
        raise SystemExit("retag checksum mismatch")
    rows = defaultdict(list)
    meta = {}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for line, r in enumerate(csv.DictReader(fh), start=2):
            tag = r["Tag"]
            n = int(float(r["nClicks"]))
            ici = [float(r[f"ICI{k}"]) for k in range(1, min(n, 41))]
            t = float(r["TsTo"])
            foc = r["Focal"]
            wearer = foc not in ("", "nan", "NaN") and float(foc) == 1
            rows[tag].append({"line": line, "tag": tag, "t": t, "n": n, "ici": ici,
                              "wearer": wearer,
                              "clicks": t + np.concatenate([[0.0], np.cumsum(ici)])})
            m = meta.setdefault(tag, [None, None])
            if m[0] is None and r["Date"]:
                m[0] = parse_date(r["Date"])
            if m[1] is None and r["TagOnTime"] and ":" in r["TagOnTime"]:
                hh, mm, ss = (int(float(x)) for x in r["TagOnTime"].split(":"))
                m[1] = hh * 3600 + mm * 60 + ss
    for v in rows.values():
        v.sort(key=lambda c: (c["t"], c["line"]))
    return rows, meta


def load_tag(tagdir, tag, known):
    cands = sorted(Path(tagdir).glob(f"sw{YEAR.get(tag[2:5], 15)}_{tag[2:]}prh*.mat"))
    if len(cands) != 1:
        raise SystemExit(f"{tag}: expected one prh file, found {cands}")
    f = cands[0]
    if known.get(f.name) != sha(f):
        raise SystemExit(f"{f.name}: checksum not verified")
    d = loadmat(f, squeeze_me=True, variable_names=["p", "pitch", "fs"])
    fs = float(d["fs"])
    raw = np.asarray(d["p"], float).copy()
    pitch = np.asarray(d["pitch"], float)
    raw[raw > 2500] = np.nan  # impossible readings (sw134a spike)
    if tag in DEV_FLAGS:
        raw = raw[:round(fs * (DEV_FLAGS[tag] - 30))]
    raw[0] = raw[1]
    good = np.isfinite(raw)
    filled = np.interp(np.arange(len(raw)), np.flatnonzero(good), raw[good])
    w = 2 * round(0.25 * fs) + 1
    depth = np.roll(median_filter(filled, w, mode="nearest"), w // 2)
    depth[:w - 1] = np.nan
    depth[~good] = np.nan
    end = len(depth)
    if tag not in DEV_FLAGS:
        deep = np.flatnonzero(np.nan_to_num(depth, nan=0.0) > 10)
        end = min(end, int(deep[-1]) + round(60 * fs) + 1) if len(deep) else 0
    near = np.nan_to_num(depth[:end], nan=99.0) <= 10
    L5 = round(5 * fs)
    vis = np.convolve(near.astype(int), np.ones(L5, int), "valid") == L5
    return {"fs": fs, "depth": depth, "pitch": pitch[:len(depth)], "end": end,
            "near": near, "vstart": np.flatnonzero(vis), "file": f.name}


def conflicts(rows):
    bad = set()
    for c in rows:
        if not c["wearer"]:
            continue
        for o in rows:
            if o is c or abs(o["t"] - c["t"]) > 30:
                continue
            if np.min(np.abs(c["clicks"][:, None] - o["clicks"][None, :])) <= 0.001:
                bad.add(c["line"])
                break
    return bad


def cross_duplicates(rows, meta, tags):
    bad = set()
    for x in tags:
        for y in tags:
            if x >= y or meta[x][0] != meta[y][0]:
                continue
            if meta[x][1] is None or meta[y][1] is None:
                raise SystemExit(f"no tag-on time for the same-date pair {x}/{y}")
            off = meta[y][1] - meta[x][1]  # clock of y minus clock of x
            for a in rows[x]:
                if not a["wearer"]:
                    continue
                for b in rows[y]:
                    if not b["wearer"] or b["n"] != a["n"]:
                        continue
                    if abs((b["t"] + off) - a["t"]) > 300:
                        continue
                    if all(abs(p - q) <= 0.003 for p, q in zip(a["ici"][:4], b["ici"][:4])):
                        bad.add(a["line"])
                        bad.add(b["line"])
    return bad


def events(tag, rows, rec, excluded, log):
    fs, depth, pitch, end, near, vstart = (rec[k] for k in
                                           ("fs", "depth", "pitch", "end", "near", "vstart"))
    out = []
    for c in rows:
        if not c["wearer"] or c["n"] < 5:
            continue
        span = sum(c["ici"][:4])
        fifth = math.floor(fs * (c["t"] + span))
        if fifth >= end or not np.isfinite(depth[fifth]) or depth[fifth] <= 10:
            continue
        log["eligible (>=5 clicks, fifth click deeper than 10 m, in window)"] += 1
        if c["line"] in excluded:
            log["excluded: conflict or cross-tag double credit"] += 1
            continue
        if fifth + round(COVER * fs) > end:
            log["excluded: under 1205 s coverage"] += 1
            continue
        i0, i6, i1 = round(c["t"] * fs), round((c["t"] - 6) * fs), round((c["t"] - 1) * fs)
        if i6 < 0 or not (np.isfinite(depth[i6]) and np.isfinite(depth[i1]) and np.isfinite(depth[i0])):
            log["excluded: no depth 6 s before"] += 1
            continue
        vz = (depth[i1] - depth[i6]) / 5
        th = float(np.nanmean(pitch[i6:i1 + 1]))
        h = min(4.0, abs(vz) * abs(math.cos(th)) / max(abs(math.sin(th)), math.sin(math.radians(20))))
        before = np.flatnonzero(near[:i0 + 1])
        last = int(before[-1]) if len(before) else 0
        elapsed = (i0 - last) / fs
        maxdepth = float(np.nanmax(depth[last:i0 + 1]))
        exc = int(np.searchsorted(vstart, fifth))
        lo = vstart[exc - 1] / fs if exc > 0 else 0.0
        hi = vstart[exc] / fs if exc < len(vstart) else end / fs
        ahead = vstart[(vstart >= fifth) & (vstart < fifth + round(HORIZON * fs))]
        out.append({"tag": tag, "line": c["line"], "span": span, "fast": int(span < 0.5),
                    "depth": float(depth[i0]), "vz": vz, "pitch": th, "hspeed": h,
                    "log_elapsed": math.log1p(elapsed), "maxdepth": maxdepth,
                    "away": int(len(ahead) == 0), "exc": (tag, exc), "span_lo": lo, "span_hi": hi})
    return out


def design(ev, cols, mu=None, sd=None, w=None):
    X = np.array([[e[k] for k in cols] for e in ev], float)
    if mu is None:
        mu = np.average(X, axis=0, weights=w)
        sd = np.sqrt(np.average((X - mu) ** 2, axis=0, weights=w))
        sd[sd == 0] = 1.0
    return np.column_stack([np.ones(len(ev)), (X - mu) / sd]), mu, sd


def exc_weights(ev):
    cnt = defaultdict(int)
    for e in ev:
        cnt[e["exc"]] += 1
    return np.array([1.0 / cnt[e["exc"]] for e in ev])


def fit(ev, cols, lam=1.0):
    w = exc_weights(ev)
    X, mu, sd = design(ev, cols, w=w)
    y = np.array([e["away"] for e in ev], float)

    def f(b):
        z = X @ b
        ll = np.sum(w * (np.logaddexp(0, z) - y * z))
        return ll + 0.5 * lam * np.sum(b[1:] ** 2)

    def g(b):
        p = 1 / (1 + np.exp(-(X @ b)))
        gr = X.T @ (w * (p - y))
        gr[1:] += lam * b[1:]
        return gr

    b = minimize(f, np.zeros(X.shape[1]), jac=g, method="L-BFGS-B").x
    return {"b": b, "mu": mu, "sd": sd, "cols": cols}


def loss(model, ev):
    X, _, _ = design(ev, model["cols"], model["mu"], model["sd"])
    z = X @ model["b"]
    y = np.array([e["away"] for e in ev], float)
    return np.logaddexp(0, z) - y * z


def exc_mean(ev, values):
    acc = defaultdict(list)
    for e, v in zip(ev, values):
        acc[e["exc"]].append(v)
    return {k: float(np.mean(v)) for k, v in acc.items()}


def clusters(ev, meta):
    """Merge same-date excursions whose spans overlap on the common clock
    (TagOnTime + file seconds)."""
    spans = {}
    for e in ev:
        on = meta[e["tag"]][1] or 0  # single-tag dates may lack a tag-on time
        spans[e["exc"]] = (meta[e["tag"]][0], on + e["span_lo"], on + e["span_hi"])
    keys = list(spans)
    parent = {k: k for k in keys}

    def find(k):
        while parent[k] != k:
            k = parent[k]
        return k
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            da, la, ha = spans[a]
            db, lb, hb = spans[b]
            if da == db and a[0] != b[0] and la < hb and lb < ha:
                parent[find(a)] = find(b)
    return {k: find(k) for k in keys}


def score(rival, full, ev, meta, label, boot=True):
    lr, lf = loss(rival, ev), loss(full, ev)
    er, ef = exc_mean(ev, lr), exc_mean(ev, lf)
    excs = sorted(er)
    gain = float(np.mean([er[k] - ef[k] for k in excs]))
    dates = sorted({meta[k[0]][0] for k in excs})
    print(f"\n{label}: {len(ev)} codas, {len(excs)} excursions, {len(dates)} dates, "
          f"away {sum(e['away'] for e in ev)}, fast {sum(e['fast'] for e in ev)}")
    print(f"  excursion-weighted log loss: rival {np.mean([er[k] for k in excs]):.5f}  "
          f"full {np.mean([ef[k] for k in excs]):.5f}  gain {gain:+.5f}")
    per = {}
    for d in dates:
        ks = [k for k in excs if meta[k[0]][0] == d]
        per[d] = float(np.mean([er[k] - ef[k] for k in ks]))
        nc = sum(1 for e in ev if meta[e["tag"]][0] == d)
        print(f"    {d}: {len(ks)} excursions, {nc} codas, gain {per[d]:+.5f}")
    lo = hi = math.nan
    if boot:
        cl = clusters(ev, meta)
        groups = defaultdict(list)
        for k in excs:
            groups[cl[k]].append(er[k] - ef[k])
        gl = list(groups.values())
        rng = np.random.default_rng(0)
        reps = []
        for _ in range(2000):
            pick = rng.integers(0, len(gl), len(gl))
            vals = [v for i in pick for v in gl[i]]
            reps.append(np.mean(vals))
        lo, hi = np.percentile(reps, [2.5, 97.5])
        print(f"  clusters {len(gl)}; bootstrap 95% interval {lo:+.5f} .. {hi:+.5f}")
    return gain, per, lo, len(excs), len(dates)


def show_model(m, label):
    print(f"  {label} coefficients (standardized): " +
          ", ".join(f"{c} {b:+.3f}" for c, b in zip(["intercept"] + m["cols"], m["b"])))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    mode = [a for a in sys.argv[1:] if a.startswith("--")]
    retag, tagdir = args[0], args[1]
    known = known_hashes(args[2] if len(args) > 2 else None)
    rows, meta = load_rows(retag)
    tags = DEV_TAGS + HELD_TAGS
    # Post hoc after review: --no-exclusions skips both exclusion rules (sensitivity).
    noex = "--no-exclusions" in mode
    excluded = set() if noex else cross_duplicates(rows, meta, tags)
    log = defaultdict(int)
    ev = {}
    for tag in tags:
        rec = load_tag(tagdir, tag, known)
        ex = excluded if noex else excluded | conflicts(rows[tag])
        tlog = defaultdict(int)
        ev[tag] = events(tag, rows[tag], rec, ex, tlog)
        for k, v in tlog.items():
            log[k] += v
        print(f"{meta[tag][0]} {tag} {rec['file']} fs={rec['fs']:g} window {rec['end'] / rec['fs']:.0f} s "
              f"wearer rows {sum(c['wearer'] for c in rows[tag])} scored codas {len(ev[tag])}"
              f" | eligible {tlog['eligible (>=5 clicks, fifth click deeper than 10 m, in window)']}, excluded "
              f"{tlog['excluded: conflict or cross-tag double credit']}")  # per-tag funnel: post hoc
    print("funnel (all tags): " + "; ".join(f"{k} {v}" for k, v in log.items() if v))
    dev = [e for t in DEV_TAGS for e in ev[t]]
    rival = fit(dev, RIVAL)
    full = fit(dev, RIVAL + ["fast"])
    show_model(rival, "rival")
    show_model(full, "full")
    if "--dev" in mode:
        print("\nDEVELOPMENT leave-one-date-out (not deciding)")
        gains = []
        for d in sorted({meta[e['tag']][0] for e in dev}):
            tr = [e for e in dev if meta[e["tag"]][0] != d]
            te = [e for e in dev if meta[e["tag"]][0] == d]
            r, f = fit(tr, RIVAL), fit(tr, RIVAL + ["fast"])
            er, ef = exc_mean(te, loss(r, te)), exc_mean(te, loss(f, te))
            g = float(np.mean([er[k] - ef[k] for k in er]))
            gains.append(g)
            print(f"  {d}: {len(te)} codas, {len(er)} excursions, gain {g:+.5f}, fast coef {f['b'][-1]:+.3f}")
        print(f"  mean of date gains {np.mean(gains):+.5f}; positive {sum(g > 0 for g in gains)}/{len(gains)}")
        return
    held = [e for t in HELD_TAGS for e in ev[t]]
    gain, per, lo, nexc, ndates = score(rival, full, held, meta, "HELD-OUT (primary)")
    c1, c2, c3 = full["b"][-1] > 0, gain > 0, lo > 0
    c4 = sum(v > 0 for v in per.values()) > len(per) / 2
    print(f"  criteria: coef>0 {c1}, gain>0 {c2}, lower bound>0 {c3}, majority of dates {c4}")
    if ndates < 3 or nexc < 10:
        v = "INCONCLUSIVE (too few held-out dates or excursions)"
    elif c1 and c2 and c3 and c4:
        v = "HELD"
    elif not c2:
        v = "FAILED"
    else:
        v = "INCONCLUSIVE"
    print(f"  VERDICT: {v}")
    # Post hoc after review: leave one held-out date out, and the rival's ceiling.
    lr0, lf0 = exc_mean(held, loss(rival, held)), exc_mean(held, loss(full, held))
    for d in sorted(per):
        ks = [k for k in lr0 if meta[k[0]][0] != d]
        print(f"  post hoc, without {d}: gain {np.mean([lr0[k] - lf0[k] for k in ks]):+.5f} "
              f"({len(ks)} excursions)")
    print(f"  post hoc: largest possible gain (rival loss) {np.mean(list(lr0.values())):.5f}")
    nd = [e for e in held if e["vz"] < 0.9]
    if nd:
        score(rival, full, nd, meta, "held-out, codas not descending at >= 0.9 m/s (not deciding)")
    no41 = [e for e in held if meta[e["tag"]][0] != "2015-04-01"]
    if no41:
        score(rival, full, no41, meta, "held-out without 2015-04-01 (not deciding)")
    lr, lf = loss(rival, held), loss(full, held)
    order = np.argsort(lr - lf)
    print("\nlargest held-out costs of the cue (line tag depth vz span fast away rival_loss full_loss):")
    for i in order[:6]:
        e = held[i]
        print(f"  {e['line']} {e['tag']} {e['depth']:.0f} {e['vz']:+.2f} {e['span']:.3f} {e['fast']} {e['away']} "
              f"{lr[i]:.3f} {lf[i]:.3f}")
    print("largest held-out gains from the cue:")
    for i in order[::-1][:6]:
        e = held[i]
        print(f"  {e['line']} {e['tag']} {e['depth']:.0f} {e['vz']:+.2f} {e['span']:.3f} {e['fast']} {e['away']} "
              f"{lr[i]:.3f} {lf[i]:.3f}")
    tab = defaultdict(int)
    for e in held:
        tab[(e["fast"], e["away"])] += 1
    print(f"held-out codas fast&away {tab[(1, 1)]}, fast&back {tab[(1, 0)]}, "
          f"slower&away {tab[(0, 1)]}, slower&back {tab[(0, 0)]}")
    # Post hoc (added after the held-out result): movement of the slower openings.
    sa = [e for e in held if not e["fast"] and e["away"]]
    sb = [e for e in held if not e["fast"] and not e["away"]]
    print(f"post hoc: slower&away descending >=0.5 m/s {sum(e['vz'] >= 0.5 for e in sa)}/{len(sa)}, "
          f"median vz {np.median([e['vz'] for e in sa]):+.2f}; slower&back descending >=0.5 m/s "
          f"{sum(e['vz'] >= 0.5 for e in sb)}/{len(sb)}, median vz {np.median([e['vz'] for e in sb]):+.2f}")


if __name__ == "__main__":
    main()
