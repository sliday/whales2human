"""Do other whales' calls precede more stroking on tags not used in #106? See other-voice-strokes-plan.md.

    python -I experiments/other_voice_strokes.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"

Needs NumPy and SciPy. Stroke detector from partner_fluke.py (#76); matching as matched_rate.py (#106).
"""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import ipi_roles as ir  # noqa: E402
import partner_fluke as pf  # noqa: E402

FS = 10
# Tag list of voice_quorum.py (#128), copied so this script needs only files on main.
TAGS = ["sw061b", "sw078a", "sw078b", "sw078c", "sw085a", "sw090a", "sw090b", "sw091a", "sw091b", "sw097a",
        "sw100a", "sw100b", "sw103a", "sw106a", "sw106b", "sw114a", "sw114b", "sw115b", "sw119a", "sw119b", "sw133a"]
USED_IN_106 = {"sw078a", "sw078c", "sw090a", "sw090b", "sw091a", "sw091b"}


def episodes(ts):
    kept, last = [], None
    for t in sorted(ts):
        if last is None or t[0] - last >= 30:
            kept.append(t)
            last = t[0]
    return kept


def run_tag(tag, rows, sig, s06, exclusion="end"):
    date = next(r["date"] for r in rows if r["tag"] == tag)
    T = pf.Tag(Path(s06) / f"sw{date[2:4]}_{tag[2:]}prh10.mat")
    if np.mean(T.p[T.usable] < -5) > 0.01:
        return None, "corrupt pressure"
    F = sig[tag]
    mine = [r for r in rows if r["tag"] == tag and r["ipi"] is not None]
    other = [(r["t"], r["t"] + r["dur"]) for r in mine if not r["focal"] and abs(r["ipi"] - F) > 0.10]
    own = [(r["t"], r["t"] + r["dur"]) for r in mine if r["focal"] and abs(r["ipi"] - F) <= 0.10]
    if exclusion == "end":  # planned: cue times (coda ends) of both cue kinds
        allc = np.array([int(round(FS * e)) for _, e in other + own] + [-10 ** 9])
    else:  # sensitivity: onsets of every coda on the tag
        allc = np.array([int(round(FS * r["t"])) for r in rows if r["tag"] == tag] + [-10 ** 9])
    n = len(T.p)

    def ok(i):
        return i - 100 >= 0 and i + 300 < T.end and T.usable[i - 100:i + 301].all()

    def stratum(i):
        d = T.p[i]
        band = 0 if d <= 30 else 1 if d <= 100 else 2 if d <= 300 else 3
        dz = T.p[i] - T.p[i - 100]
        return band, bool(T.stroking[i - 100:i + 1].any()), "asc" if dz < -2 else "desc" if dz > 2 else "level"

    def y(i):
        return float(T.stroking[i + 1:i + 301].mean())

    refs = defaultdict(list)
    for j in range(100, n, 50):
        if ok(j) and np.min(np.abs(allc - j)) > 300:
            refs[stratum(j)].append(y(j))
    out = {"date": date}
    for kind, cues in (("other", other), ("own", own)):
        recs, abst = [], Counter()
        eps = episodes(cues)
        for start, end in eps:
            i = int(round(FS * end))
            if not ok(i):
                abst["coverage"] += 1
                continue
            ref = refs[stratum(i)]
            if len(ref) < 20:
                abst["references<20"] += 1
                continue
            recs.append({"tag": tag, "date": date, "y": y(i), "E": float(np.mean(ref)), "ref": ref})
        out[kind] = (len(cues), len(eps), recs, abst)
    return out, None


def excess(recs, seed):
    rng = np.random.default_rng(seed)
    X = sum(r["y"] - r["E"] for r in recs)
    null = np.zeros(10000)
    for r in recs:
        a = np.asarray(r["ref"], float)
        null += a[rng.integers(0, len(a), 10000)] - r["E"]
    return X, float(np.mean(null >= X - 1e-12))


def main(s22, s06, exclusion="end"):
    rows = ir.load(s22)
    with open(s22, newline="", encoding="utf-8") as f:
        dur = {n: float(r["Duration"]) for n, r in enumerate(csv.DictReader(f), start=2)}
    for r in rows:
        r["dur"] = dur[r["line"]]
    links, _ = ir.link(rows)
    doubled = {v["line"] for _, a, b, _ in links if a["focal"] and b["focal"] for v in (a, b)}
    sig = {t: v[0] for t, v in ir.signatures([r for r in rows if r["line"] not in doubled]).items()}
    pooled = {"other": [], "own": []}
    print("tag     date        other: raw/episodes/scored  own: raw/episodes/scored  abstentions")
    for tag in TAGS:
        if tag in USED_IN_106:
            continue
        if tag not in sig:
            print(f"{tag}  excluded: no voice signature")
            continue
        res, why = run_tag(tag, rows, sig, s06, exclusion)
        if res is None:
            print(f"{tag}  excluded: {why}")
            continue
        o, w = res["other"], res["own"]
        print(f"{tag}  {res['date']}  {o[0]:4d}/{o[1]:3d}/{o[2].__len__():3d}              {w[0]:4d}/{w[1]:3d}/{w[2].__len__():3d}        "
              f"other {dict(o[3])} own {dict(w[3])}")
        pooled["other"] += o[2]
        pooled["own"] += w[2]
    res = {}
    for kind, seed in (("other", 2), ("own", 3)):
        recs = pooled[kind]
        X, p = excess(recs, seed)
        m = X / len(recs) if recs else float("nan")
        res[kind] = (X, p, m, len(recs))
        print(f"\n{kind}: {len(recs)} cues, mean y {np.mean([r['y'] for r in recs]):.3f} vs E {np.mean([r['E'] for r in recs]):.3f}, "
              f"X {X:+.3f}, per cue {m:+.3f}, p {p:.4f}")
    recs = pooled["other"]
    bt = defaultdict(list)
    for r in recs:
        bt[r["tag"]].append(r)
    pos = elig = 0
    for t in sorted(bt):
        x = sum(r["y"] - r["E"] for r in bt[t])
        if len(bt[t]) >= 5:
            elig += 1
            pos += x > 0
        print(f"  {t} ({bt[t][0]['date']}): {len(bt[t])} cues, X {x:+.3f}")
    if bt:
        top = max(bt, key=lambda t: len(bt[t]))
        Xs, ps = excess([r for r in recs if r["tag"] != top], 2)  # planned seed for other-voice cues
        print(f"  Without {top}: X {Xs:+.3f}, p {ps:.4f}")
    bd = defaultdict(list)
    for r in recs:
        bd[r["date"]].append(r)
    for dt in sorted(bd):
        print(f"  date {dt}: {len(bd[dt])} cues, X {sum(r['y'] - r['E'] for r in bd[dt]):+.3f}")
    (Xo, po, mo, no), (Xw, pw, mw, nw) = res["other"], res["own"]
    print(f"  Tags with >=5 other-voice cues: {elig}, X > 0 on {pos}")
    if po < 0.05 and elig and pos / elig >= 0.6 and mo > mw:
        v = "SUPPORT for A (specific to other voices)"
    elif po < 0.05 and pw < 0.05 and mo <= mw:
        v = "B (activity, not specific)"
    elif po >= 0.05 and no >= 10:
        v = "FAIL (the #106 third-whale signal does not carry to new tags)"
    else:
        v = "INCONCLUSIVE"
    print(f"Verdict: {v}")


if __name__ == "__main__":
    if "--onset-exclusion" in sys.argv:
        print("SENSITIVITY: references excluded within 30 s of every coda onset on the tag")
        main(sys.argv[1], sys.argv[2], "onset")
    else:
        main(sys.argv[1], sys.argv[2])
