#!/usr/bin/env python3
"""T-2547 photo-names: does the pulse interval name the whale that a photograph shows?

Needs numpy and openpyxl. Usage (run with -I):
  names.py join  IPI_dataset.xlsx PHOTOS.xlsx           counts and clock check, no interval printed
  names.py sim   IPI_dataset.xlsx PHOTOS.xlsx           made-up whales on the real calendar
  names.py score IPI_dataset.xlsx PHOTOS.xlsx S19A.csv  the frozen score
"""
import collections, csv, datetime as dt, hashlib, re, sys
import numpy as np
import openpyxl

SHA = {
    "ipi": "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e",
    "pix": "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f",
}
SHIFT_MIN = {2015: -180, 2016: 0}      # recorder clock to camera clock, whole minutes
NEAR = 240                             # s: a fluke this near the start of the file counts
LAG = (30, 420)                        # s from fluke to first listed click
LO, HI, BW, STEP = 2.0, 6.0, 0.05, 0.005   # ms: range, smoothing, grid of the mode
MIN_CLICKS, MIN_CONC = 20, 0.4         # quality gate: clicks, share within 0.1 ms of the mode
LIMIT, ALPHA = 0.05, 0.02                  # ms of the published naming rule; level of the first test
NPERM, NBOOT = 5000, 4000
DAY0 = {"103": 2016, "115": 2016, "133": 2016, "134": 2016, "106": 2014, "114": 2014, "119": 2014}


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def num(x):
    return float(x) if isinstance(x, (int, float)) else np.nan


def start_time(name):
    m = re.search(r"_(20\d{6})_(\d{6})", name)
    if m:
        return dt.datetime.strptime(m[1] + m[2], "%Y%m%d%H%M%S")
    m = re.search(r"_(\d{12})$", name)
    return dt.datetime.strptime("20" + m[1], "%Y%m%d%H%M%S") if m else None


def read_clicks(path):
    """first-click files of 2015 and 2016: (sheet, name) -> array [time, phase, cepstrum, autocorrelation]"""
    rec = collections.defaultdict(list)
    for ws in openpyxl.load_workbook(path, read_only=True, data_only=True):
        it = ws.iter_rows(values_only=True)
        next(it)
        for r in it:
            if r[0] in (2015, 2016) and str(r[1]).startswith("1"):
                rec[(ws.title, str(r[3]).strip())].append([num(x) for x in r[4:8]])
    return {k: np.array(sorted(v, key=lambda a: a[0]), float) for k, v in rec.items()}


def read_photos(path):
    rows = openpyxl.load_workbook(path, read_only=True, data_only=True).active.iter_rows(values_only=True)
    h = list(next(rows))
    c = {n: h.index(n) for n in ("DateTime", "Part", "Adults", "IDN")}
    day = collections.defaultdict(list)
    for r in rows:
        if "F" in str(r[c["Part"]]).upper():
            day[r[c["DateTime"]].date()].append((r[c["DateTime"]], str(r[c["IDN"]]), str(r[c["Adults"]])))
    return day


def join(clicks, photos):
    """name each file by the one whale photographed lifting its flukes; every file gets a reason"""
    out, why = {}, {}
    for k, a in clicks.items():
        s = start_time(k[1])
        t = s + dt.timedelta(minutes=SHIFT_MIN[s.year])
        near = [(x[1], (x[0] - t).total_seconds(), x[2]) for x in photos.get(t.date(), [])
                if abs((x[0] - t).total_seconds()) <= NEAR]
        ids = {x[0] for x in near}
        if not photos.get(t.date()):
            why[k] = "no photographs that day"
        elif not near:
            why[k] = "no fluke within 240 s"
        elif len(ids) > 1:
            why[k] = "two or more whales"
        elif not next(iter(ids)).isdigit():
            why[k] = "whale without a number"
        elif {x[2] for x in near} != {"1"}:
            why[k] = "more than one adult in the cluster"
        else:
            lag = a[0, 0] - max(x[1] for x in near)
            if not LAG[0] <= lag <= LAG[1]:
                why[k] = "clicks at the wrong time for this dive"
            else:
                why[k] = "named"
                out[k] = (next(iter(ids)), t.date(), lag)
    return out, why


def mode(x):
    x = np.asarray(x, float)
    x = x[(x >= LO) & (x <= HI)]
    if len(x) == 0:
        return np.nan, 0, 0.0
    g = np.arange(LO, HI + STEP / 2, STEP)
    m = g[np.exp(-0.5 * ((g[:, None] - x[None]) / BW) ** 2).sum(1).argmax()]
    return float(m), len(x), float(np.mean(np.abs(x - m) <= 0.1))


def cases(clicks, named, col=1, conc=MIN_CONC):
    """list of (family sheet, whale, date, value) that pass the gate"""
    rows = []
    for k, (w, d, _) in sorted(named.items()):
        m, n, c = mode(clicks[k][:, col])
        if n >= MIN_CLICKS and c >= conc:
            rows.append((k[0], w, d, m, k[1]))
    return rows


class Design:
    """queries and their candidates, from families, whales and dates only"""

    def __init__(self, rows, same_year=False):
        self.fam = [r[0] for r in rows]
        self.who = [r[1] for r in rows]
        self.day = [r[2] for r in rows]
        self.n = len(rows)
        self.same_year = same_year
        self.block = [(r[0], r[1], r[2]) for r in rows]           # one whale on one day

    def outcome(self, val, who=None):
        """per query: hit (1, 0 or nan), candidates, error to own reference, rule outcome"""
        who = who or self.who
        res = []
        for i in range(self.n):
            ref = collections.defaultdict(list)
            for j in range(self.n):
                if self.fam[j] == self.fam[i] and self.day[j] != self.day[i]:
                    if not self.same_year or self.day[j].year == self.day[i].year:
                        ref[who[j]].append(val[j])
            if who[i] not in ref or len(ref) < 2:
                res.append((np.nan, len(ref), np.nan, "")); continue
            dist = {w: abs(val[i] - np.median(v)) for w, v in ref.items()}
            best = min(dist.values())
            ties = [w for w in dist if dist[w] <= best + 1e-9]
            hit = (who[i] in ties) / len(ties)
            order = sorted(dist.items(), key=lambda a: a[1])
            if order[0][1] <= 0.05 + 1e-9 and order[1][1] >= 0.1 - 1e-9:
                rule = "right" if order[0][0] == who[i] else "wrong"
            else:
                rule = "refused"
            res.append((hit, len(ref), val[i] - np.median(ref[who[i]]), rule))
        return res

    def share(self, val, who=None):
        """hits averaged inside a whale-day, then over whale-days"""
        res = self.outcome(val, who)
        d = collections.defaultdict(list)
        for b, r in zip(self.block, res):
            if not np.isnan(r[0]):
                d[b].append(r[0])
        v = np.array([np.mean(x) for x in d.values()])
        return (v.mean() if len(v) else np.nan), v, list(d)

    def shuffled(self, rng):
        """move whale names between whale-days of one family and one year"""
        new = {}
        for f in sorted({(b[0], b[2].year) for b in self.block}):
            bl = sorted({b for b in self.block if (b[0], b[2].year) == f}, key=str)
            nm = [b[1] for b in bl]
            for b, j in zip(bl, rng.permutation(len(bl))):
                new[b] = nm[j]
        return [new[b] for b in self.block]


def interval(groups, stat, rng, nboot=NBOOT):
    """5% and 95% points when whole whales are drawn again, each with all its dives"""
    g = [np.asarray(x, float) for x in groups]
    b = [stat(np.concatenate([g[i] for i in rng.integers(0, len(g), len(g))])) for _ in range(nboot)]
    return [float(x) for x in np.percentile(b, [5, 95])]


def verdict(des, val, rng, nperm=NPERM, nboot=NBOOT):
    t, v, bl = des.share(val)
    null = np.array([des.share(val, des.shuffled(rng))[0] for _ in range(nperm)])
    p = (1 + np.sum(null >= t - 1e-12)) / (nperm + 1)
    hit, err = collections.defaultdict(list), collections.defaultdict(list)
    for x, k in zip(v, bl):
        hit[k[:2]].append(x)
    for k, r in zip(des.block, des.outcome(val)):
        if not np.isnan(r[0]):
            err[k[:2]].append(abs(r[2]))
    med = float(np.median(np.concatenate([np.array(x) for x in err.values()])))
    hr = interval(hit.values(), np.mean, rng, nboot)
    er = interval(err.values(), np.median, rng, nboot)
    a = "MARK" if p <= ALPHA else "NO MARK SHOWN"
    b = "HOLDS" if er[1] <= LIMIT else "DRIFTS" if er[0] > LIMIT else "OPEN"
    return dict(share=round(float(t), 3), share_range=np.round(hr, 3).tolist(), shuffled=round(float(np.nanmean(null)), 3), p=round(float(p), 4),
                error=round(med, 4), error_range=np.round(er, 4).tolist(), days=len(v), A=a, B=b)


def made_up(des, rng, between, noise, drift, famday, bad, year=0.0, swap=0.0):
    """invented intervals on the real calendar; swap = files that hold another whale of the family"""
    true, wd, fd, fy = {}, {}, {}, {}
    for f, w in zip(des.fam, des.who):
        true.setdefault((f, w), 3.1 + between * rng.normal())
    val = np.zeros(des.n)
    for i in range(des.n):
        f, d = des.fam[i], des.day[i]
        w = (f, des.who[i])
        if rng.random() < swap:
            w = [x for x in true if x[0] == f and x != w][rng.integers(sum(x[0] == f for x in true) - 1)]
        wd.setdefault((w, d), drift * rng.normal())
        fd.setdefault((f, d), famday * rng.normal())
        fy.setdefault((f, d.year), year * rng.normal())
        val[i] = true[w] + wd[(w, d)] + fd[(f, d)] + fy[(f, d.year)] + noise * rng.normal()
        if rng.random() < bad:
            val[i] = rng.uniform(2.1, 4.5)
    return val


WORLDS = [  # between, noise, drift, family-day, bad readings, year, swapped
    ("no mark", (0, .03, .05, .05, .10)),
    ("no mark, a family's day alike", (0, .02, .02, .15, .10)),
    ("no mark, each whale's day alike", (0, .02, .15, 0, .10)),
    ("no mark, recorder differs by year", (0, .03, .03, 0, .05, .15)),
    ("tight mark, clean", (.27, .02, .01, 0, 0)),
    ("tight mark, 10% bad", (.27, .03, .02, 0, .10)),
    ("tight mark, sizes twice as alike", (.13, .03, .02, 0, .10)),
    ("drift at the limit (0.055)", (.27, .03, .055, 0, .10)),
    ("loose mark (0.10)", (.27, .03, .10, 0, .10)),
    ("loose mark (0.15)", (.27, .03, .15, 0, .10)),
    ("artefact: 30% hold another whale", (.27, .03, .02, 0, .05, 0, .30)),
]


def main():
    what = sys.argv[1]
    assert sha(sys.argv[2]) == SHA["ipi"] and sha(sys.argv[3]) == SHA["pix"], "different file version"
    clicks, photos = read_clicks(sys.argv[2]), read_photos(sys.argv[3])
    named, why = join(clicks, photos)
    rows = cases(clicks, named)
    des = Design(rows)
    if what == "join":
        for y in (2015, 2016):
            print(y, dict(collections.Counter(w for k, w in why.items() if start_time(k[1]).year == y)))
        ok = [i for i, r in enumerate(des.outcome(np.zeros(des.n))) if r[1] and not np.isnan(r[0])]
        print("pass the gate", len(rows), "| can be scored", len(ok), "| whales", len({des.block[i][:2] for i in ok}),
              "| whale-days", len({des.block[i] for i in ok}), "| dates", len({des.day[i] for i in ok}))
        print(collections.Counter(des.fam[i] for i in ok), "candidates",
              collections.Counter(des.outcome(np.zeros(des.n))[i][1] for i in ok))
        for c in (0.0, 0.3, 0.5):
            r = cases(clicks, named, conc=c); d = Design(r)
            z = [x for x in d.outcome(np.zeros(d.n)) if not np.isnan(x[0])]
            print("gate", c, "pass", len(r), "scored", len(z))
        # clock: files that start 0-60 s after a fluke, for every shift of 20 s
        for y in (2015, 2016):
            st = [start_time(k[1]) + dt.timedelta(seconds=(a[0, 0] if y == 2015 else 0)) for k, a in clicks.items() if start_time(k[1]).year == y]
            res = []
            for o in range(-6 * 3600, 6 * 3600 + 1, 20):
                n = sum(any(0 <= (s + dt.timedelta(seconds=o) - x[0]).total_seconds() < 60
                            for x in photos.get((s + dt.timedelta(seconds=o)).date(), [])) for s in st)
                res.append((n, o))
            top = max(res); far = max(r for r in res if abs(r[1] - top[1]) > 300)
            print("clock", y, "files", len(st), "best", top, "best more than 5 min away", far)
    elif what == "sim":
        rng = np.random.default_rng(20261224)
        n = int(sys.argv[4]) if len(sys.argv) > 4 else 200
        pick = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else range(len(WORLDS))
        for name, w in (WORLDS[i] for i in pick):
            c, sh, er = collections.Counter(), [], []
            for _ in range(n):
                r = verdict(des, made_up(des, rng, *w), rng, 199, 400)
                c["p<=.05"] += r["p"] <= .05; c["p<=.02"] += r["p"] <= .02; c[r["B"]] += 1; sh.append(r["share"]); er.append(r["error"])
            print(f"{name:36s} share right {np.mean(sh):.2f} error {np.mean(er):.3f} |", *[f"{k} {c[k] / n:.3f}" for k in ("p<=.05", "p<=.02", "HOLDS", "DRIFTS", "OPEN")], flush=True)
    elif what == "score":
        rng = np.random.default_rng(1)
        val = np.array([r[3] for r in rows])
        print("PRIMARY", verdict(des, val, rng))
        res = des.outcome(val)
        print("| family | whale | date | file | IPI ms | candidates | right | minus own reference | rule |")
        for r, o in zip(rows, res):
            print("|", " | ".join([r[0], r[1], str(r[2]), r[4], f"{r[3]:.3f}", str(o[1]), str(o[0]), f"{o[2]:+.3f}", o[3]]), "|")
        e = np.abs([o[2] for o in res if not np.isnan(o[2])])
        print("own error: median %.3f, within .05 %.2f, within .10 %.2f, beyond .20 %.2f" % (np.median(e), np.mean(e <= .05 + 1e-9), np.mean(e <= .1 + 1e-9), np.mean(e > .2)))
        print("rule", collections.Counter(o[3] for o in res if o[3]))
        half = []
        for r in rows:
            x = clicks[(r[0], r[4])][:, 1]; x = x[(x >= LO) & (x <= HI)]; h = len(x) // 2
            half.append(abs(mode(x[:h])[0] - mode(x[h:])[0]))
        print("two halves of one file: median %.3f, within .05 %.2f, within .10 %.2f" % (np.median(half), np.mean(np.array(half) <= .05 + 1e-9), np.mean(np.array(half) <= .1 + 1e-9)))
        for lab, rr, sy in (("gate 0.3", cases(clicks, named, conc=.3), False), ("gate 0.5", cases(clicks, named, conc=.5), False),
                            ("no gate on shape", cases(clicks, named, conc=0), False), ("references of the same year", rows, True),
                            ("autocorrelation", cases(clicks, named, 3), False),
                            ("2016 only", [r for r in rows if r[2].year == 2016], False), ("2015 only", [r for r in rows if r[2].year == 2015], False)):
            d = Design(rr, sy); v = np.array([r[3] for r in rr])
            o = [x for x in d.outcome(v) if not np.isnan(x[0])]
            print("PLANNED SIDE", lab, "scored", len(o), verdict(d, v, rng, 999, 2000) if len(o) > 4 else "", collections.Counter(x[3] for x in o))
        codas(sys.argv[4], rows)


def codas(path, rows):
    """do the codas credited to a tag's wearer fit the clicks of that named whale?"""
    tag = collections.defaultdict(list); who = {}; seen = collections.Counter()
    for r in csv.DictReader(open(path)):
        if r["Focal"] not in ("1", "1.0") or not r["IDN"].strip():
            continue
        v = [float(r[f"IPI{i}"]) for i in range(1, 41) if r.get(f"IPI{i}") not in (None, "", "0", "0.0")]
        v = [x for x in v if LO <= x <= HI]
        if v:
            tag[r["Tag"]].append(np.median(v)); who[r["Tag"]] = str(int(float(r["IDN"])))
    fam = {}
    for r in rows:
        fam[r[1]] = r[0]
    print("| tag | wearer | codas | coda IPI | wearer's clicks, other days | difference | nearest in family | candidates |")
    for t, v in sorted(tag.items()):
        num_ = re.match(r"sw(\d{3})", t)[1]
        day = dt.date(DAY0.get(num_, 2015), 1, 1) + dt.timedelta(int(num_) - 1)
        w = who[t]
        if w not in fam:
            print("|", t, "|", w, "|", len(v), "| | no named dive | | | |"); continue
        ref = collections.defaultdict(list)
        for r in rows:
            if r[0] == fam[w] and r[2] != day:
                ref[r[1]].append(r[3])
        m = float(np.median(v))
        if w not in ref:
            print("|", t, "|", w, "|", len(v), f"| {m:.3f} | no named dive on another day | | | |"); continue
        dist = {x: abs(m - np.median(y)) for x, y in ref.items()}
        print("|", t, "|", w, "|", len(v), f"| {m:.3f} | {np.median(ref[w]):.3f} | {m - np.median(ref[w]):+.3f} |", min(dist, key=dist.get), "|", len(ref), "|")


if __name__ == "__main__":
    main()
