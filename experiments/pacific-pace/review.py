"""Checks made after the review of #1979.

    python3 review.py scores held-out.csv files.csv          from the tables, two minutes
    python3 review.py echoes held-out.csv whale-clicks.csv          five minutes: the pace of every whale from its clicks, and is a pair one whale and its echo?
    python3 review.py clicks held-out.csv OUT whale-clicks.csv      makes whale-clicks.csv. OUT: the click tables of buoys.py detect"""
import csv
import sys
from pathlib import Path

import numpy as np

import score as Q


def ratio(d, z, p):
    s, c, N, M = Q.score(d["day"][p[:, 0]], d["encounter"][p[:, 0]], z[p[:, 0]], z[p[:, 1]])
    return s, c, N, M


def scores(table, files):
    d = Q.read([table])
    y, p = np.log(d["pace"]), Q.pairs(d)
    k = np.unique(p)
    z = Q.centred(d, k, y)
    big = np.array(["24", "29"])
    say = lambda name, q, v=z: Q.line(name, d, v, q)
    e = d["encounter"][p[:, 0]]
    print("Pairs by encounter:", dict(zip(*(x.tolist() for x in np.unique(e, return_counts=True)))))
    print("The two crowded encounters, 24 and 29")
    q = p[~np.isin(e, big)]
    say("rule 1 without them", q, Q.centred(d, np.unique(q), y))
    Q.size(d, p, z, "rule 2 with them", np.ones(len(y), bool))
    Q.size(d, p, z, "rule 2 without them", ~np.isin(d["encounter"], big))
    print("Two small whales, under 5 ms, zero set in two ways")
    small = (d["clear"] == 1) & (d["spacing"] < 5)
    q = p[small[p].all(1)]
    say("against other small whales", q, Q.centred(d, np.unique(q), y))
    say("against all whales with company", q)
    raw = list(csv.DictReader(open(table)))
    drift = np.array([r["drift"] for r in raw])
    print("Same recording against another recording of the same day of an encounter. The same least difference in delay for both")
    rows = []
    for u in np.unique(d["day"][k]):
        m = k[d["day"][k] == u]
        a, b = (x.ravel() for x in np.meshgrid(m, m))
        rows.append(np.c_[a, b][a < b])
    allp = np.concatenate(rows)
    same = d["file"][allp[:, 0]] == d["file"][allp[:, 1]]
    lag = abs(d["delay"][allp[:, 0]] - d["delay"][allp[:, 1]])
    hours = abs(d["hour"][allp[:, 0]] - d["hour"][allp[:, 1]])
    together = np.minimum(d["end"][allp[:, 0]], d["end"][allp[:, 1]]) - np.maximum(d["start"][allp[:, 0]], d["start"][allp[:, 1]]) >= Q.OVERLAP
    for near in (99, 1.5):
        for apart in (0.3, 1, 2):
            i, j = allp[same & together & (lag >= apart)], allp[~same & (lag >= apart) & (hours <= near)]
            days = np.intersect1d(d["day"][i[:, 0]], d["day"][j[:, 0]])
            i, j = (x[np.isin(d["day"][x[:, 0]], days)] for x in (i, j))
            get = lambda x: ratio(d, z, x)
            (s, _, N, M), (t, _, A, B) = get(i), get(j)
            enc = np.array([u.rsplit("-", 1)[0] for u in np.unique(d["day"][i[:, 0]])])
            c = [(g @ N) / (g @ M) - (g @ A) / (g @ B) for g in Q.draws(enc, 4000) if g @ M > 0 and g @ B > 0]
            lo, hi = np.percentile(c, [2.5, 97.5])
            print(f"  {apart:g} ms, {'same day' if near > 9 else 'up to 1.5 h'}: {s:+.2f} ({len(i)} pairs) against {t:+.2f} ({len(j)}), difference {s - t:+.2f} ({lo:+.2f} to {hi:+.2f}), {len(days)} days, {len(np.unique(enc))} encounters")
    print("The same pairs of different recordings of one day, 0.3 ms or more, by the time between them")
    j = allp[~same & (lag >= 0.3)]
    j = j[np.isin(d["day"][j[:, 0]], np.unique(d["day"][allp[same & together & (lag >= 0.3)][:, 0]]))]
    h = abs(d["hour"][j[:, 0]] - d["hour"][j[:, 1]])
    for name, m in (("up to 1.5 hours", h <= 1.5), ("more than 1.5 hours", h > 1.5)):
        x = j[m]
        s, _, N, M = ratio(d, z, x)
        enc = np.array([u.rsplit("-", 1)[0] for u in np.unique(d["day"][x[:, 0]])])
        c = [(g @ N) / (g @ M) for g in Q.draws(enc, 4000) if g @ M > 0]
        print(f"  {name}: {s:+.2f} ({np.percentile(c, 2.5):+.2f} to {np.percentile(c, 97.5):+.2f}), {len(x)} pairs, {len(enc)} days, {len(np.unique(enc))} encounters")
    w = np.minimum(np.unique(d["day"][p[:, 0]], return_counts=True)[1], Q.FULL)
    _, _, N, M = ratio(d, z, p)
    print(f"Weight of the heaviest day {M.max() / M.sum():.0%}. Files with a whale {len(np.unique(d['file']))}, with a pair {len(np.unique(d['file'][p[:, 0]]))}, encounters with a whale {len(np.unique(d['encounter']))}")


def clicks(table, out, to):
    """One row for each whale of the table: recording, whale, times of its clicks in ms"""
    import buoys as B
    d, rows = Q.read([table]), list(csv.DictReader(open(table)))
    with open(to, "w") as f:
        f.write("file,whale,clicks_ms\n")
        for name in np.unique(d["file"]):
            x = np.load(Path(out) / (name + ".npz"))["d"].astype(float)
            g = (x[:, 4] < 0.35) & (x[:, 3] > 0.6) & (x[:, 2] > 9)
            t = x[g, 0]
            lines = [t[k[np.r_[True, np.diff(t[k]) > 0.12]]] for k in B.follow(t, x[g, 1])]
            for q in np.flatnonzero(d["file"] == name):
                c = next(k for k in lines if abs(k[0] - d["start"][q]) < 0.06 and abs(k[-1] - d["end"][q]) < 0.06 and len(k) == int(rows[q]["clicks"]))
                f.write(f"{name},{rows[q]['whale']},{' '.join(str(round(v * 1000)) for v in c)}\n")


def echoes(table, times):
    """From the click times: the pace of every whale again, and pairs that are one whale and its drifting echo"""
    import after as A
    import buoys as B
    d, rows = Q.read([table]), list(csv.DictReader(open(table)))
    when = {(r["file"], r["whale"]): np.array(r["clicks_ms"].split(), float) / 1000 for r in csv.DictReader(open(times))}
    t = [when[r["file"], r["whale"]] for r in rows]
    again = np.array([np.median(B.steady(x)) for x in t])
    print(f"  {len(t)} whales, {sum(map(len, t))} clicks. Largest difference from the pace in the table {1000 * np.max(abs(again - d['pace'])):.1f} ms")
    p = Q.pairs(d)
    share = np.array([[max(A.moving(t[i], t[j] + m), A.moving(t[j] + m, t[i])) for m in (0, 13.7)] for i, j in p])
    print(f"  {(share[:, 0] >= 0.5).sum()} of {len(p)} pairs share half of their clicks at a drifting delay, {(share[:, 1] >= 0.5).sum()} after moving one whale by 13.7 s")


if __name__ == "__main__":
    dict(scores=scores, clicks=clicks, echoes=echoes)[sys.argv[1]](*sys.argv[2:])
