#!/usr/bin/env python3
"""Reviewer's own count for T-2547, written from the rules in plan.md; no code taken from names.py or recount.py.
Needs numpy and openpyxl. Run with -I: check.py IPI_dataset.xlsx PHOTOS.xlsx S19A.csv
Part A repeats the planned score. Parts B to H were chosen by the reviewer after seeing the result."""
import csv, datetime as dt, re, statistics as st, sys
from collections import Counter, defaultdict
import numpy as np
import openpyxl

ipi, pix, codas = sys.argv[1:4]
MIN, SEC = dt.timedelta(minutes=1), dt.timedelta(seconds=1)

ROUND = False      # True: every interval rounded to 0.01 ms first (a third of the table has more decimals)
snd = defaultdict(list)
for ws in openpyxl.load_workbook(ipi, read_only=True, data_only=True):
    for y, kind, _, name, toa, ph, ce, au in ws.iter_rows(min_row=2, max_col=8, values_only=True):
        if y in (2015, 2016) and kind == "1st clicks":
            snd[ws.title, name.strip()].append((toa, ph, au))
tails = defaultdict(list)
ws = openpyxl.load_workbook(pix, read_only=True, data_only=True).active
head = next(ws.iter_rows(max_row=1, values_only=True))
for r in ws.iter_rows(min_row=2, values_only=True):
    r = dict(zip(head, r))
    if "F" in str(r["Part"]).upper():
        tails[r["DateTime"].date()].append((r["DateTime"], str(r["IDN"]), str(r["Adults"])))


def began(name, off15=180):
    d = re.findall(r"\d{6,8}", name)
    if name.startswith("D15"):
        return dt.datetime.strptime(d[0] + d[1], "%Y%m%d%H%M%S") - off15 * MIN
    return dt.datetime.strptime("20" + name.split("_")[1], "%Y%m%d%H%M%S")


def name_files(off15=180):
    out, why = {}, Counter()
    for key, clicks in snd.items():
        t = began(key[1], off15)
        near = [((x[0] - t) / SEC, x[1], x[2]) for x in tails[t.date()] if abs((x[0] - t) / SEC) <= 240]
        who = {n[1] for n in near}
        first = min(c[0] for c in clicks)
        reason = ("no tail" if not near else "two or more" if len(who) > 1 else "no number" if not near[0][1].isdigit()
                  else "adults" if any(n[2] != "1" for n in near) else "named")
        if reason == "named" and not 30 <= first - max(n[0] for n in near) <= 420:
            reason = "wrong time"
        why[t.year, reason] += 1
        if reason == "named":
            out[key] = (near[0][1], t.date(), first - max(n[0] for n in near))
    return out, why


GRID = 2 + np.arange(801) * 0.005


def peak(key, col=1):
    x = np.array([round(c[col], 2) if ROUND else c[col] for c in snd[key] if isinstance(c[col], (int, float)) and 2 <= c[col] <= 6])
    if not len(x):
        return None, 0, 0.0
    m = GRID[np.exp(-((GRID[:, None] - x) / .05) ** 2 / 2).sum(1).argmax()]
    return round(float(m), 3), len(x), float(np.mean(abs(x - m) <= .1 + 1e-9)), float(np.median(x))


def build(named, gate=.4, col=1, use="mode"):
    rows = []
    for k, (w, d, _) in sorted(named.items()):
        p = peak(k, col)
        if p[1] >= 20 and p[2] >= gate - 1e-12:
            rows.append((k[0], w, d, p[0] if use == "mode" else p[3], k[1]))
    return rows


class Score:
    """names as numbers, distances with numpy; one call gives share, error and the list of dives"""
    def __init__(s, rows, same_year=False):
        s.rows, s.same = rows, same_year
        s.v = [r[3] for r in rows]
        s.day = sorted({r[:3] for r in rows})
        s.at = [s.day.index(r[:3]) for r in rows]
        s.mates = [[j for j, q in enumerate(rows) if q[0] == r[0] and q[2] != r[2] and (not same_year or q[2].year == r[2].year)] for r in rows]
        s.grp = defaultdict(list)
        for i, b in enumerate(s.day):
            s.grp[b[0], b[2].year].append(i)

    def dives(s, lab, rule=False):
        out = []
        for i, m in enumerate(s.mates):
            ref = defaultdict(list)
            for j in m:
                ref[lab[s.at[j]]].append(s.v[j])
            me = lab[s.at[i]]
            if me not in ref or len(ref) < 2:
                continue
            d = {w: abs(s.v[i] - st.median(x)) for w, x in ref.items()}
            lo = min(d.values()); best = [w for w in d if d[w] < lo + 1e-9]
            z = sorted(d.values())
            r = "refused" if z[0] > .05 + 1e-9 or z[1] < .1 - 1e-9 else "right" if best[0] == me else "wrong"
            out.append((i, (me in best) / len(best), d[me], r))
        return out

    def share(s, lab, drop=lambda r: False):
        a = defaultdict(list)
        for i, h, *_ in s.dives(lab):
            if not drop(s.rows[i]):
                a[s.at[i]].append(h)
        return st.mean(st.mean(x) for x in a.values()) if a else float("nan")

    def test(s, n, rng, strict=False, drop=lambda r: False):
        true = [b[1] for b in s.day]
        obs = s.share(true, drop); null = []
        while len(null) < n:
            lab = true[:]
            for g in s.grp.values():
                for i, j in zip(g, rng.permutation(g)):
                    lab[i] = true[j]
            if strict and len({(b[0], b[2], w) for b, w in zip(s.day, lab)}) < len(lab):
                continue                                    # one whale twice on one date: cannot happen on the real calendar
            null.append(s.share(lab, drop))
        null = np.array(null)
        return obs, np.nanmean(null), (1 + np.sum(null >= obs - 1e-9)) / (n + 1)


rng = np.random.default_rng(2547)
named, why = name_files()
rows = build(named)
S = Score(rows)
true = [b[1] for b in S.day]
D = S.dives(true)
print("A. The planned score")
print(dict(why), "| named", len(named))
print("past the gate", len(rows), "| scored", len(D), "| whales", len({rows[d[0]][:2] for d in D}), "| whale-days", len({S.at[d[0]] for d in D}),
      "| dates", len({rows[d[0]][2] for d in D}))
print("named right %.3f, shuffled %.3f, p %.4f (10000 shuffles)" % S.test(10000, rng))
print("same, a whale never twice on one date: p %.4f" % S.test(5000, rng, strict=True)[2])
print("middle error %.4f" % st.median(d[2] for d in D), "| rule", dict(Counter(d[3] for d in D)))

ROUND = True
s = Score(build(named)); d = s.dives([b[1] for b in s.day]); o = s.test(5000, rng)
print("intervals rounded to 0.01 ms first: dives %d right %.3f p %.4f" % (len(d), o[0], o[2]), "| rule", dict(Counter(x[3] for x in d)))
ROUND = False

print("B. Planned side lines, 'within 0.1 ms' exact and inclusive")
for lab, s in (("gate 0.3", Score(build(named, .3))), ("gate 0.5", Score(build(named, .5))), ("no gate", Score(build(named, 0))),
               ("same year", Score(rows, True)), ("autocorrelation", Score(build(named, .4, 2)))):
    o = s.test(20000 if lab == "gate 0.3" else 5000, rng); d = s.dives([b[1] for b in s.day])
    print(f"{lab:16s} dives {len(d)} right {o[0]:.3f} shuffled {o[1]:.3f} p {o[2]:.4f}", dict(Counter(x[3] for x in d)))

print("C. Leave one out as test cases, with p (3000 shuffles, 20000 for families)")
for lab, i in (("whale", 1), ("family", 0), ("date", 2)):
    for w in sorted({rows[d[0]][i] for d in D}, key=str):
        o = S.test(20000 if lab == "family" else 3000, rng, drop=lambda r: r[i] == w)
        print(f"without {lab} {w}: right {o[0]:.3f} shuffled {o[1]:.3f} p {o[2]:.4f}")

print("D. How alike are the whales of one family? Clicks of the table against codas credited to tag wearers (S19A)")
tag = defaultdict(lambda: defaultdict(list))
for r in csv.DictReader(open(codas)):
    if r["Focal"] in ("1", "1.0") and r["IDN"].strip():
        x = [float(r["IPI%d" % i]) for i in range(1, 41) if r.get("IPI%d" % i) not in (None, "")]
        x = [a for a in x if 2 <= a <= 6]
        if x:
            tag[str(int(float(r["IDN"])))][r["Tag"]].append(st.median(x))
click = defaultdict(list)
for r in rows:
    click[r[0], r[1]].append(r[3])
ss = [0, 0, 0]
for f in sorted({k[0] for k in click}):
    both = [(w, st.median(v), st.median(st.median(t) for t in tag[w].values())) for (g, w), v in sorted(click.items()) if g == f and w in tag]
    print(f, [(w, round(float(a), 3), round(float(b), 3)) for w, a, b in both], end=" ")
    if len(both) > 1:
        a, b = st.stdev(x[1] for x in both), st.stdev(x[2] for x in both)
        print("| spread clicks %.3f codas %.3f" % (a, b), end="")
        ss[0] += a * a * (len(both) - 1); ss[1] += b * b * (len(both) - 1); ss[2] += len(both) - 1
    print()
print("pooled over the same whales: clicks %.3f, codas %.3f ms" % ((ss[0] / ss[2]) ** .5, (ss[1] / ss[2]) ** .5))
ALIKE = (ss[0] / ss[2]) ** .5, (ss[1] / ss[2]) ** .5

print("E. The 2015 clock: names when another whole-minute shift is taken")
for off in (178, 180, 182, 183):
    n, _ = name_files(off); r = build(n); s = Score(r); d = s.dives([b[1] for b in s.day])
    y = [k for k in n if k[1].startswith("D15")]
    o = s.test(1500, rng)
    print(off, "min: named in 2015", len(y), "| other name than at 180:", sum(k in named and named[k][0] != n[k][0] for k in y),
          "| dives", len(d), "right %.3f p %.3f" % (o[0], o[2]), "| J 2015:", "%g of %d" % (sum(x[1] for x in d if r[x[0]][0] == "J" and r[x[0]][2].year == 2015), sum(r[x[0]][0] == "J" and r[x[0]][2].year == 2015 for x in d)))
for y in (2015, 2016):
    print(y, "first click after the tail, s: quartiles", [round(x) for x in np.percentile([v[2] for v in named.values() if v[1].year == y], [25, 50, 75])])

print("F. Jocasta (5987), every named file:", [(peak(k)[0], round(peak(k)[2], 2), "in" if peak(k)[1] >= 20 and peak(k)[2] >= .4 else "fails the gate") for k, v in sorted(named.items(), key=lambda a: a[1][1]) if v[0] == "5987"])

print("G. Power on made-up whales (200 rounds, 199 shuffles; noise .03, 10% bad readings)")
keep = S.v
for lab, sd, drift in (("tight, spread 0.27 (plan)", .27, .02), ("tight, spread of the clicks", .105, .02), ("loose 0.10, spread 0.27 (plan)", .27, .10),
                       ("loose 0.10, spread of the clicks", .105, .10), ("loose 0.15, spread of the clicks", .105, .15)):
    p, sh, rr = [], [], Counter()
    for _ in range(200):
        own = {b[:2]: 3.1 + sd * rng.normal() for b in S.day}
        day = [own[b[:2]] + drift * rng.normal() for b in S.day]
        S.v = [rng.uniform(2.1, 4.5) if rng.random() < .1 else day[a] + .03 * rng.normal() for a in S.at]
        o = S.test(199, rng); sh.append(o[0]); p.append(o[2]); rr.update(x[3] for x in S.dives(true))
    print(f"{lab:34s} right {np.mean(sh):.2f} | MARK {np.mean(np.array(p) <= .02):.2f} | rule per 32 dives", {k: round(v / 200, 1) for k, v in rr.items()}, flush=True)
S.v = keep

print("H. The table's sheets are not all one family. Units after the Social Unit column of Konrad and others 2018, GeneticData_byInd.xlsx, Zenodo 4932377: sheet F&U = F and U, sheet R holds TBB (5759) of unit S")
UNIT = {"5560": "F", "5722": "F", "5151": "U", "5562": "U", "6058": "U", "5759": "S"}
mid = defaultdict(dict)
for (f, w), v in click.items():
    mid[UNIT.get(w, f)][w] = st.median(v)
lone = {u: ["%s" % w for w in m if len(m) > 1 and min(abs(m[w] - m[x]) for x in m if x != w) >= .1 - 1e-9] for u, m in sorted(mid.items())}
print("whales at least 0.1 ms from every other of their own unit:", lone, "=", sum(map(len, lone.values())), "of", sum(len(m) for m in mid.values() if len(m) > 1))
v = [np.var(list(m.values()), ddof=1) for m in mid.values() if len(m) > 1]
print("spread inside a unit, units weighted alike: %.3f ms" % np.mean(v) ** .5)
s = Score([(UNIT.get(r[1], r[0]),) + r[1:] for r in rows]); d = s.dives([b[1] for b in s.day]); o = s.test(5000, rng)
print("planned score with candidates of the whale's own unit only: dives %d right %.3f shuffled %.3f p %.4f" % ((len(d),) + o), "| rule", dict(Counter(x[3] for x in d)))
print("sheet R, dives by whale:", {w: "%g of %d" % (sum(x[1] for x in D if rows[x[0]][1] == w), sum(rows[x[0]][1] == w for x in D)) for w in ("5731", "5732", "5759")})
