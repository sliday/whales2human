"""Unanswered own coda -> listener's heading change, on clock-aligned two-tag pairs.

Plan: experiments/unanswered-turn/plan.md (committed before any outcome was computed).

Usage (from the repository root):
  python3 -I experiments/unanswered_turn.py RETAG_CSV S06_DIR [--quick]

RETAG_CSV is S19A dswp-2014-2016-retagged-maor-2025.csv, S06_DIR holds the prh10 files.
Both are checked against experiments/inputs.sha256.
"""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
PAIRS = [("sw14_119a", "sw14_119b", -1870.161, "2014-04-29"),
         ("sw15_078a", "sw15_078c", -2466.838, "2015-03-19"),
         ("sw15_090a", "sw15_090b", -1449.715, "2015-03-31"),
         ("sw15_091a", "sw15_091b", -2000.202, "2015-04-01")]
FS = 10
SEED = 20261222


def check_hash(path):
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    listed = (HERE / "inputs.sha256").read_text().split()
    assert digest in listed, f"hash of {path} not in inputs.sha256"
    return digest


# ---------------------------------------------------------------- inputs
def load_codas(path, tags):
    rows = defaultdict(list)
    tagon = {}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            tag = tags.get(r["Tag"])  # S19A writes sw119a; prh files are sw14_119a
            if tag is None:
                continue
            n = int(float(r["nClicks"]))
            ici = [float(r[f"ICI{k}"]) for k in range(1, n)]
            if n < 2 or min(ici) <= 0:
                continue
            start = float(r["TsTo"])
            rows[tag].append(dict(start=start, end=start + sum(ici), ici=ici,
                                  focal=r["Focal"] == "1.0", rec=r["REC"]))
            tagon.setdefault(tag, r["TagOnTime"])
    for tag in rows:
        rows[tag].sort(key=lambda c: c["start"])
        recs = defaultdict(list)
        for i, c in enumerate(rows[tag]):
            recs[c["rec"]].append(i)
        for idx in recs.values():
            rows[tag][idx[-1]]["last_in_rec"] = True
    return rows, tagon


def same_call(c, d, tol=0.002):
    return len(c["ici"]) == len(d["ici"]) and max(abs(x - y) for x, y in zip(c["ici"], d["ici"])) <= tol


def estimate_offset(ca, cb, published):
    diffs = []
    for c in ca:
        if len(c["ici"]) < 3:
            continue
        for d in cb:
            if same_call(c, d):
                diffs.append(d["start"] - c["start"])
    diffs = np.array(diffs)
    bins = np.round(diffs)
    vals, counts = np.unique(bins, return_counts=True)
    mode = vals[np.argmax(counts)]
    near = diffs[np.abs(diffs - mode) <= 2]
    return float(np.median(near)), len(near)


def load_prh(s06, tag):
    path = Path(s06) / f"{tag}prh10.mat"
    check_hash(path)
    m = loadmat(path, variable_names=["p", "pitch", "roll", "head", "A", "fs"], squeeze_me=True)
    assert int(m["fs"]) == FS
    A = np.asarray(m["A"], float)
    k = np.ones(FS) / FS
    smooth = np.vstack([np.convolve(A[:, j], k, mode="same") for j in range(3)]).T
    dyn = np.linalg.norm(A - smooth, axis=1)
    head = np.asarray(m["head"], float)
    assert np.nanmax(np.abs(head)) < 2 * math.pi + 0.1, "heading not in radians"
    return dict(p=np.asarray(m["p"], float), pitch=np.asarray(m["pitch"], float),
                roll=np.asarray(m["roll"], float), head=head, dyn=dyn)


# ---------------------------------------------------------------- motion helpers
def idx(t):
    return int(round(t * FS))


def circ_mean(h, t0, t1):
    seg = h["head"][idx(t0):idx(t1) + 1]
    return math.atan2(np.nanmean(np.sin(seg)), np.nanmean(np.cos(seg)))


def pitch_ok(h, t0, t1, limit=70.0):
    seg = h["pitch"][idx(t0):idx(t1) + 1]
    return bool(np.all(np.abs(np.degrees(seg)) <= limit))


def turn(h, t0, t1):
    """Absolute heading change (deg) between [t0, t0+2] and [t1-2, t1]; None if undefined."""
    if not (pitch_ok(h, t0, t0 + 2) and pitch_ok(h, t1 - 2, t1)):
        return None
    d = circ_mean(h, t1 - 2, t1) - circ_mean(h, t0, t0 + 2)
    return abs(math.degrees(math.atan2(math.sin(d), math.cos(d))))


def depth(h, t):
    return float(h["p"][idx(t)])


def mean_abs(arr, t0, t1, deg=True):
    seg = arr[idx(t0):idx(t1) + 1]
    v = float(np.nanmean(np.abs(seg)))
    return math.degrees(v) if deg else v


def count_in(codas, t0, t1, focal):
    return sum(1 for c in codas if c["focal"] == focal and t0 <= c["start"] < t1)


def clock_hour(tagon, t):
    hh, mm, ss = (int(x) for x in tagon.split(":"))
    return ((hh * 3600 + mm * 60 + ss + t) / 3600.0) % 24


# ---------------------------------------------------------------- moments
COVS = ["prior_turn", "depthB", "vspeedB", "rollB", "pitchB", "dynB", "ownB60", "heardB60",
        "depthA", "vspeedA", "turnA", "ownA60", "ddepth", "tod_sin", "tod_cos"]


def build(codas, tagon, prh, offsets, answer_w=3.0, horizon=30.0, depth_gate=5.0,
          drop_last_rec=False, answer_by_A=False, stats=None):
    out = []
    for a, b, _, date in PAIRS:
        off = offsets[(a, b)]
        for B, A, shift in ((a, b, off), (b, a, -off)):  # t_A = t_B + shift
            cB, cA, hB, hA = codas[B], codas[A], prh[B], prh[A]
            spanB = (cB[0]["start"], cB[-1]["start"])
            spanA = (cA[0]["start"], cA[-1]["start"])
            ownA = [c for c in cA if c["focal"]]
            for c in cB:
                if not c["focal"]:
                    continue
                st = stats if stats is not None else Counter()
                st["wearer codas"] += 1
                s, e = c["start"], c["end"]
                t = e + answer_w
                if any(same_call(c, d) and abs(d["start"] - (s + shift)) <= 2 for d in ownA):
                    st["x credited to both wearers"] += 1
                    continue
                if not any(not d["focal"] and s - 60 <= d["start"] < s for d in cB):
                    st["x no other voice in prior 60 s"] += 1
                    continue
                need = (s - 60, t + max(horizon, 30))
                if not (need[0] >= 0 and idx(need[1]) < len(hB["p"]) and
                        need[0] + shift >= 0 and idx(need[1] + shift) < len(hA["p"]) and
                        spanB[0] <= s and t + horizon <= spanB[1] and
                        spanA[0] <= s + shift and t + horizon + shift <= spanA[1]):
                    st["x outside tag or annotated span"] += 1
                    continue
                if depth(hB, s) < depth_gate or depth(hB, t) < depth_gate:
                    st["x shallower than depth gate"] += 1
                    continue
                if drop_last_rec and c.get("last_in_rec"):
                    st["x last row of its REC"] += 1
                    continue
                answers = [d for d in cB if not d["focal"] and s < d["start"] <= t]
                if answer_by_A:
                    byA = [d for d in answers
                           if any(same_call(d, x) and abs(x["start"] - (d["start"] + shift)) <= 2 for x in ownA)]
                    if answers and not byA:
                        st["x answered only by a non-tagged voice"] += 1
                        continue
                    answers = byA
                y = turn(hB, t, t + horizon)
                prior = turn(hB, t - 30, t)
                turnA = turn(hA, t - 30 + shift, t + shift)
                if y is None or prior is None or turnA is None:
                    st["x heading undefined (|pitch| > 70)"] += 1
                    continue
                st["used"] += 1
                hr = clock_hour(tagon[B], t)
                row = dict(
                    date=date, B=B, tA=(t if B == a else t + shift), y=y,
                    unanswered=int(not answers),
                    placebo=turn(hB, s - 30, s), placebo_prior=turn(hB, s - 60, s - 30),
                    prior_turn=prior, depthB=depth(hB, t), vspeedB=(depth(hB, t) - depth(hB, t - 10)) / 10,
                    rollB=mean_abs(hB["roll"], t - 10, t), pitchB=mean_abs(hB["pitch"], t - 10, t),
                    dynB=mean_abs(hB["dyn"], t - 10, t, deg=False),
                    ownB60=count_in(cB, t - 60, t, True), heardB60=count_in(cB, t - 60, t, False),
                    depthA=depth(hA, t + shift),
                    vspeedA=(depth(hA, t + shift) - depth(hA, t + shift - 10)) / 10,
                    turnA=turnA, ownA60=count_in(cA, t + shift - 60, t + shift, True),
                    ddepth=abs(depth(hA, t + shift) - depth(hB, t)),
                    tod_sin=math.sin(2 * math.pi * hr / 24), tod_cos=math.cos(2 * math.pi * hr / 24))
                out.append(row)
    # episodes: per pair, on the first tag's clock, join moments <= 120 s apart
    out.sort(key=lambda r: (r["date"], r["tA"]))
    ep, last = -1, None
    for r in out:
        if last is None or r["date"] != last[0] or r["tA"] - last[1] > 120:
            ep += 1
        r["episode"] = ep
        last = (r["date"], r["tA"])
    return out


# ---------------------------------------------------------------- models
def design(rows, cue=True, fe=True, placebo=False):
    dates = sorted({r["date"] for r in rows})
    X = []
    for r in rows:
        x = [1.0]
        for k in COVS:
            x.append(r["placebo_prior"] if (placebo and k == "prior_turn") else r[k])
        if fe:
            x += [float(r["date"] == d) for d in dates[1:]]
        if cue:
            x.append(float(r["unanswered"]))
        X.append(x)
    return np.array(X)


def coef(rows, placebo=False, fe=True):
    use = [r for r in rows if not placebo or (r["placebo"] is not None and r["placebo_prior"] is not None)]
    if len(use) < len(COVS) + 6 or len({r["unanswered"] for r in use}) < 2:
        return math.nan
    X = design(use, fe=fe, placebo=placebo)
    y = np.array([r["placebo"] if placebo else r["y"] for r in use])
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    return float(beta[-1])


def bootstrap(rows, reps, seed=SEED):
    rng = np.random.default_rng(seed)
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by[r["date"]][r["episode"]].append(r)
    F, P = [], []
    for _ in range(reps):
        sample = []
        for date, eps in by.items():
            keys = list(eps)
            for k in rng.choice(len(keys), len(keys), replace=True):
                sample += eps[keys[k]]
        F.append(coef(sample))
        P.append(coef(sample, placebo=True))
    F, P = np.array(F), np.array(P)
    D = F - P
    ci = lambda v: tuple(np.nanpercentile(v, [2.5, 97.5]))
    return ci(F), ci(D), ci(P)


def lodo(rows):
    res = {}
    for d in sorted({r["date"] for r in rows}):
        tr = [r for r in rows if r["date"] != d]
        te = [r for r in rows if r["date"] == d]
        ytr = np.array([r["y"] for r in tr])
        yte = np.array([r["y"] for r in te])
        out = []
        for cue in (False, True):
            b = np.linalg.lstsq(design(tr, cue=cue, fe=False), ytr, rcond=None)[0]
            out.append(float(np.mean((design(te, cue=cue, fe=False) @ b - yte) ** 2)))
        res[d] = (len(te), out[0], out[1])
    return res


def summary(rows, label, reps):
    n = len(rows)
    nu = sum(r["unanswered"] for r in rows)
    F = coef(rows)
    P = coef(rows, placebo=True)
    (fl, fh), (dl, dh), (pl, ph) = bootstrap(rows, reps)
    eps = len({r["episode"] for r in rows})
    print(f"{label}: n {n} ({nu} unanswered), episodes {eps}; "
          f"F {F:+.2f} deg [{fl:+.2f}, {fh:+.2f}]; P {P:+.2f} [{pl:+.2f}, {ph:+.2f}]; "
          f"D {F - P:+.2f} [{dl:+.2f}, {dh:+.2f}]")
    return F, (fl, fh), F - P, (dl, dh)


def main():
    retag, s06 = sys.argv[1], sys.argv[2]
    quick = "--quick" in sys.argv
    print("S19A sha256", check_hash(retag)[:12])
    tags = {t for a, b, _, _ in PAIRS for t in (a, b)}
    codas, tagon = load_codas(retag, {"sw" + t.split("_")[1]: t for t in tags})
    assert set(codas) == tags, sorted(codas)
    prh = {t: load_prh(s06, t) for t in sorted(tags)}
    print("prh files: hashes OK for", len(prh), "tags")
    offsets = {}
    for a, b, pub, date in PAIRS:
        est, n = estimate_offset(codas[a], codas[b], pub)
        print(f"offset {a}->{b} ({date}): estimated {est:+.3f} s from {n} shared codas, published {pub:+.3f}")
        assert abs(est - pub) <= 1.0, "offset disagrees with published value"
        offsets[(a, b)] = est

    stats = Counter()
    rows = build(codas, tagon, prh, offsets, stats=stats)
    print("\nEligibility (planned rule):")
    for k, v in stats.items():
        print(f"  {k}: {v}")
    print("\nMoments by date and tag (unanswered / all):")
    for d in sorted({r["date"] for r in rows}):
        for B in sorted({r["B"] for r in rows if r["date"] == d}):
            g = [r for r in rows if r["date"] == d and r["B"] == B]
            print(f"  {d} {B}: {sum(r['unanswered'] for r in g)} / {len(g)}")

    reps = 200 if quick else 2000
    print("\nRaw mean heading change over 30 s (deg):")
    for u in (0, 1):
        g = [r["y"] for r in rows if r["unanswered"] == u]
        print(f"  {'unanswered' if u else 'answered'}: {np.mean(g):.2f} (n {len(g)})")

    print("\nPRIMARY (answer window 3 s, horizon 30 s, depth gate 5 m):")
    F, Fci, D, Dci = summary(rows, "  all dates", reps)

    print("\nPer date (rival fitted within the date, no date effects):")
    signs = 0
    counted = 0
    for d in sorted({r["date"] for r in rows}):
        g = [r for r in rows if r["date"] == d]
        nu = sum(r["unanswered"] for r in g)
        f = coef(g, fe=False)
        ok = nu >= 5 and not math.isnan(f)
        counted += ok
        signs += ok and f > 0
        print(f"  {d}: n {len(g)} ({nu} unanswered) F {f:+.2f}{'' if ok else '  (not counted)'}")
    print("\nLeaving out one date (with date effects):")
    for d in sorted({r["date"] for r in rows}):
        print(f"  without {d}: F {coef([r for r in rows if r['date'] != d]):+.2f}")

    print("\nHeld-out squared error, leave one date out (rival vs rival + cue):")
    res = lodo(rows)
    tot0 = sum(n * a for n, a, _ in res.values())
    tot1 = sum(n * b for n, _, b in res.values())
    for d, (n, a, b) in res.items():
        print(f"  {d}: n {n} MSE {a:.1f} -> {b:.1f}")
    print(f"  pooled: {tot0 / len(rows):.2f} -> {tot1 / len(rows):.2f}")

    crit = dict(a=F > 0 and Fci[0] > 0, b=Dci[0] > 0, c=tot1 < tot0, d=signs >= 3)
    opp = dict(a=F < 0 and Fci[1] < 0, b=Dci[1] < 0, c=tot1 < tot0)
    print("\nPass rule:", {k: bool(v) for k, v in crit.items()}, f"(positive dates {signs}/{counted})")
    if all(crit.values()):
        verdict = "FOUND (pattern beyond rival, expected direction)"
    elif all(opp.values()):
        verdict = "OPPOSITE-SIGN PATTERN (directional prediction failed; check not claimed)"
    else:
        verdict = "NOT SUPPORTED"
    print("VERDICT:", verdict)

    print("\nPlanned sensitivities (verdict unchanged by these):")
    sreps = 200 if quick else 500
    for label, kw in [("answer window 2 s", dict(answer_w=2.0)), ("answer window 5 s", dict(answer_w=5.0)),
                      ("horizon 15 s", dict(horizon=15.0)), ("horizon 60 s", dict(horizon=60.0)),
                      ("depth gate 10 m", dict(depth_gate=10.0)),
                      ("drop last row of REC", dict(drop_last_rec=True)),
                      ("answers by co-tagged A only", dict(answer_by_A=True))]:
        st = Counter()
        g = build(codas, tagon, prh, offsets, stats=st, **kw)
        summary(g, "  " + label, sreps)


if __name__ == "__main__":
    main()
