"""Make bouts.csv from the S06 v2 tag files and measure how well the two methods agree.
python3 build.py S06_FOLDER OUT.csv"""
import csv, sys
import numpy as np
from labels import BEHAVIOUR, PHASE, POSITION, TAGS, clean, date, encounters, method_a, persec, read, runs, tag_position
from second import behaviours, method_b

COLS = ("phase", "behaviour", "phase_b", "behaviour_b", "tag_position")
NAMES = (PHASE, BEHAVIOUR, PHASE, BEHAVIOUR, POSITION)
DATES = sorted({date(t) for t in TAGS})
MET = encounters()


def expand(path):
    """bouts.csv back to one row per second: {tag: (first second, array of the labels)}"""
    rows = {}
    for r in csv.DictReader(open(path)):
        rows.setdefault(r["tag"], []).append(r)
    return {t: (int(q[0]["start_s"]), np.array([[r[c] for c in COLS] for r in q for _ in range(int(r["end_s"]) - int(r["start_s"]))]))
            for t, q in rows.items()}


def released(whole, tag):
    """Second at which the tag leaves the whale: back from the time it surely floats while gravity keeps the floating
    posture (20 deg), then through the free rise. 30 s margin."""
    P, g = whole["p"], whole["A"]
    g = np.c_[tuple(np.convolve(g[:, i], np.ones(10) / 10, "same") for i in range(3))]
    g /= np.linalg.norm(g, axis=1)[:, None]

    def back(j):
        ref = g[max(0, j - 60):j + 1].mean(0)
        ref /= np.linalg.norm(ref)
        while j > 0 and (g[max(0, j - 3):j + 1] @ ref > np.cos(np.radians(20))).any():
            j -= 1
        return j
    j = back(int(TAGS[tag]["floating_by_s"]))
    if P[max(0, j - 20):j + 1].mean() > 3 or P[max(0, j - 120)] > 5:
        j = back(max(0, j - 15))
    return max(0, j - 30)


def table(a, b):
    return np.c_[tuple(np.array(n)[x] for n, x in zip(NAMES, (a["phase"], a["behaviour"], b["phase"], b["behaviour"], a["position"])))]


def over_dates(v):
    q = [np.mean([v[t] for t in v if date(t) == x]) for x in DATES if any(date(t) == x for t in v)]
    return f"{np.mean(q):.2f} (dates {min(q):.2f} to {max(q):.2f}, n={len(q)})" if q else "none"


def over_encounters(v):
    q = [np.mean([v[t] for t in v if MET[date(t)] == x]) for x in sorted({MET[date(t)] for t in v})]
    return f"{np.mean(q):.2f} (encounters {min(q):.2f} to {max(q):.2f}, n={len(q)})"


def kappa(x, y):
    e = sum((x == k).mean() * (y == k).mean() for k in np.union1d(x, y))
    return ((x == y).mean() - e) / (1 - e)


def dice(x, y):
    return 2 * (x & y).sum() / (x.sum() + y.sum())


def matched(x, y, w=1.):
    """F1 of two event lists, one to one within w s."""
    i = j = m = 0
    while i < len(x) and j < len(y):
        e = x[i] - y[j]
        if abs(e) <= w:
            m, i, j = m + 1, i + 1, j + 1
        elif e < 0:
            i += 1
        else:
            j += 1
    return 2 * m / (len(x) + len(y))


def rank(x, y):
    return np.corrcoef(np.argsort(np.argsort(x)), np.argsort(np.argsort(y)))[0, 1]


def shifts(tag, n):
    """Four shifts of 5 to 20 min inside the tag, for the chance level."""
    return np.random.default_rng(list(TAGS).index(tag)).integers(300, 1200, 4) % max(n // 2, 301)


def report(A, B):
    print("hours on the whale %.1f, %d deployments, %d dates, %d encounters (dates up to 3 days apart joined)" % (sum(len(a["depth"]) for a in A.values()) / 3600, len(A), len(DATES), len(set(MET.values()))))
    print("share of time by phase", {k: round(float(np.mean([(a["phase"] == i).mean() for a in A.values()])), 3) for i, k in enumerate(PHASE)})
    print("share by behaviour", {k: round(float(np.mean([(a["behaviour"] == i).mean() for a in A.values()])), 3) for i, k in enumerate(BEHAVIOUR)})
    pos = {t: np.array([(A[t]["position"] == i).sum() for i in range(3)]) for t in A}
    print("hours by tag position", dict(zip(POSITION, (sum(pos.values()) / 3600).round(1).tolist())))
    print("tags with moved stretches, hours", {t: round(float(v[1] / 3600), 1) for t, v in pos.items() if v[1]})
    k = {t: kappa(A[t]["phase"], B[t]["phase"]) for t in A}
    print("phase, kappa", over_dates(k), "|", over_encounters(k))
    print("phase, kappa where the tag position is ok", over_dates({t: kappa(A[t]["phase"][m], B[t]["phase"][m]) for t in A if (m := A[t]["position"] == 0).sum() > 3600}))
    for key, names in (("phase", PHASE), ("behaviour", BEHAVIOUR[1:])):
        for k in names:
            i, v, z = (PHASE if key == "phase" else BEHAVIOUR).index(k), {}, {}
            for t in A:
                x, y = A[t][key] == i, B[t][key] == i
                if x.sum() + y.sum() >= 120:
                    v[t], z[t] = dice(x, y), np.mean([dice(x, np.roll(y, s)) for s in shifts(t, len(x))])
            print(f"{k}, overlap", over_dates(v), "| shifted", over_dates(z), *(["|", over_encounters(v)] if k == "drift_rest" else []))
    for seen in (True, False):
        v, z = {}, {}
        for t in A:
            n, x, y = len(A[t]["depth"]), A[t]["stroke_s"], B[t]["stroke_s"]
            lag = np.array([x[np.abs(x - q).argmin()] - q for q in y[::25]])
            x = x - np.median(lag[np.abs(lag) < 3])         # peak against mid-cycle, one constant per tag
            use = (A[t]["phase"] >= 2) & ((np.minimum(A[t]["see"], B[t]["see"]) > .7) == seen)
            x, y = (q[use[np.clip(q.astype(int), 0, n - 1)]] for q in (x, y))
            if min(len(x), len(y)) > 50:
                v[t], z[t] = matched(x, y), np.mean([matched(x, np.sort((y + s) % n)) for s in (7.3, 11.9, 23.1)])
        print("strokes in deep dives,", "both sensors see them" if seen else "one sensor nearly blind", over_dates(v), "| shifted", over_dates(z))
    s30 = lambda x, t: np.convolve(x["stroke"], np.ones(30), "same")[15::30][A[t]["phase"][15::30] > 0]
    close = lambda x, y: (np.abs(x - y) <= 1).mean()
    print("strokes in 30 s below the surface, within one", over_dates({t: close(s30(A[t], t), s30(B[t], t)) for t in A}),
          "| shifted", over_dates({t: np.mean([close(s30(A[t], t), np.roll(s30(B[t], t), s // 30)) for s in shifts(t, len(A[t]["depth"]))]) for t in A}))
    for i, k in enumerate(PHASE):
        print(f"turn, {k}, rank correlation", over_dates({t: rank(A[t]["turn"][m][::10], B[t]["turn"][m][::10])
                                                         for t in A if (m := A[t]["phase"] == i).sum() > 300}))
    top = lambda x: x[:len(x) // 10 * 10].reshape(-1, 10).max(1)
    print("largest burst in 10 s, rank correlation", over_dates({t: rank(top(A[t]["jerk"]), top(B[t]["spin"])) for t in A}))


def main(folder, out):
    A, B, roll = {}, {}, []
    for t in TAGS:
        raw, fs = read(folder, t)
        d = clean(t, raw, fs)
        A[t], B[t] = method_a(d), method_b(d)
        A[t]["position"] = tag_position(d, A[t])
        side = persec(np.cos(d["roll"]), d)[A[t]["phase"] == 3]
        if len(side) > 300:
            roll.append(((np.abs(side) < .5).mean(), (side <= -.5).mean()))
        if TAGS[t]["floating_by_s"]:
            keep = TAGS[t]
            TAGS[t] = dict(keep, on_whale_s=0, off_whale_s=10 ** 6)
            d = clean(t, raw, fs)
            whole = {"p": persec(d["p"], d), "A": persec(d["A"], d)}
            TAGS[t] = keep
            if released(whole, t) != int(keep["off_whale_s"]):
                print("RELEASE TIME DIFFERS", t, released(whole, t), keep["off_whale_s"])
    for t, b in zip(TAGS, behaviours(list(B.values()))):
        B[t]["behaviour"] = b
    n = 0
    with open(out, "w") as f:
        f.write("tag,start_s,end_s," + ",".join(COLS) + "\n")
        for t in TAGS:
            z = table(A[t], B[t])
            cut = np.r_[0, np.flatnonzero((z[1:] != z[:-1]).any(1)) + 1, len(z)]
            for a, b in zip(cut, cut[1:]):
                f.write(f"{t},{a + int(TAGS[t]['on_whale_s'])},{b + int(TAGS[t]['on_whale_s'])},{','.join(z[a])}\n")
                n += 1
    for t, (start, z) in expand(out).items():
        assert start == int(TAGS[t]["on_whale_s"]) and np.array_equal(z, table(A[t], B[t])), t
    print(n, "bouts, expanded they equal the labels of every second")
    short = [t for t in A for k, least in ((1, 30), (2, 60)) for x, y in runs(A[t]["behaviour"] == k) if y - x < least]
    assert not short, f"bouts under the minimum length: {short}"
    report(A, B)
    print("bottom phase: on its side %.2f, inverted %.2f of the time" % tuple(np.mean(roll, 0)))


if __name__ == "__main__":
    main(*sys.argv[1:])
