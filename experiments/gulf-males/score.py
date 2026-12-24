"""Are groups of females and young heard less, or more, after a large whale than before it? Gulf of Mexico, 2010 to 2017. See plan.md.

  score.py GULF.zip --count      large-whale episodes and recording around them. Prints nothing about groups before or after
  score.py GULF.zip --planted    episodes moved to places without a large whale, with changes put in by hand (under a minute on eight cores)
  score.py GULF.zip --moved      false alarms with every episode in place and the record of the groups moved by a month to years
  score.py GULF.zip --rehearse   everything --score prints, with the record of the groups moved by 200 days
  score.py GULF.zip --score      the vote, once
GULF.zip is S397G (Hildebrand 2019, CC0): five-minute slots with clicks and three hand-given classes. Only NumPy is needed.
"""
import hashlib, os, re, sys, zipfile
from concurrent.futures import ProcessPoolExecutor

os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
import numpy as np

PIN = "df0703b558ea9c68c70cd8ce35d6b381145b519450ac861477002f956a071ec0"      # over the XML members, as in SOURCES.md
SITES, HOUR, WEEK = ("DT", "GC", "MC"), 12, 2016                                # slots of five minutes
SMALL, MIDDLE, LARGE = 1, 2, 4
JOIN, EDGE, SPAN, COVER = 12 * HOUR, 1 * HOUR, 24 * HOUR, 0.95                  # the rule of the plan
FIELD = re.compile(rb"<(Start|Count|Bin_Effort_sec|AdultFemale_Offspring|Mid-size|Adult_Male)>([^<]+)<")
FLAGS = (b"AdultFemale_Offspring", b"Mid-size", b"Adult_Male")


def month(job):
    """One XML file: digest of the file, rows of site, slot since 2010, clicks, class code, seconds recorded."""
    path, name = job
    data, rows = zipfile.ZipFile(path).read(name), []
    for part in data.split(b"<Detection>")[1:]:
        f = dict(FIELD.findall(part))
        slot = int((np.datetime64(f[b"Start"][:19].decode()) - np.datetime64("2010-01-01T00:00:00")).astype(int)) // 300
        on, effort = [f.get(k) == b"1" for k in FLAGS], f.get(b"Bin_Effort_sec", b"0")
        rows.append((SITES.index(name[:2]), slot, int(f[b"Count"]), sum(x << i for i, x in enumerate(on)), 0 if effort.lower() == b"nan" else int(float(effort))))
    return name.encode() + b"\0" + hashlib.sha256(data).digest(), rows


class Site:
    def __init__(self, rows):
        assert len(np.unique(rows[:, 1])) == len(rows), "a slot stands twice"
        n = rows[:, 1].max() + 1
        self.n, self.code, self.clicks, self.on = n, np.zeros(n, int), np.zeros(n, int), np.zeros(n, bool)
        self.code[rows[:, 1]], self.clicks[rows[:, 1]], self.on[rows[:, 1]] = rows[:, 3], rows[:, 2], rows[:, 4] >= 150
        self.year = (np.datetime64("2010-01-01") + np.arange(n) // 288).astype("datetime64[Y]").astype(int) + 1970
        self.small(self.code & SMALL > 0)

    def small(self, heard):
        self.heard = heard & self.on
        self.sum_heard, self.sum_on = (np.r_[0, np.cumsum(x)] for x in (self.heard, self.on))

    def episodes(self, bit=LARGE, join=JOIN):
        """First slot, last slot and number of labelled slots of every run of labels no more than `join` apart."""
        k = np.flatnonzero(self.code & bit)
        return np.array([(g[0], g[-1], len(g)) for g in np.split(k, np.flatnonzero(np.diff(k) > join) + 1)]) if len(k) else np.zeros((0, 3), int)

    def windows(self, a, b, span):
        """Slots recorded and slots with the small class in the `span` before a and after b, `EDGE` left out."""
        fits = (a - EDGE - span >= 0) & (b + 1 + EDGE + span <= self.n)
        l, r = np.where(fits, a - EDGE - span, 0), np.where(fits, b + 1 + EDGE, 0)
        on = [self.sum_on[x + span] - self.sum_on[x] for x in (l, r)]
        return fits & (np.minimum(*on) >= COVER * span), on, [self.sum_heard[x + span] - self.sum_heard[x] for x in (l, r)]


def read(path):
    with zipfile.ZipFile(path) as z:
        names = sorted(n for n in z.namelist() if n.endswith(".xml"))
    with ProcessPoolExecutor(8) as pool:
        got = list(pool.map(month, [(path, n) for n in names]))
    assert hashlib.sha256(b"".join(g[0] for g in got)).hexdigest() == PIN, "another release"
    rows = np.array([r for g in got for r in g[1]])
    return [Site(rows[rows[:, 0] == s]) for s in range(3)]


def cases(sites, bit=LARGE, join=JOIN, span=SPAN, keep=lambda site, e: np.ones(len(e), bool)):
    """Site, week, year, share of recorded time with the small class before and after, of every episode with enough recording."""
    out = []
    for s, site in enumerate(sites):
        e = site.episodes(bit, join)
        ok, on, small = site.windows(e[:, 0], e[:, 1], span)
        ok &= keep(site, e)
        out += zip(np.full(ok.sum(), s), s * 10000 + e[ok, 0] // WEEK, site.year[e[ok, 0]], small[0][ok] / on[0][ok], small[1][ok] / on[1][ok])
    return np.array(out, float).reshape(-1, 5)


def vote(T, draws=99999, seed=20261223):
    """after/before, 95% interval from whole weeks drawn again, two-sided p from whole weeks turned round."""
    w = np.unique(T[:, 1], return_inverse=True)[1]
    b, a = np.bincount(w, T[:, 3]), np.bincount(w, T[:, 4])
    rng, d = np.random.default_rng(seed), a - b
    far = sum(int(np.sum(abs(rng.choice((-1, 1), (k, len(d))) @ d) >= abs(d.sum()) - 1e-9)) for k in [9999] * (draws // 9999) + [draws % 9999])
    i = rng.integers(len(d), size=(min(draws, 9999), len(d)))
    with np.errstate(divide="ignore", invalid="ignore"):
        ci = np.nanquantile(a[i].sum(1) / b[i].sum(1), (.025, .975))
        return a.sum() / b.sum(), ci, (1 + far) / (draws + 1), len(T), len(d)


def say(name, T):
    if len(np.unique(T[:, 1])) < 5:
        return print(f"{name}: {len(T)} episodes, too few")
    r, ci, p, n, w = vote(T)
    print(f"{name}: before {24 * T[:, 3].mean():.2f} h a day, after {24 * T[:, 4].mean():.2f}; after/before {r:.2f} ({ci[0]:.2f} to {ci[1]:.2f}), p {p:.3f}; {n} episodes, {w} weeks")


# ------------------------------------------------------------------ made-up worlds

def prepare(path):
    global S
    S = read(path) if not isinstance(path, list) else path
    for site in S:
        e = site.episodes()
        ok = site.windows(e[:, 0], e[:, 1], SPAN)[0]
        near = np.zeros(site.n + 1, int)
        for a, b in e[:, :2]:
            near[max(a - 72 * HOUR, 0)] += 1
            near[min(b + 72 * HOUR, site.n)] -= 1
        site.sum_near = np.r_[0, np.cumsum(np.cumsum(near)[:-1] > 0)]
        e = e[ok]
        site.weeks = [e[e[:, 0] // WEEK == k] for k in np.unique(e[:, 0] // WEEK)]


def cut(heard, rng, share):
    """Whole visits (labels with breaks of up to 2 h) taken out of a stretch, each with the chance `share`."""
    k = np.flatnonzero(heard)
    for g in np.split(k, np.flatnonzero(np.diff(k) > 2 * HOUR) + 1) if len(k) else []:
        if rng.random() < share:
            heard[g] = False


def world(seed, change, since=0):
    """The episodes of every week go together to a random place of their site: no large whale within three days, the small class not heard inside.
    The change is made in the record, in the 25 h after every episode, and both windows are read from the changed record."""
    rng, out, far = np.random.default_rng(seed), [], EDGE + SPAN
    for s, site in enumerate(S):
        for g in site.weeks:
            if site.year[g[0, 0]] < since:
                continue
            o = rng.integers(0, site.n, 1000) - g[0, 0]
            good = np.ones(len(o), bool)
            for a, b in g[:, :2]:
                x, y = np.clip(a + o, 0, site.n - 1), np.clip(b + o, 0, site.n - 1)
                good &= site.windows(a + o, b + o, SPAN)[0] & (site.sum_heard[y + 1] == site.sum_heard[x]) & (site.sum_near[y + 1] == site.sum_near[x])
            if not good.any():
                continue
            e = g[:, :2] + o[good.argmax()]
            zero = e[0, 0] - far
            heard = site.heard[zero:e[-1, 1] + 1 + far].copy()
            for a, b in e - zero:
                if change < 0:
                    cut(heard[b + 1:b + 1 + far], rng, -change)
                elif rng.random() < change:                                     # a day of the same site laid over it
                    k = rng.integers(0, site.n - far, 300)
                    k = k[site.sum_on[k + far] - site.sum_on[k] >= COVER * far][0]
                    heard[b + 1:b + 1 + far] |= site.heard[k:k + far]
            out += [(s, s * 10000 + g[0, 0] // WEEK, 0, heard[a - far:a - EDGE].mean(), heard[b + 1 + EDGE:b + 1 + far].mean()) for a, b in e - zero]
    T = np.array(out, float)
    r, ci, p, n, w = vote(T, draws=999, seed=seed)
    return r, p, n, w, *T[:, 3:].sum(0), *ci


def batch(job):
    return [world(q, *job[1:]) for q in job[0]]


def turned(days):
    """p of the vote with every episode in place and the record of the groups moved by some days."""
    keep = [q.heard for q in S]
    for q in S:
        q.small(np.roll(q.heard, days * 24 * HOUR))
    p = vote(cases(S), draws=999, seed=days)[2]
    for q, k in zip(S, keep):
        q.small(k)
    return p


def planted(path, tries=600):
    sites = read(path)
    with ProcessPoolExecutor(8, initializer=prepare, initargs=(sites,)) as pool:
        for change, since in ((0, 0), (-.3, 0), (-.4, 0), (-.5, 0), (.3, 0), (.4, 0), (.6, 0), (-.5, 2014)):
            R = np.array(sum(pool.map(batch, [(range(i, tries, 16), change, since) for i in range(16)]), []))
            f = np.mean(R[:, 1] <= .05)
            text = "nothing" if not change else f"visits after it cut by {-change:.0%}" if change < 0 else f"a day laid over {change:.0%} of the days after"
            print(f"{text}{', only from 2014 on' if since else ''}: {24 * R[:, 4].sum() / R[:, 2].sum():.2f} h a day before, after/before {R[:, 5].sum() / R[:, 4].sum():.2f}, found in {f:.0%} +- {(f * (1 - f) / tries) ** .5:.0%}; "
                  f"middle interval {np.median(R[:, 6]):.2f} to {np.median(R[:, 7]):.2f}; {np.median(R[:, 2]):.0f} episodes, {np.median(R[:, 3]):.0f} weeks", flush=True)


def displaced(path):
    sites, days = read(path), list(range(30, 2400, 2))
    with ProcessPoolExecutor(8, initializer=prepare, initargs=(sites,)) as pool:
        p = np.array(list(pool.map(turned, days, chunksize=20)))
    print(f"every episode in place, the record of the groups moved by 30 to 2,398 days, {len(p)} ways: " + ", ".join(f"p {q} or less in {np.mean(p <= q):.1%}" for q in (.01, .03, .05, .1)))


# ------------------------------------------------------------------ what is printed

def count(sites):
    for name, site in zip(SITES, sites):
        share = [np.mean((site.code & k > 0)[site.on]) for k in (SMALL, MIDDLE, LARGE)]
        e = site.episodes()
        ok = site.windows(e[:, 0], e[:, 1], SPAN)[0]
        L = (e[ok, 1] - e[ok, 0] + 1) / HOUR
        far = EDGE + SPAN
        lost = [np.array([site.on[max(i, 0):max(j, 0)].sum() < COVER * SPAN for i, j in w]) for w in (np.c_[e[:, 0] - far, e[:, 0] - EDGE], np.c_[e[:, 1] + 1 + EDGE, e[:, 1] + 1 + far])]
        print(f"{name}: {site.on.sum() / HOUR:.0f} h recorded, small class in {share[0]:.0%} of it, middle {share[1]:.1%}, large {share[2]:.1%}; {len(e)} large episodes, {ok.sum()} with recording on both sides, "
              f"in {len(np.unique(e[ok, 0] // WEEK))} weeks; too little recording only before {np.sum(lost[0] & ~lost[1])}, only after {np.sum(lost[1] & ~lost[0])}, both {np.sum(lost[0] & lost[1])}; length {np.median(L):.1f} h, one in ten over {np.quantile(L, .9):.0f} h; years " + " ".join(f"{y}:{np.sum(site.year[e[ok, 0]] == y)}" for y in range(2010, 2018)))


def nearest(site):
    """The small class, and slots with clicks but no label whose nearest label within 3 h is small."""
    lab, i = np.flatnonzero(site.code > 0), np.flatnonzero((site.code == 0) & (site.clicks > 0))
    k = np.searchsorted(lab, i).clip(1, len(lab) - 1)
    k -= (i - lab[k - 1]) <= (lab[k] - i)
    out = site.code & SMALL > 0
    out[i[(abs(lab[k] - i) <= 3 * HOUR) & (site.code[lab[k]] & SMALL > 0)]] = True
    return out


def score(sites):
    T = cases(sites)
    say("THE VOTE, 24 h before and after", T)
    week, inv = np.unique(T[:, 1], return_inverse=True)
    differ = np.bincount(inv, T[:, 4] - T[:, 3])
    print("  share of all hours by site: " + ", ".join(f"{n} {T[T[:, 0] == s, 3:].sum() / T[:, 3:].sum():.0%}" for s, n in enumerate(SITES)) + f"; weeks with any difference {np.sum(differ != 0)} of {len(week)}")
    print("Beside it, no decision. (*) must be named in the headline if it does not agree")
    say("  (*) no small flag within 3 h of the first and the last flag", cases(sites, keep=lambda q, e: q.sum_heard[np.minimum(e[:, 1] + 1 + 3 * HOUR, q.n)] == q.sum_heard[np.maximum(e[:, 0] - 3 * HOUR, 0)] + q.sum_heard[e[:, 1] + 1] - q.sum_heard[e[:, 0]]))
    for s, name in enumerate(SITES):
        say(f"  {name} alone", T[T[:, 0] == s])
        say(f"  without {name}", T[T[:, 0] != s])
    say("  2010 to 2013", T[T[:, 2] < 2014])
    say("  2014 to 2017", T[T[:, 2] > 2013])
    for s, y in ((1, 2016), (2, 2012)):                                         # the two years with most episodes
        say(f"  (*) without {SITES[s]} in {y}", T[(T[:, 0] != s) | (T[:, 2] != y)])
    say("  site-years weigh the same", np.array([(s, 100 * s + y, y, *T[(T[:, 0] == s) & (T[:, 2] == y), 3:].mean(0)) for s, y in np.unique(T[:, [0, 2]], axis=0)]))
    top = np.argsort(-abs(differ))[:3]
    say("  (*) without the three weeks that differ most", T[~np.isin(inv, top)])
    for h in (12, 48):
        say(f"  {h} h before and after", cases(sites, span=h * HOUR))
    for h in (6, 24, 50):
        say(f"  labels up to {h} h apart make one episode", cases(sites, join=h * HOUR))
    say("  episodes with five labelled slots or more", cases(sites, keep=lambda q, e: e[:, 2] >= 5))
    say("  no slot with both labels inside", cases(sites, keep=lambda q, e: np.array([not np.any((q.code[a:b + 1] & 5) == 5) for a, b, _ in e], bool)))
    say("  the middle class in place of the large one", cases(sites, bit=MIDDLE))
    mark = [q.heard for q in sites]
    for q in sites:
        q.small(nearest(q))
    say("  clicks without a label count as the nearest label", cases(sites))
    for q in sites:
        q.small((q.clicks > 0) & (q.code & (MIDDLE + LARGE) == 0))
    say("  (*) every slot with clicks and no middle or large flag counts as a group", cases(sites))
    for q, m in zip(sites, mark):
        q.small(m)
    print("  hours of the small class a day, by distance from the episode:")
    for lo, hi in ((-72, -48), (-48, -24), (-24, -12), (-12, -6), (-6, -1), (-1, 0), (0, 1), (1, 6), (6, 12), (12, 24), (24, 48), (48, 72)):
        got = []
        for q in sites:
            e = q.episodes()
            for a, b, _ in e[q.windows(e[:, 0], e[:, 1], SPAN)[0]]:
                i, j = (a if hi <= 0 else b + 1) + np.array((lo, hi)) * HOUR
                if i >= 0 and j <= q.n and q.on[i:j].any():
                    got.append(q.heard[i:j].sum() / q.on[i:j].sum())
        print(f"    {lo:+4d} to {hi:+4d} h: {24 * np.mean(got):.2f} ({len(got)})")


def rehearse(sites, days=200):
    """The same print with the record of the small class moved by 200 days against the large one, so no real answer is in it."""
    for q in sites:
        q.code = (q.code & ~SMALL) | np.roll(q.code & SMALL, days * 24 * HOUR)
        q.small(q.code & SMALL > 0)
    score(sites)


if __name__ == "__main__":
    path = sys.argv[1]
    if "--count" in sys.argv:
        count(read(path))
    if "--planted" in sys.argv:
        planted(path)
    if "--moved" in sys.argv:
        displaced(path)
    if "--rehearse" in sys.argv:
        rehearse(read(path))
    if "--score" in sys.argv:
        score(read(path))
