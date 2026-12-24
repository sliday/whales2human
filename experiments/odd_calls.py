"""Does an unfamiliar call come back the same day? Plan: odd-calls-plan.md."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import os
import pathlib
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

SHA = {"pacific": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "dominica": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
       "caribbean": "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
       "mediterranean": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"}
SCORED = range(4, 11)


def far(a, b):
    """Largest gap difference over the mean gap of the two calls, for every pair of rows."""
    out = np.empty((len(a), len(b)))
    for s in range(0, len(a), 256):
        x = a[s:s + 256]
        out[s:s + 256] = np.abs(x[:, None] - b).max(2) / ((x.mean(1)[:, None] + b.mean(1)) / 2)
    return out


def sheet(raw, name):
    """Rows of one sheet of a workbook as dictionaries, by the standard library."""
    import re
    import zipfile
    from xml.etree import ElementTree
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    z = zipfile.ZipFile(io.BytesIO(raw))
    words = ["".join(t.text or "" for t in e.iter(ns + "t")) for e in ElementTree.fromstring(z.read("xl/sharedStrings.xml"))]
    names = [e.get("name") for e in ElementTree.fromstring(z.read("xl/workbook.xml")).iter(ns + "sheet")]
    head = None
    for _, row in ElementTree.iterparse(z.open(f"xl/worksheets/sheet{names.index(name) + 1}.xml")):
        if row.tag != ns + "row":
            continue
        got = {re.sub(r"\d", "", c.get("r")): (words[int(c.find(ns + "v").text)] if c.get("t") == "s" else c.find(ns + "v").text)
               for c in row if c.find(ns + "v") is not None}
        row.clear()
        if head is None:
            head = got
        else:
            yield {head[k]: v for k, v in got.items() if k in head}


class Calls:
    def __init__(self, path, name, limit, deal=None, reading="code"):
        raw = pathlib.Path(path).read_bytes()
        if hashlib.sha256(raw).hexdigest() != SHA[name]:
            raise SystemExit(f"Expected the pinned {name} table from SOURCES.md")
        self.limit, rows = limit, []
        for r in sheet(raw, "FULL") if name == "caribbean" else csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
            if name == "caribbean":                 # 2005 to 2017 are the calls behind the Dominica table
                if 1996 <= int(r["Year"]) <= 2017:
                    continue
                n, date, clan, place, who = int(r["NumClicks"]), f"{int(r['Year'])}-{int(r['Month']):02}-{int(r['Day']):02}", r.get("LocName", "?"), r.get("LocName", "?"), "0"
            elif name == "mediterranean":
                n, date, clan, place, who = int(r["nclicks"]), f"{int(r['year'])}-{int(r['month']):02}-{int(r['day']):02}", r["loc"], r["loc"], "0"
            elif name == "pacific":
                n, date, clan, place, who = int(r["nclicks"]), r["date"], r["clan_name"], r["loc"], "0"
                if len(date) != 10:
                    continue
            else:
                d, m, y = r["Date"].replace("-", "/").split("/")
                n, date, clan, place = int(r["nClicks"]), f"{int(y)}-{int(m):02}-{int(d):02}", r["Clan"], r["Unit"]
                who = r["IDN"].strip() if r["IDN"].strip().isdigit() and r["IDN"].strip() != "9999" else "0"
            if not 3 <= n <= 11 or (name in ("dominica", "mediterranean") and n > 10):
                continue
            gaps = [float(r.get(f"ICI{k}") or 0) for k in range(1, n)]
            if min(gaps) > 0:
                rows.append((n, clan, place, date, gaps, who))
        if reading != "code":                    # after review: the plan speaks of calls of 4 to 10 clicks, the first program also loaded 3 and 11
            days = {r[3] for r in rows if r[0] in SCORED}
            rows = [r for r in rows if r[0] in SCORED or (reading == "dates" and r[3] in days)]
        half = {d: i % 2 for i, d in enumerate(sorted({r[3] for r in rows}))}
        if deal is not None:                     # another deal: neighbours still part, a coin says which half each gets
            coin = np.random.default_rng(deal).integers(0, 2, len(half) // 2 + 1)
            half = {d: int(i % 2 ^ coin[i // 2]) for i, d in enumerate(sorted(half))}
        cells = {c: i for i, c in enumerate(sorted({r[1:4] for r in rows}))}
        self.cells = list(cells)
        self.by = {}
        for n in range(3, 12):
            s = [r for r in rows if r[0] == n]
            if not s:
                continue
            b = {"g": np.array([r[4] for r in s]), "half": np.array([half[r[3]] for r in s]),
                 "cell": np.array([cells[r[1:4]] for r in s]), "who": np.array([r[5] for r in s])}
            b["odd"] = self.unfamiliar(b, b["g"], b["half"])
            self.by[n] = b
        self.clan = np.array([c[0] for c in self.cells])
        self.place = np.array(["|".join(c[:2]) for c in self.cells])
        self.year = np.array([c[2][:4] for c in self.cells])

    def unfamiliar(self, b, g, half):
        out = np.ones(len(g), bool)
        for h in (0, 1):
            at, other = np.flatnonzero(half == h), b["g"][b["half"] != h]
            if len(at) and len(other):
                out[at] = far(g[at], other).min(1) > self.limit
        return out

    def explained(self, n, g, cell):
        """One click removed from it or from a familiar call of the same day makes the two alike."""
        def cut(x):
            m = x.shape[1]
            return [x[:, 1:], x[:, :-1]] + [np.delete(np.where(np.arange(m) == k, x + np.roll(x, -1, 1), x), k + 1, 1) for k in range(m - 1)]
        out = np.zeros(len(g), bool)
        for m in (n - 1, n + 1):
            if m not in self.by:
                continue
            b = self.by[m]
            ok = ~b["odd"]
            y, yc = b["g"][ok], b["cell"][ok]
            for c in np.unique(cell):
                a, z = np.flatnonzero(cell == c), y[yc == c]
                if len(z):
                    for p in ([g[a]] if m > n else cut(g[a])):
                        for q in (cut(z) if m > n else [z]):
                            out[a] |= (far(p, q) <= self.limit).any(1)
        return out

    def real(self):
        return {n: (b["g"][b["odd"]], b["cell"][b["odd"]]) for n, b in self.by.items() if n in SCORED and not b["odd"].all()}

    def slips(self, rng, copied=0.):
        out = {}
        for n, b in self.by.items():
            if n not in SCORED or b["odd"].all():     # no usual call of this length to slip from
                continue
            at, known = np.flatnonzero(b["odd"]), np.flatnonzero(~b["odd"])
            parent = np.empty(len(at), int)
            for k, i in enumerate(at):
                own = known[b["cell"][known] == b["cell"][i]]
                if not len(own):
                    own = known[self.clan[b["cell"][known]] == self.clan[b["cell"][i]]]
                parent[k] = rng.choice(own if len(own) else known)
            g, todo, spread = b["g"][parent].copy(), np.arange(len(at)), .10
            while len(todo):
                new = b["g"][parent[todo]] * np.exp(spread * rng.normal(size=(len(todo), n - 1)))
                ok = self.unfamiliar(b, new, b["half"][at[todo]])
                g[todo[ok]] = new[ok]
                todo, spread = todo[~ok], spread + .05
            cell = b["cell"][at]
            if copied:
                for k in np.flatnonzero(rng.random(len(at)) < copied):
                    mates = np.flatnonzero(cell == cell[k])
                    mates = mates[mates != k]
                    if len(mates):
                        g[k] = g[rng.choice(mates)] * np.exp(.05 * rng.normal(size=n - 1))
            out[n] = g, cell
        return out

    def twins(self, odd, clean):
        """Kept calls: cell, number of clicks, and the list of alike pairs within clan and place."""
        cells, ns, left, right, start = [], [], [], [], 0
        where = []
        for n, (g, cell) in odd.items():
            keep = ~self.explained(n, g, cell) if clean else np.ones(len(g), bool)
            where += [(n, k) for k in np.flatnonzero(keep)]
            g, cell = g[keep], cell[keep]
            for p in np.unique(self.place[cell]) if len(cell) else ():
                a = np.flatnonzero(self.place[cell] == p)
                near = (far(g[a], g[a]) <= self.limit) & (np.abs(g[a][:, None] - g[a]).max(2) > .002 + 1e-9)
                i, j = np.nonzero(np.triu(near, 1))
                left.append(a[i] + start)
                right.append(a[j] + start)
            cells.append(cell)
            ns.append(np.full(len(cell), n))
            start += len(cell)
        self.where = where
        return np.concatenate(cells), np.concatenate(ns), np.concatenate(left), np.concatenate(right)

    def has(self, t, cell=None):
        c, _, i, j = t
        c = c if cell is None else cell
        out, same = np.zeros(len(c), bool), c[i] == c[j]
        out[i[same]] = out[j[same]] = True
        return out

    def shuffled(self, t, times, rng, year=False):
        """Shares with a twin after dates are shuffled inside clan, place and number of clicks."""
        cell, n = t[:2]
        key = np.array([f"{self.place[c]}|{k}|{self.year[c] if year else ''}" for c, k in zip(cell, n)])
        groups = [np.flatnonzero(key == k) for k in np.unique(key)]
        out = []
        for _ in range(times):
            c = cell.copy()
            for g in groups:
                c[g] = cell[rng.permutation(g)]
            out.append(self.has(t, c).mean())
        return np.array(out)


def world(args):
    path, name, limit, seed, copied, clean, reading = args
    c = Calls(path, name, limit, None, reading)
    out = []
    for s in seed:
        rng = np.random.default_rng(s)
        t = c.twins(c.slips(rng, copied), clean)
        h = c.has(t)
        clan = c.clan[t[0]]
        over = None
        if copied:
            over = (c.shuffled(t, 1000, rng) >= h.mean()).mean()
        out.append((h.mean(), {k: h[clan == k].mean() for k in np.unique(clan)}, over))
    return out


def other_deal(args):
    """Post hoc: real share and mean of 20 slip worlds for one deal of the dates, also without the five days with most twins."""
    path, name, limit, deal, reading = args
    c, out = Calls(path, name, limit, deal, reading), []
    for k in range(21):
        t = c.twins(c.real() if k == 0 else c.slips(np.random.default_rng(9000 + 100 * deal + k)), True)
        h = c.has(t)
        most = np.argsort(-np.bincount(t[0][h], minlength=len(c.cells)))[:5]
        out.append((h.mean(), h[~np.isin(t[0], most)].mean()))
    out = np.array(out)
    return np.r_[out[0], out[1:].mean(0), out[1:].max(0)]


def by_day(args):
    """Post hoc: excess on days where few and where many of the calls are unfamiliar."""
    path, name, limit, deal = args
    c = Calls(path, name, limit, deal)
    size, odd = np.zeros(len(c.cells)), np.zeros(len(c.cells))
    for n, b in c.by.items():
        if n in SCORED:
            size += np.bincount(b["cell"], minlength=len(size))
            odd += np.bincount(b["cell"][b["odd"]], minlength=len(size))
    part, out = odd / np.maximum(size, 1), []
    for k in range(11):
        t = c.twins(c.real() if k == 0 else c.slips(np.random.default_rng(9000 + 100 * deal + k)), True)
        h, p = c.has(t), part[t[0]]
        out.append([(m.sum(), h[m].sum()) for m in (p < .1, (p >= .1) & (p < .3), p >= .3)])
    out = np.array(out, float)
    return np.concatenate([out[0], out[1:].mean(0)], 1)


def worlds(a, copied, clean, count, first):
    jobs = [(a.table, a.name, a.limit, list(range(first + k, first + count, a.jobs)), copied, clean, a.reading) for k in range(a.jobs)]
    with ProcessPoolExecutor(a.jobs) as pool:
        return [w for block in pool.map(world, jobs) for w in block]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("table")
    p.add_argument("--name", choices=SHA, default="pacific")
    p.add_argument("--limit", type=float, default=.15)
    p.add_argument("--worlds", type=int, default=200)
    p.add_argument("--jobs", type=int, default=8)
    p.add_argument("--planted", action="store_true", help="50 worlds with 30%% copies instead of the score")
    p.add_argument("--deals", type=int, help="post hoc: this many other deals of the dates into halves")
    p.add_argument("--days", type=int, help="post hoc: excess by the unfamiliar part of the day, over this many deals")
    p.add_argument("--reading", choices=("code", "only", "dates"), default="code",
                   help="after review: load only calls of 4 to 10 clicks, or take only the dates from them")
    a = p.parse_args()
    if a.days:
        with ProcessPoolExecutor(a.jobs) as pool:
            x = np.array(list(pool.map(by_day, [(a.table, a.name, a.limit, d) for d in range(a.days)])))
        for k, what in enumerate(("under 10%", "10 to 30%", "30% or more")):
            e = x[:, k, 1] / x[:, k, 0] - x[:, k, 3] / x[:, k, 2]
            print(f"{a.name}, days with {what} unfamiliar: {x[:, k, 0].mean():.0f} calls, with a twin {(x[:, k, 1] / x[:, k, 0]).mean():.3f}, "
                  f"slips {(x[:, k, 3] / x[:, k, 2]).mean():.3f}, excess {e.mean():+.3f}, {e.min():+.3f} to {e.max():+.3f}")
        return
    if a.deals:
        with ProcessPoolExecutor(a.jobs) as pool:
            x = np.array(list(pool.map(other_deal, [(a.table, a.name, a.limit, d, a.reading) for d in range(a.deals)])))
        for k, what in enumerate(("all days", "without the five days with most twins")):
            e = x[:, k] - x[:, k + 2]
            print(f"{a.name}, {a.deals} deals, {what}: with a twin {x[:, k].mean():.3f}, slips {x[:, k + 2].mean():.3f}, excess mean {e.mean():.3f}, {e.min():.3f} to {e.max():.3f}, 10 points or more in {(e >= .10).sum()}, above 0 in {(e > 0).sum()}, above all 20 slip worlds in {(x[:, k] > x[:, k + 4]).sum()}")
        return
    c, rng = Calls(a.table, a.name, a.limit, None, a.reading), np.random.default_rng(23)
    if a.planted:
        base = worlds(a, 0., True, 200, 1000)
        top, mean = max(w[0] for w in base), np.mean([w[0] for w in base])
        clans = {k: np.mean([w[1].get(k, 0) for w in base]) for k in base[0][1]}
        got = worlds(a, .3, True, 50, 5000)
        good = [s > top and over <= .01 and s >= mean + .10 and sum(v > clans.get(k, 0) for k, v in by.items() if k != "#N/A") >= 5 for s, by, over in got]
        print(f"planted 30% copies: share with a twin {np.mean([w[0] for w in got]):.3f} against {mean:.3f}, first reading in {sum(good)} of {len(good)}")
        return
    total = sum(len(b["g"]) for n, b in c.by.items() if n in SCORED)
    print(f"{a.name}, limit {a.limit}: {total} calls, {sum(len(g) for g, _ in c.real().values())} unfamiliar")
    for clean in (True, False):
        t = c.twins(c.real(), clean)
        h, where = c.has(t), c.where
        clan = c.clan[t[0]]
        w = worlds(a, 0., clean, a.worlds, 1000)
        s = np.array([x[0] for x in w])
        d, y = c.shuffled(t, 1000, rng), c.shuffled(t, 1000, rng, True)
        print(f"{'without explained calls' if clean else 'all unfamiliar calls'}: {len(h)} calls, with a twin {h.mean():.3f}; slips mean {s.mean():.3f} max {s.max():.3f}; "
              f"dates shuffled mean {d.mean():.3f} max {d.max():.3f}; inside a year mean {y.mean():.3f} max {y.max():.3f}")
        if clean:
            for k in np.unique(clan):
                print(f"  {k}: {(clan == k).sum()} calls, {h[clan == k].mean():.3f}, slips {np.mean([x[1].get(k, 0) for x in w]):.3f}")
            for n in SCORED:
                print(f"  {n} clicks: {(t[1] == n).sum()} calls, {h[t[1] == n].mean():.3f}")
            if a.name == "dominica":
                who = np.array([c.by[n]["who"][np.flatnonzero(c.by[n]["odd"])[k]] for n, k in where])
                i, j = t[2:]
                ok = (t[0][i] == t[0][j]) & (who[i] != "0") & (who[j] != "0")
                i, j = i[ok], j[ok]
                key, got = np.array([f"{x}" for x in t[0]]), []
                named = np.flatnonzero(who != "0")
                for _ in range(1000):
                    q = who.copy()
                    for g in np.unique(key[named]):
                        m = named[key[named] == g]
                        q[m] = who[rng.permutation(m)]
                    got.append((q[i] == q[j]).mean() if len(i) else np.nan)
                print(f"  twins with two names: {len(i)} pairs, one whale in {(who[i] == who[j]).mean() if len(i) else np.nan:.3f}, names shuffled {np.mean(got):.3f} max {np.max(got):.3f}")
                most = Counter((c.cells[t[0][x]][2], str(who[x]), int(t[1][x])) for x, y in zip(i, j) if who[x] == who[y] and t[1][x] == t[1][y]).most_common(2)
                print("  largest groups (day, whale, clicks): " + "; ".join(f"{g[0]}, {g[1]}, {g[2]}: {m} pairs" for g, m in most))


if __name__ == "__main__":
    main()
