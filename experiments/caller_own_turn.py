"""Does the wearer's own coda forecast its own net heading change over 10 s?

Scorer for experiments/caller-own-turn-plan.md (committed before this file).
Reads the S19A retagged table and S06 v2 prh files. Prints counts, scores and
locators only; no source rows are written.

    python3 -I experiments/caller_own_turn.py --retag RETAG.csv --tags S06_DIR --dev
    python3 -I experiments/caller_own_turn.py --retag RETAG.csv --tags S06_DIR --held [--draws 999]
"""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

RETAG_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PRH_SHA = {
    "sw14_106aprh10.mat": "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c",
    "sw14_106bprh10.mat": "88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae",
    "sw14_114aprh10.mat": "f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51",
    "sw14_114bprh10.mat": "f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6",
    "sw14_119aprh10.mat": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "sw14_119bprh10.mat": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "sw15_061bprh10.mat": "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "sw15_078aprh10.mat": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "sw15_078bprh10.mat": "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
    "sw15_078cprh10.mat": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "sw15_085aprh10.mat": "4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc",
    "sw15_090aprh10.mat": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "sw15_090bprh10.mat": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "sw15_091aprh10.mat": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "sw15_091bprh10.mat": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
    "sw15_097aprh10.mat": "10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5",
    "sw15_100aprh10.mat": "7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792",
    "sw15_100bprh10.mat": "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b",
    "sw16_103aprh10.mat": "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d",
    "sw16_115bprh10.mat": "e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274",
    "sw16_133aprh10.mat": "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261",
    "sw16_133bprh13.mat": "83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3",
    "sw16_134aprh13.mat": "c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6",
}
DEV = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29", "sw061b": "2015-03-02", "sw078a": "2015-03-19",
    "sw078b": "2015-03-19", "sw078c": "2015-03-19", "sw085a": "2015-03-26", "sw090a": "2015-03-31",
    "sw090b": "2015-03-31",
}
HELD = {
    "sw091a": "2015-04-01", "sw091b": "2015-04-01", "sw097a": "2015-04-07", "sw100a": "2015-04-10",
    "sw100b": "2015-04-10", "sw103a": "2016-04-12", "sw115b": "2016-04-24", "sw133a": "2016-05-12",
    "sw133b": "2016-05-12", "sw134a": "2016-05-13",
}
RELEASE = {"sw078a": 35600, "sw106a": 30655, "sw106b": 32175, "sw119a": 33470, "sw119b": 31620}
STEP, GAP, CUE, HOR, FAST = 5, 60.0, 5.0, 10.0, 0.5
PLACEBO = (10.0, 15.0)
PMAX = 60.0
SEED = 20261222
FEATS = ["turn0", "turn1", "depth", "vspeed", "pitch", "absroll", "rollsd", "activity", "ownhist", "elapsed"]
# Set after the --dev run and committed before the first --held run.
FROZEN_CUE = "C1"


def wrap(a):
    return (a + 180.0) % 360.0 - 180.0


def load_retag(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != RETAG_SHA:
        raise SystemExit("retag table checksum mismatch")
    out, names = defaultdict(list), defaultdict(Counter)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for i, r in enumerate(csv.DictReader(fh), start=2):
            tag = r["Tag"]
            if tag not in DEV and tag not in HELD:
                continue
            f = r["Focal"]
            foc = int(float(f)) if f not in ("", "NaN", "nan") else -1
            n = int(float(r["nClicks"]))
            fast = 0
            if n >= 5:
                fast = int(sum(float(r[f"ICI{k}"]) for k in range(1, 5)) < FAST)
            out[tag].append((float(r["TsTo"]), foc, fast, i))
            if foc == 1:
                names[tag][r["Name"]] += 1
    for v in out.values():
        v.sort()
    return out, names


def load_prh(tagdir, tag):
    from scipy.io import loadmat
    from scipy.ndimage import median_filter
    yy = "14" if tag[2:5] in ("106", "114", "119") else "16" if tag[2:5] in ("103", "115", "133", "134") else "15"
    cands = sorted(Path(tagdir).glob(f"sw{yy}_{tag[2:]}prh*.mat"))
    if len(cands) != 1:
        return None
    sha = hashlib.sha256(cands[0].read_bytes()).hexdigest()
    if PRH_SHA.get(cands[0].name) != sha:
        raise SystemExit(f"{cands[0].name}: checksum mismatch")
    d = loadmat(cands[0], squeeze_me=True, variable_names=["p", "pitch", "roll", "head", "fs"])
    fs = float(d["fs"])
    p = np.asarray(d["p"], float).copy()
    pitch = np.degrees(np.asarray(d["pitch"], float))
    roll = np.asarray(d["roll"], float)
    head = np.asarray(d["head"], float)
    if tag in RELEASE:
        cut = int(fs * (RELEASE[tag] - 30))
        p, pitch, roll, head = p[:cut], pitch[:cut], roll[:cut], head[:cut]
    p[0] = p[1]
    depth = np.roll(median_filter(p, 5, mode="nearest"), 2)
    depth[:4] = np.nan
    w = int(60 * fs)
    v = np.nan_to_num(depth[w:] - depth[:-w], nan=-1e9)
    i = int(np.argmax(v))
    sign = 1 if np.nanmean(pitch[i:i + w]) < 0 else -1
    return {"fs": fs, "depth": depth, "pitch": sign * pitch, "roll": roll, "head": head,
            "file": cands[0].name, "sha": sha}


def bouts(times):
    out, s, last = [], None, None
    for t in times:
        if last is None or t - last > GAP:
            if s is not None:
                out.append((s, last))
            s = t
        last = t
    if s is not None:
        out.append((s, last))
    return out


def count_in(arr, lo, hi):
    return int(np.searchsorted(arr, hi, "right") - np.searchsorted(arr, lo, "right"))


def sl(fs, a, b):
    """sample indices for times in (a, b]"""
    return slice(int(math.floor(fs * a)) + 1, int(math.floor(fs * b)) + 1)


def cmean_deg(x):
    return math.degrees(math.atan2(np.mean(np.sin(x)), np.mean(np.cos(x))))


def build(tag, date, codas, rec):
    fs, n = rec["fs"], len(rec["depth"])
    allt = np.array([c[0] for c in codas])
    own = np.array([c[0] for c in codas if c[1] == 1])
    ownfast = np.array([c[0] for c in codas if c[1] == 1 and c[2] == 1])
    heard = np.array([c[0] for c in codas if c[1] == 0])
    bl = bouts(allt)
    firsts = np.array([a for a, _ in bl])
    pts, skipped = [], Counter()
    seen = set()
    for (a, b) in bl:
        t = math.floor(a / STEP) * STEP + STEP
        while t <= b + GAP:
            if t in seen:
                t += STEP
                continue
            seen.add(t)
            if count_in(allt, t - GAP, t) == 0:
                t += STEP
                continue
            w = sl(fs, t - 21, t + HOR)
            if w.start < 4 or w.stop > n:
                skipped["edge"] += 1
                t += STEP
                continue
            P, H, R, D = rec["pitch"][w], rec["head"][w], rec["roll"][w], rec["depth"][w]
            if not (np.isfinite(P).all() and np.isfinite(H).all() and np.isfinite(R).all() and np.isfinite(D).all()):
                skipped["missing"] += 1
                t += STEP
                continue
            if np.abs(P).max() > PMAX:
                skipped["steep"] += 1
                t += STEP
                continue
            h = {u: cmean_deg(rec["head"][sl(fs, u - 1, u)]) for u in (t - 20, t - 10, t, t + HOR)}
            r10 = rec["roll"][sl(fs, t - 10, t)]
            Rl = math.hypot(np.mean(np.sin(r10)), np.mean(np.cos(r10)))
            i, i5 = int(math.floor(fs * t)), int(math.floor(fs * (t - 5)))
            k = int(np.searchsorted(firsts, t, "right") - 1)
            pts.append({
                "tag": tag, "date": date, "t": float(t),
                "y": abs(wrap(h[t + HOR] - h[t])),
                "turn0": abs(wrap(h[t] - h[t - 10])), "turn1": abs(wrap(h[t - 10] - h[t - 20])),
                "depth": float(rec["depth"][i]), "vspeed": float((rec["depth"][i] - rec["depth"][i5]) / 5.0),
                "pitch": float(np.mean(rec["pitch"][sl(fs, t - 2, t)])),
                "absroll": abs(cmean_deg(rec["roll"][sl(fs, t - 2, t)])),
                "rollsd": math.degrees(math.sqrt(max(0.0, -2 * math.log(max(Rl, 1e-12))))),
                "activity": count_in(allt, t - GAP, t), "ownhist": count_in(own, t - GAP, t - CUE),
                "elapsed": math.log1p(t - firsts[k]),
                "C1": int(count_in(own, t - CUE, t) > 0), "C2": int(count_in(ownfast, t - CUE, t) > 0),
                "F1": int(count_in(own, t + PLACEBO[0], t + PLACEBO[1]) > 0),
                "F2": int(count_in(ownfast, t + PLACEBO[0], t + PLACEBO[1]) > 0),
                "disputed": int(any(len(heard) and np.min(np.abs(heard - x)) <= 1.0
                                    for x in own[(own > t - CUE) & (own <= t)])),
            })
            t += STEP
    cover = [(a, b + GAP) for a, b in bl]
    return pts, cover, skipped


def fit(X, y, ridge=1e-3):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    R = ridge * np.eye(Z.shape[1])
    R[0, 0] = 0
    w = np.linalg.solve(Z.T @ Z + R, Z.T @ y)
    return mu, sd, w


def pred(m, X):
    mu, sd, w = m
    return np.column_stack([np.ones(len(X)), (X - mu) / sd]) @ w


def mat(pts, cue=None):
    X = np.array([[p[f] for f in FEATS] for p in pts], float)
    if cue is not None:
        X = np.column_stack([X, [p[cue] for p in pts]])
    return X


def load_all(a, table):
    codas, names = load_retag(a.retag)
    pts, cov, recs = [], {}, {}
    for tag in sorted(table):
        c = codas.get(tag, [])
        nown = sum(x[1] == 1 for x in c)
        if nown == 0:
            print(f"{tag}: excluded (no own codas)")
            continue
        rec = load_prh(a.tags, tag)
        if rec is None:
            print(f"{tag}: excluded (no unique prh file)")
            continue
        p, cv, sk = build(tag, table[tag], c, rec)
        pts += p
        cov[tag] = cv
        recs[tag] = c
        nm = ",".join(f"{k}:{v}" for k, v in names[tag].most_common())
        print(f"{tag} {table[tag]} {rec['file']} sha256 ok codas={len(c)} own={nown} "
              f"ownfast={sum(x[1] == 1 and x[2] == 1 for x in c)} points={len(p)} C1+={sum(q['C1'] for q in p)} "
              f"C2+={sum(q['C2'] for q in p)} skipped={dict(sk)} names(own)={nm}")
    print(f"total points {len(pts)}; C1+ {sum(p['C1'] for p in pts)}; C2+ {sum(p['C2'] for p in pts)}; "
          f"mean Y {np.mean([p['y'] for p in pts]):.2f} deg")
    return pts, cov, recs, names


def lodo(pts, cue):
    y = np.array([p["y"] for p in pts])
    Xb, Xc = mat(pts), mat(pts, cue)
    d = np.array([p["date"] for p in pts])
    c = np.array([p[cue] for p in pts])
    res = {}
    for date in sorted(set(d)):
        te, tr = d == date, d != date
        mb, mc = fit(Xb[tr], y[tr]), fit(Xc[tr], y[tr])
        res[date] = {"n": int(te.sum()), "cue": int(c[te].sum()),
                     "mb": float(np.mean((pred(mb, Xb[te]) - y[te]) ** 2)),
                     "mc": float(np.mean((pred(mc, Xc[te]) - y[te]) ** 2))}
    return res


def frozen_scores(models, pts, cue):
    mb, mc = models
    out = {}
    for date in sorted({p["date"] for p in pts}):
        q = [p for p in pts if p["date"] == date]
        y = np.array([p["y"] for p in q])
        out[date] = {"n": len(q), "cue": sum(p[cue] for p in q),
                     "mb": float(np.mean((pred(mb, mat(q)) - y) ** 2)),
                     "mc": float(np.mean((pred(mc, mat(q, cue)) - y) ** 2))}
    return out


def summary(res, minc=5):
    s = {k: v for k, v in res.items() if v["cue"] >= minc}
    g = [v["mb"] - v["mc"] for v in s.values()]
    return (float(np.mean(g)) if g else math.nan), sum(x > 0 for x in g), len(g), s


def show(res, label):
    G, npos, nd, s = summary(res)
    for d, v in res.items():
        print(f"  {d}: n={v['n']} cue+={v['cue']} rival={v['mb']:.3f} cue={v['mc']:.3f} "
              f"gain={v['mb'] - v['mc']:+.4f} {'scored' if d in s else 'not scored'}")
    print(f"  {label}: equal-date mean gain {G:+.4f}; positive on {npos}/{nd} scored dates")
    return G, npos, nd, s


def rotate(times, labels, cover, rng):
    L = sum(b - a for a, b in cover)
    if L <= 120 or not len(times):
        return times, labels
    starts = np.cumsum([0] + [b - a for a, b in cover])
    u, lab = [], []
    for t, l in zip(times, labels):
        for k, (a, b) in enumerate(cover):
            if a <= t <= b:
                u.append(starts[k] + t - a)
                lab.append(l)
                break
    s = rng.uniform(60, L - 60)
    new = []
    for x in (np.array(u) + s) % L:
        k = min(int(np.searchsorted(starts, x, "right") - 1), len(cover) - 1)
        new.append(cover[k][0] + x - starts[k])
    o = np.argsort(new)
    return np.array(new)[o], np.array(lab)[o]


def dev_models(pts, cue):
    y = np.array([p["y"] for p in pts])
    return fit(mat(pts), y), fit(mat(pts, cue), y)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    ap.add_argument("--dev", action="store_true")
    ap.add_argument("--held", action="store_true")
    ap.add_argument("--draws", type=int, default=999)
    a = ap.parse_args()

    print("## Development dates")
    dpts, _, _, dnames = load_all(a, DEV)
    print("\n## Development selection (leave one development date out)")
    gains = {}
    for cue in ("C1", "C2"):
        print(f" {cue}")
        gains[cue] = show(lodo(dpts, cue), cue)[0]
    best = max(gains, key=lambda k: gains[k])
    choice = best if gains[best] > 0 else "C1"
    print(f"selection: C1 {gains['C1']:+.4f}, C2 {gains['C2']:+.4f} -> chosen {choice}"
          f"{'' if gains[best] > 0 else ' (default: neither positive)'}")
    mb, mc = dev_models(dpts, choice)
    print(f"frozen cue model on all {len(dpts)} development points: cue coefficient (per unit cue, deg) "
          f"{mc[2][-1] / mc[1][-1]:+.3f}; standardized weights "
          + " ".join(f"{f}={w:+.3f}" for f, w in zip(["const"] + FEATS + [choice], mc[2])))
    if not a.held:
        return
    if FROZEN_CUE is None or FROZEN_CUE != choice:
        raise SystemExit(f"FROZEN_CUE ({FROZEN_CUE}) must be committed as {choice} before the held run")

    print("\n## Held-out dates")
    hpts, hcov, hcod, hnames = load_all(a, HELD)
    cue = FROZEN_CUE
    print(f"\n## Held-out test, frozen development models, cue {cue}")
    res = frozen_scores((mb, mc), hpts, cue)
    G, npos, nd, sc = show(res, "held")

    print(f"\n## Rotation null ({a.draws} draws; own codas rotated within each tag's covered time)")
    rng = np.random.default_rng(SEED)
    bytag = defaultdict(list)
    for p in hpts:
        bytag[p["tag"]].append(p)
    other = {t: np.array(sorted(c[0] for c in hcod[t] if c[1] != 1)) for t in bytag}
    own0 = {t: (np.array([c[0] for c in hcod[t] if c[1] == 1]),
                np.array([c[2] for c in hcod[t] if c[1] == 1])) for t in bytag}
    saved = [(p[cue], p["ownhist"], p["activity"]) for p in hpts]
    null = []
    for _ in range(a.draws):
        for t, q in bytag.items():
            ot, ol = rotate(*own0[t], hcov[t], rng)
            src = ot if cue == "C1" else ot[ol == 1]
            for p in q:
                x = p["t"]
                p[cue] = int(count_in(src, x - CUE, x) > 0)
                p["ownhist"] = count_in(ot, x - GAP, x - CUE)
                p["activity"] = count_in(ot, x - GAP, x) + count_in(other[t], x - GAP, x)
        r = frozen_scores((mb, mc), hpts, cue)
        g = [r[d]["mb"] - r[d]["mc"] for d in sc]
        null.append(float(np.mean(g)) if g else math.nan)
    for p, s in zip(hpts, saved):
        p[cue], p["ownhist"], p["activity"] = s
    null = np.array(null)
    pval = (1 + int((null >= G).sum())) / (1 + len(null))
    print(f"null mean {np.nanmean(null):+.4f} 95th pct {np.nanpercentile(null, 95):+.4f} p={pval:.3f}")

    print("\n## Future placebo (own coda starting in (t+10, t+15]), fitted on development")
    fk = "F1" if cue == "C1" else "F2"
    fm = dev_models(dpts, fk)
    rf = frozen_scores(fm, hpts, fk)
    gf = float(np.mean([rf[d]["mb"] - rf[d]["mc"] for d in sc])) if sc else math.nan
    for d in sc:
        print(f"  {d}: placebo+={rf[d]['cue']} gain={rf[d]['mb'] - rf[d]['mc']:+.4f}")
    print(f"placebo mean gain on scored dates {gf:+.4f} (real {G:+.4f})")

    print("\n## Sensitivities (do not change the verdict)")
    for d in sc:
        g = [sc[k]["mb"] - sc[k]["mc"] for k in sc if k != d]
        print(f"  without {d}: {np.mean(g):+.4f} ({sum(x > 0 for x in g)}/{len(g)})")
    cnt = Counter(p["tag"] for p in hpts)
    keep = {}
    for t, n in cnt.items():
        d = HELD[t]
        if d not in keep or n > cnt[keep[d]]:
            keep[d] = t
    G1, p1, n1, _ = summary(frozen_scores((mb, mc), [p for p in hpts if keep[p["date"]] == p["tag"]], cue))
    print(f"  one tag per date {sorted(keep.values())}: {G1:+.4f} ({p1}/{n1})")
    devn = set().union(*[set(dnames[t]) for t in dnames if t in DEV]) - {"", "NaN", "nan"}
    shared = [t for t in hnames if t in HELD and set(hnames[t]) & devn]
    G2, p2, n2, _ = summary(frozen_scores((mb, mc), [p for p in hpts if p["tag"] not in shared], cue))
    print(f"  drop held tags whose own-coda Name appears in development {shared}: {G2:+.4f} ({p2}/{n2})")
    G3, p3, n3, _ = summary(frozen_scores((mb, mc), [p for p in hpts if not (p[cue] and p["disputed"])], cue))
    print(f"  drop cue points with a heard coda within 1 s of the cue coda "
          f"({sum(1 for p in hpts if p[cue] and p['disputed'])} points): {G3:+.4f} ({p3}/{n3})")
    print("  descriptive mean Y by cue per held date: " + "; ".join(
        f"{d} {np.mean([p['y'] for p in hpts if p['date'] == d and p[cue]] or [math.nan]):.1f} vs "
        f"{np.mean([p['y'] for p in hpts if p['date'] == d and not p[cue]] or [math.nan]):.1f}" for d in res))

    print("\n## Verdict (plan rule)")
    if nd < 3:
        v = "INCONCLUSIVE (too few dates)"
    elif G > 0 and npos >= math.ceil(2 * nd / 3) and pval <= 0.05 and gf < G / 2:
        v = "HELD"
    elif G <= 0 or pval > 0.20:
        v = "NOT HELD"
    else:
        v = "INCONCLUSIVE"
    print(v)


if __name__ == "__main__":
    main()
