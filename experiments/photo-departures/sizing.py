"""How strong is the listener test on photographed departures that T-2023 left unrun? It stays unrun: every departure is first moved to a random time.

python3 -I sizing.py PHOTOGRAPHS S19A DIVES DEPLOYMENTS      needs numpy. DIVES and DEPLOYMENTS are in this repository
"""
import csv, datetime, hashlib, html, re, sys, zipfile
from collections import Counter, defaultdict
from multiprocessing import Pool
import numpy as np

SHA = ["10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"]
DIVE = {"F", "NNF", "ESCF", "FF", "ESF", "SLOWF", "NN1F", "NN2F", "FFF", "NNF FCF", "NNFFCF"}   # photograph codes of a dive (T-2511)
hms = lambda s: sum(int(x) * m for x, m in zip(s.split(":"), (3600, 60, 1)))
YEAR = {"106": 2014, "114": 2014, "119": 2014, "061": 2015, "078": 2015, "085": 2015, "090": 2015, "091": 2015, "097": 2015, "100": 2015, "133": 2016, "134": 2016}
day = lambda t: (datetime.date(YEAR[t[2:5]], 1, 1) + datetime.timedelta(int(t[2:5]) - 1)).isoformat()
# second 0 of each tag on the camera clock. On 2, 19 and 26 March 2015: on the camera that reads later
ZERO = {"sw106a": hms("10:50:17"), "sw106b": hms("14:25:14"), "sw114a": hms("12:00:31"), "sw114b": hms("13:11:59"), "sw119a": hms("10:09:06"), "sw119b": hms("10:40:15"), "sw061b": hms("11:19:46"),
        "sw078a": hms("8:47:19"), "sw078b": hms("8:47:19") + 1224.22, "sw078c": hms("8:47:19") + 2466.84, "sw085a": hms("8:52:24"), "sw090a": hms("8:54:07"), "sw090b": hms("9:18:17"),
        "sw091a": hms("9:33:56"), "sw091b": hms("10:07:26"), "sw097a": hms("11:56:33"), "sw100a": hms("8:08:32"), "sw100b": hms("8:54:24"),
        "sw133a": hms("9:46:51"), "sw133b": hms("9:46:51") + 109.3, "sw134a": hms("12:00:44")}
GAP = {"2015-03-02": 149, "2015-03-19": 155, "2015-03-26": 155}     # seconds by which the other camera of these days reads early
L, STEPS = 900, 180                                                   # seconds of record needed before a departure; places tried in the comparison
# how often a whale leaves within 1 minute of the last coda, and 1 to 5 minutes after it, against more than 5 minutes after it. T-1606's 18 rests give 0.115 (0.017 to 0.457), see rests.py
EFFECT = {"no effect": (1, 1), "x0.28": (.28, .28), "0 in last min, x0.28 to 5 min": (0, .28), "x0.5": (.5, .5),
          "x0.115, as T-1606": (.115, .115), "x0.017, its low end": (.017, .017), "x0.457, its high end": (.457, .457)}
SHOW = [0, 4, 5, 6, 2, 1, 3]                                          # order of the rows. The position in EFFECT sets the seed


def sheet(path):
    z = zipfile.ZipFile(path); text = lambda n: z.read(n).decode("utf-8"); head = None
    words = [html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>", s))) for s in re.findall(r"<si>(.*?)</si>", text("xl/sharedStrings.xml"), re.S)]
    for r in re.findall(r"<row[^>]*?>(.*?)</row>", text("xl/worksheets/sheet1.xml"), re.S):
        cell = {}
        for c, a, b in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', r, re.S):
            v = re.search(r"<v>([^<]*)</v>", b or "")
            if v:
                cell[c] = words[int(v.group(1))] if 't="s"' in a else v.group(1)
        if head is None:
            head = cell; continue
        q = {head[c]: v for c, v in cell.items() if c in head}; t = round(float(q["DateTime"]) * 86400)
        yield dict(day=(datetime.date(1899, 12, 30) + datetime.timedelta(t // 86400)).isoformat(), s=t % 86400, whale=q.get("IDN", ""), part=q.get("Part", "").upper(), cls=q.get("Class", "").upper(), cluster=q.get("Cluster", ""))


def load(photographs, codas, dives, deployments):
    for p, h in zip((photographs, codas), SHA):
        assert hashlib.sha256(open(p, "rb").read()).hexdigest() == h, p
    D = defaultdict(lambda: dict(codas=[], span=[], dive=[], wearer=set(), photo=[])); own = defaultdict(Counter)
    for r in csv.DictReader(open(codas, encoding="utf-8-sig")):
        if r["Tag"] in ZERO:
            f = r["Focal"] not in ("", "0", "0.0"); D[day(r["Tag"])]["codas"].append((ZERO[r["Tag"]] + float(r["TsTo"]), f)); own[r["Tag"]][r["IDN"]] += f
    who = {t: c.most_common(1)[0][0] for t, c in own.items() if sum(c.values())}
    for t, w in who.items():
        D[day(t)]["wearer"].add(w)
    for r in csv.DictReader(open(deployments)):
        t = "sw" + r["tag"].split("_")[1]
        if t in ZERO:
            D[day(t)]["span"].append((ZERO[t] + float(r["on_whale_s"]), ZERO[t] + float(r["off_whale_s"])))
    for r in csv.DictReader(open(dives)):
        t = "sw" + r["tag"].split("_")[1]
        if t in ZERO:
            D[day(t)]["dive"].append((ZERO[t] + float(r["start_s"]), t, float(r["max_depth_m"])))
    for r in sheet(photographs):
        if r["day"] in D and r["part"] in DIVE and r["cls"] in ("A", "AA") and r["whale"] not in ("", "0"):
            D[r["day"]]["photo"].append(r)
    return D, who


def groups(D, d):
    """Photographs of one whale at most 20 s apart are one dive."""
    G = []
    for r in sorted(D[d]["photo"], key=lambda r: (r["whale"], r["s"])):
        if G and G[-1]["whale"] == r["whale"] and r["s"] - G[-1]["end"] <= 20:
            G[-1]["end"] = r["s"]
        else:
            G.append(dict(whale=r["whale"], s=r["s"], end=r["s"], cluster=r["cluster"], cam=None, twin=False))
    return G


def departures(D, d, cameras=True):
    """(whale, possible seconds) for each photographed dive. Two seconds where the camera is not known."""
    G, b = groups(D, d), GAP.get(d) if cameras else None
    if not b:
        return [(g["whale"], [g["s"]]) for g in G]
    for g in G:                                                       # 1. a tagged whale dives 0 to 10 s before its photograph
        if g["whale"] in D[d]["wearer"]:
            late, early = (any(0 <= g["s"] + x - s <= 10 for s, *_ in D[d]["dive"]) for x in (0, b))
            if late != early:
                g["cam"] = "late" if late else "early"
    for g in G:                                                       # 2. both cameras took one dive
        for h in G:
            if g["whale"] == h["whale"] and abs(h["s"] - g["s"] - b) <= 6:
                g["cam"], h["cam"], g["twin"] = "early", "late", True
    known = [g for g in G if g["cam"]]
    for g in G:                                                       # 3. within a minute of a photograph of 1 or 2 in the same cluster
        near = {h["cam"] for h in known if h["cluster"] == g["cluster"] and abs(h["s"] - g["s"]) <= 60}
        if not g["cam"] and len(near) == 1:
            g["cam"] = near.pop()
    return [(g["whale"], {"early": [g["s"] + b], "late": [g["s"]], None: [g["s"], g["s"] + b]}[g["cam"]]) for g in G if not g["twin"]]


def events(D, d, cameras=True):
    """Whales that leave at most 120 s after the first are one event: (its possible seconds, whales, within 120 s of a dive of a tagged whale)."""
    out = []
    for w, t in sorted((x for x in departures(D, d, cameras) if x[0] not in D[d]["wearer"]), key=lambda x: x[1][0]):
        if out and t[0] - out[-1][0][0] <= 120:
            out[-1][1].append(w)
        else:
            out.append((t, [w]))
    return [(t, w, any(abs(s - x) <= 120 for s in t for x, *_ in D[d]["dive"])) for t, w in out if all(any(a + L <= s <= b for a, b in D[d]["span"]) for s in t)]


class World:
    """Departures at random seconds of the same tag records, with a planted rule for leaving."""
    def __init__(self, D, seed):
        self.rng = np.random.default_rng(seed); g = (np.arange(STEPS) + .5) / STEPS
        self.turn, self.back = g * L, np.concatenate([[0], g * (L - 300)])
        self.span = {d: [(a + L, b) for a, b in D[d]["span"] if b - a > L] for d in D}
        self.codas = {(d, o): np.sort([c for c, f in D[d]["codas"] if f or not o]) for d in D for o in (False, True)}

    def silence(self, d, own, s):
        """Seconds since the last coda at second s, then by chance: turned (the codas of the last 15 minutes go round in a ring)
        and earlier (the same question at earlier moments of these 15 minutes, looking back 5 minutes). None if there are no codas."""
        c = self.codas[d, own]; c = c[(c > s - L) & (c <= s)]
        if not len(c):
            return None
        e = s - self.back; i = np.searchsorted(c, e, side="right") - 1
        return s - c[-1], ((s - c[:, None] + self.turn) % L).min(0), np.where(i >= 0, e - c[np.maximum(i, 0)], L)[1:]

    def draw(self, cases, own, effect):
        out = []
        for d, n in cases:
            a = self.span[d]; w = np.array([y - x for x, y in a])
            while True:
                x, y = a[self.rng.choice(len(a), p=w / w.sum())]; t = self.rng.uniform(x, y); q = self.silence(d, own, t)
                since = q[0] if q else L
                if self.rng.random() < (effect[0] if since < 60 else effect[1] if since < 300 else 1):
                    break
            out.append(([q] + ([self.silence(d, own, t + GAP[d] * self.rng.choice([-1, 1]))] if n == 2 else []), n))
        return out

    def p(self, W, places=400):
        """One-sided p for as few codas before leaving, for each way of scoring."""
        real, null = np.zeros(len(SCORE)), np.zeros((len(SCORE), places))
        for q, n in W:
            j = self.rng.integers(0, STEPS, places)
            for s in filter(None, q):
                for i, (way, f) in enumerate(SCORE.values()):
                    real[i] += f(np.array(s[0])) / n; null[i] += f(s[way][j]) / n
        return (1 + (null <= real[:, None] + 1e-9).sum(1)) / (places + 1)

    def power(self, cases, own, effect, tries):
        return np.mean([self.p(self.draw(cases, own, effect)) <= .05 for _ in range(tries)], 0)


SCORE = {"5 min, turned": (1, lambda s: s < 300), "5 min": (2, lambda s: s < 300), "1 min": (2, lambda s: s < 60), "length of silence": (2, lambda s: -np.minimum(s, 300) / 300)}


def tie(path, a="sw133a", b="sw133b", near=.02):
    """Codas of equal rhythm on two tags: the difference in tag time at which most pairs agree within 0.2 s."""
    T = defaultdict(list)
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        if r["Tag"] in (a, b):
            T[r["Tag"]].append((float(r["TsTo"]), [float(r[k]) for k in r if k.startswith("ICI") and r[k] not in ("", "0", "0.0", "NaN")]))
    x = np.sort([s - t for s, p in T[a] for t, q in T[b] if p and len(p) == len(q) and max(abs(u - v) for u, v in zip(p, q)) < near])
    n = np.array([((x >= v) & (x <= v + .2)).sum() for v in x]); i = n.argmax(); far = n[abs(x - x[i]) > 5].max()
    return np.median(x[(x >= x[i]) & (x <= x[i] + .2)]), n[i], far


def ready(argv):
    global DATA
    DATA = load(*argv)[0]


def cell(job):
    seed, cases, own, effect, tries, extra = job; w = World(DATA, seed)
    if not extra:
        return w.power(cases, own, EFFECT[effect], tries)
    return np.mean([w.power(cases + [cases[k] for k in w.rng.permutation(len(cases))[:extra]], own, EFFECT[effect], 1) for _ in range(tries)], 0)   # other days are added in every try


if __name__ == "__main__":
    D, who = load(*sys.argv[1:5]); tries = 2000; sets = {}
    print("12 May 2016, from sounds on both tags: 133b began %.1f s after 133a (%d pairs of codas agree within 0.2 s, at most %d at any other shift)\n" % tie(sys.argv[2]))
    print("Photographs of tagged whales against the start of their dives, with the clocks used here. Lag: seconds from the start of the dive")
    total = np.zeros(3, int)
    for t, whale in sorted(who.items()):
        d = day(t); a = [(s, m) for s, k, m in D[d]["dive"] if k == t]; end = max(y for x, y in D[d]["span"]); lag = []
        for g in groups(D, d):
            if g["whale"] == whale and a and min(a)[0] - 60 <= g["s"] <= end:
                lag.append(min(((g["s"] + c - s, m) for c in (0, GAP.get(d, 0)) for s, m in a), key=lambda v: abs(v[0] - 4)))
        fit = [(x, m) for x, m in lag if 0 <= x <= 10]; total += [len(fit), len(lag), sum(m < 100 for _, m in fit)]
        print(f"{d}  {t}  {len(fit)} of {len(lag)}  " + ", ".join(f"{x:.0f}" + (f" (only {m:.0f} m)" if m < 100 else "") for x, m in fit))
    print("all: %d of %d fit, %d of them dives to less than 100 m" % tuple(total))
    print("\nPhotographed departures of whales without a tag, 15 minutes of tag record before each\n")
    print("day         tags  codas  events  within 2 min of a tagged whale's dive  camera not known  left: one time, two times")
    for d in sorted(D):
        e = events(D, d); new = [len(t) for t, _, j in e if not j]
        print(f"{d}  {len(D[d]['span']):4d}  {len(D[d]['codas']):5d}  {len(e):6d}  {sum(j for *_, j in e):38d}  {sum(len(t) == 2 for t, *_ in e):16d}  {new.count(1):14d}, {new.count(2)}")
    for name, cam, new in (("one camera assumed, all", False, False), ("one camera assumed, new", False, True), ("cameras told apart, all", True, False), ("cameras told apart, new", True, True)):
        sets[name] = [(d, len(t)) for d in sorted(D) for t, _, j in events(D, d, cam) if not (new and j)]
    print("\nnew: no tagged whale dives within 2 minutes. Events:", ", ".join(f"{k} {len(v)}" for k, v in sets.items()))
    print(f"\nShare of {tries} made-up samples with p up to .05")
    print(f"{'sample':26s}{'codas':8s}{'planted':32s}" + "".join(f"{k:>19s}" for k in SCORE))
    names = list(EFFECT); one = [(d, 1) for d, _ in sets["cameras told apart, new"]]
    rows = [(name, own, j) for name in sets for own in (False, True) for j in SHOW]
    jobs = [(100 * list(sets).index(name) + 10 * own + j, sets[name], own, names[j], tries, 0) for name, own, j in rows]
    more = [(m, j) for m in (1, 2, 3, 4) for j in SHOW]; jobs += [(900 + 10 * m + j, one * m, False, names[j], 1000, 0) for m, j in more]
    few = [(n, j) for n in (60, 70, 80) for j in (4, 1)]; jobs += [(1000 + 10 * n + j, one, False, names[j], 2000, n - len(one)) for n, j in few]
    with Pool(6, ready, (sys.argv[1:5],)) as pool:
        out = pool.map(cell, jobs, 1)
    for (name, own, j), r in zip(rows, out):
        print(f"{name:26s}{'wearer' if own else 'all':8s}{names[j]:32s}" + "".join(f"{x:19.2f}" for x in r))
    print("\nIf there were more events like the new ones, each with one known time. Codas of all whales, 5 min, against earlier moments (turned)")
    for (m, j), r in sorted(zip(more + [(n / len(one), j) for n, j in few], out[len(rows):]), key=lambda v: (v[0][0], SHOW.index(v[0][1]))):
        print(f"{round(len(one) * m):4d} events  {names[j]:32s}{r[1]:.2f} ({r[0]:.2f})")
