"""Does a hunting sperm whale dodge when its click and a neighbour's nearly collide? Rules: plan.md.

python3 -I score.py clall.txt --develop   wrong clocks only: counts, false alarms, planted dodges and planted faults
python3 -I score.py clall.txt --score     the frozen score, once
python3 -I score.py clall.txt --limit X N how often planted dodges score as low as X, N tries a size (the rule for "no")
python3 -I score.py clall.txt --extra     10 September 2003 alone, whose clock is weak; never part of the verdict
python3 -I score.py --selftest            made-up trains only

Reads click times only (S429C, link only) and prints totals, never a click time.
"""
import bisect
import hashlib
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import next_click as nc  # noqa: E402  readers, clocks and filters of T-429, unchanged

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
MORE = {("sw03_253a", "sw03_253b"): 582.55, ("sw03_253a", "sw03_253c"): 2363.91, ("sw03_253b", "sw03_253c"): 1781.36}
WINDOW, BIN, LOW, HIGH = 60., .010, -1., 3.     # s; delays searched run from LOW to HIGH
FAR = np.array([s * k for k in range(120, 1200, 10) for s in (1, -1)], float)
NEAR = np.array([s * k for k in range(10, 111, 5) for s in (1, -1)], float)
CUT = .05
KINDS = "step", "skip", "before"


def load(path):
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == SHA, "a different clall.txt"
    clicks = nc.read(path, {x for p in [*nc.EXACT, *MORE] for x in p})
    clicks = {k: nc.usual(t) for k, t in clicks.items()}
    source, clicks = nc.known(clicks)
    return source, clicks


def doubtful(source, clicks):
    """Per tag, clicks in a run of five that a partner's list repeats to 2 ms at the true clock."""
    bad = {k: [] for k in clicks}
    for (b, a), off in source.items():
        for x, y, o in (b, a, off), (a, b, -off):
            both = clicks[x][nc.shared(clicks[x], clicks[y] + o)]
            bad[x].append(both)
            bad[y].append(both - o)
    return {k: np.unique(np.concatenate(v)) if v else np.array([]) for k, v in bad.items()}


def listener(t, bad=()):
    """Clicks in even clicking, with two outcomes in s, both cut at 50 ms.

    step   next gap minus last gap
    skip   the two gaps around the click together, minus the two gaps before them. The listed time of the click
           itself does not enter, so a click written down at a slightly wrong time cannot make it
    before the last gap minus the one before it: the mirror in time, over before the click"""
    g = np.diff(t)
    i = np.arange(3, len(g))
    ok, mid = nc.steady(g, i)
    i = i[ok & (g[i] < 1.5 * mid)]
    i = i[~nc.beside(t[i], bad)]
    step = g[i] - g[i - 1]
    skip = (t[i + 1] - t[i - 1]) - (t[i - 1] - t[i - 3])
    before = g[i - 1] - g[i - 2]
    return t[i], {k: np.clip(v, -CUT, CUT) for k, v in zip(KINDS, (step, skip, before))}


def energy(at, change, sent, shift):
    """How much the changes agree among clicks of one minute that stand at the same delay from a partner click.

    Delays in 20 ms bins every 10 ms. In each minute and bin the changes, centred on the minute, are added and squared,
    less their own squares. No link gives about 0. Any fixed delay counts, so the distance need not be known."""
    minute = (at // WINDOW).astype(int)
    names, m = np.unique(minute, return_inverse=True)
    e = change - (np.bincount(m, change) / np.bincount(m))[m]
    lo = np.searchsorted(sent, at - shift - HIGH, "right")
    n = np.searchsorted(sent, at - shift - LOW) - lo
    if n.sum() < 50:
        return np.nan
    who = np.repeat(np.arange(len(at)), n)
    j = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n) + np.repeat(lo, n)
    bins = int(round((HIGH - LOW) / BIN))
    k = np.clip(((at[who] - shift - sent[j] - LOW) / BIN).astype(int), 0, bins - 1)
    size = len(names) * bins
    both = np.bincount(m[who] * bins + k, e[who], size).reshape(-1, bins)
    own = np.bincount(m[who] * bins + k, e[who] ** 2, size).reshape(-1, bins)
    both, own = both[:, 1:] + both[:, :-1], own[:, 1:] + own[:, :-1]
    return (both ** 2 - own).sum() / np.sqrt((own.sum(1) ** 2).sum())


class Study:
    def __init__(self, source, clicks, bad):
        self.pairs = [(b, a, o) for (b, a), o in source.items()] + [(a, b, -o) for (b, a), o in source.items()]
        self.clicks, self.bad = clicks, bad
        self.ear = {k: listener(t, bad[k]) for k, t in clicks.items()}
        self.sent = {k: t[~nc.beside(t, bad[k])] for k, t in clicks.items()}
        self.day = np.array([p[0][:8] for p in self.pairs])
        self.days = sorted(set(self.day))

    def value(self, d, error, kind, train=None):
        b, a, off = self.pairs[d]
        at, change = self.ear[b] if train is None else listener(train, self.bad[b])
        return energy(at, change[kind], self.sent[a], off + error)

    def fit(self, kind, clocks=FAR):
        v = np.array([[self.value(d, s, kind) for s in clocks] for d in range(len(self.pairs))])
        return v, np.nanmean(v, 1)[:, None], np.nanstd(v, 1)[:, None]

    def pool(self, z, leave=None):
        return np.mean([np.nanmean(z[self.day == x], 0) for x in self.days if x != leave], 0)


def tail(null, x):
    return (1 + (null >= x).sum()) / (1 + len(null))


def verdict(study, base, true):
    """The frozen rule. `true` maps each outcome to one value per direction."""
    out = {}
    for kind, (v, mu, sd) in base.items():
        null, z = (v - mu) / sd, (true[kind][:, None] - mu) / sd
        out[kind] = tail(study.pool(null), study.pool(z)[0])
        out[kind + " without one"] = max((tail(study.pool(null, x), study.pool(z, x)[0]) for x in study.days if len(study.days) > 1),
                                         default=1.)
    found = out["step"] <= .025 and out["step without one"] <= .05 and out["skip"] <= .05
    return found, out


def plant(t, sent, shift, rng, size=0., half=.015, drift=.65, share=1., sign="late", pick=0., lose=0., leak=0.):
    """Listener train with a dodge after near-collisions, or with faults of the list and no dodge.

    size, half    s added to the next gap when an arrival lies within `half` of the click, in `share` of cases
    sign          "late": always later; "away": later after an arrival just before, sooner before one just after
    pick, lose    chance that a click within `half` of an arrival is listed at the arrival's time, or not at all
    leak          chance that any arrival is listed as a click of the listener"""
    a, x, out, start, hits, n = sent.tolist(), t[0], [t[0]], rng.uniform(0, 6.28), 0, 0
    delay = lambda y: .85 + drift * np.sin(start + y / 380)   # noqa: E731
    for gap in np.diff(t):
        u = x - shift - delay(x)
        k = bisect.bisect_left(a, u)
        off = min((u - a[q] for q in (k - 1, k) if 0 <= q < len(a)), key=abs, default=9.)
        if .25 < gap < 1.5:
            n += 1
            if abs(off) < half:
                hits += 1
                if size and rng.random() < share:
                    gap += size if sign == "late" or off > 0 else -size
                if pick and rng.random() < pick:
                    out[-1] = x - off
                elif lose and rng.random() < lose:
                    out.pop()
        x += gap
        out.append(x)
    out = np.array(out)
    if leak:
        come = sent[rng.random(len(sent)) < leak]
        come = come + shift + .85 + drift * np.sin(start + come / 380)
        out = np.concatenate([out, come[(come > t[0]) & (come < out[-1])]])
    return np.unique(out), hits / max(n, 1)


def trial(study, base, rng, **how):
    """One made-up data set at a random wrong clock per direction."""
    true, hits = {k: [] for k in base}, []
    for d, (b, a, off) in enumerate(study.pairs):
        s = rng.choice([-1, 1]) * rng.uniform(130, 1100)
        t, h = plant(study.clicks[b], study.sent[a], off + s, rng, **how)
        hits.append(h)
        for k in base:
            true[k].append(study.value(d, s, k, t))
    true = {k: np.array(v) for k, v in true.items()}
    v, mu, sd = base["step"]
    return (*verdict(study, base, true), np.mean(hits), study.pool((true["step"][:, None] - mu) / sd)[0])


def counts(study):
    print("date: directions, scored clicks x partners, minutes, clicks within 15 ms of an arrival at one assumed delay")
    for x in study.days:
        row = np.zeros(4)
        for b, a, off in np.array(study.pairs, object)[study.day == x]:
            at, sent = study.ear[b][0], study.sent[a]
            u = at - off - 200 - .5
            k = np.clip(np.searchsorted(sent, u), 1, len(sent) - 1)
            near = np.minimum(np.abs(u - sent[k - 1]), np.abs(u - sent[k]))
            on = near < 1.5
            row += [1, on.sum(), len(np.unique(at[on] // WINDOW)), (near < .015).sum()]
        print(f"  {x}: " + ", ".join(f"{int(v):,}" for v in row))


def develop(study, tries):
    counts(study)
    base = {k: study.fit(k) for k in KINDS}
    for k, (v, mu, sd) in base.items():
        w = study.pool((v - mu) / sd)
        near = np.array([[study.value(d, s, k) for s in NEAR] for d in range(len(study.pairs))])
        z = study.pool((near - mu) / sd)
        print(f"{k}: far clocks sd {w.std():.2f}, 99th {np.quantile(w, .99):.2f}, highest {w.max():.2f}. Clocks wrong by "
              f"10 to 110 s, where dive and pace still match: mean {z.mean():+.2f}, sd {z.std():.2f}, "
              f"p<=.05 in {np.mean([tail(w, q) <= .05 for q in z]):.1%}, p<=.01 in {np.mean([tail(w, q) <= .01 for q in z]):.1%}")
    whole = [verdict(study, base, {k: np.array([study.value(d, s, k) for d in range(len(study.pairs))]) for k in base})[0]
             for s in NEAR]
    print(f"whole rule at clocks wrong by 10 to 110 s: yes in {sum(whole)} of {len(whole)}", flush=True)
    cases = [("nothing planted", {}, 3)]
    for size in (.015, .02, .03, .05):
        cases.append((f"dodge {size * 1e3:.0f} ms later", dict(size=size), 1))
    cases += [("dodge 30 ms, away from the arrival", dict(size=.03, sign="away"), 1),
              ("dodge 50 ms, away from the arrival", dict(size=.05, sign="away"), 1),
              ("dodge 30 ms later, delay nearly fixed", dict(size=.03, drift=.1), 1),
              ("dodge 50 ms in half of the cases", dict(size=.05, share=.5), 1),
              ("dodge 30 ms, within 8 ms only", dict(size=.03, half=.008), 1),
              ("dodge 80 ms within 40 ms, as in bats", dict(size=.08, half=.04), .5),
              ("fault: 30% listed at the arrival", dict(pick=.3), 1), ("fault: all listed at the arrival", dict(pick=1.), 1),
              ("fault: half not listed", dict(lose=.5), 1), ("fault: 2% of arrivals listed", dict(leak=.02), 1),
              ("fault: 10% of arrivals listed", dict(leak=.1), 1)]
    for name, how, more in cases:
        got = [trial(study, base, np.random.default_rng([7, r, len(name)]), **how) for r in range(int(tries * more))]
        p = {k: np.median([g[1][k] for g in got]) for k in got[0][1]}
        print(f"{name}: yes {sum(g[0] for g in got)}/{len(got)}, near-collisions {np.mean([g[2] for g in got]):.1%}, "
              f"step p<=.025 {sum(g[1]['step'] <= .025 for g in got)}, skip p<=.05 {sum(g[1]['skip'] <= .05 for g in got)}, "
              "median p " + ", ".join(f"{k} {v:.3f}" for k, v in p.items()), flush=True)


def score(study):
    base = {k: study.fit(k) for k in KINDS}
    true = {k: np.array([study.value(d, 0., k) for d in range(len(study.pairs))]) for k in base}
    found, out = verdict(study, base, true)
    print("FOUND" if found else "NOT FOUND", {k: round(float(v), 4) for k, v in out.items()})
    for k, (v, mu, sd) in base.items():
        z, null = (true[k][:, None] - mu) / sd, (v - mu) / sd
        near = study.pool((np.array([[study.value(d, s, k) for s in NEAR] for d in range(len(study.pairs))]) - mu) / sd)
        print(f"{k}: score {study.pool(z)[0]:+.2f}, far clocks 95th {np.quantile(study.pool(null), .95):.2f}, "
              f"99th {np.quantile(study.pool(null), .99):.2f}; p against clocks wrong by 10 to 110 s {tail(near, study.pool(z)[0]):.3f}")
        for x in study.days:
            on = study.day == x
            print(f"  {x}: {np.nanmean(z[on]):+.2f}, p alone {tail(np.nanmean(null[on], 0), np.nanmean(z[on])):.3f}"
                  + (f"; without it p {tail(study.pool(null, x), study.pool(z, x)[0]):.3f}" if len(study.days) > 1 else ""))


def limit(study, seen, tries):
    """The rule for "no": how often planted dodges score as low as the real pairs."""
    base = {k: study.fit(k) for k in KINDS}
    for size in (.015, .02, .03, .05):
        got = [trial(study, base, np.random.default_rng([11, r, int(size * 1e3)]), size=size)[3] for r in range(tries)]
        low = sum(g <= seen for g in got)
        print(f"planted {size * 1e3:.0f} ms: as low as the real {seen:+.2f} in {low} of {tries}, planted mean {np.mean(got):+.2f}",
              flush=True)


def made_up(rng, whales=6, hours=2):
    source, clicks = {}, {}
    for w in range(whales):
        for tag in "ab":
            n = int(hours * 7200)
            slow = np.convolve(rng.normal(0, 1, n + 400), np.ones(200) / 200 ** .5, "same")[200:-200] * .05
            clicks[f"sw99_{w:03d}{tag}"] = 50 + np.cumsum(.5 * np.exp(slow) + rng.normal(0, .010, n))
        source[f"sw99_{w:03d}a", f"sw99_{w:03d}b"] = 0.
    return source, clicks


def selftest():
    source, clicks = made_up(np.random.default_rng(1))
    bad = {k: np.array([]) for k in clicks}
    study = Study(source, clicks, bad)
    base = {k: study.fit(k) for k in KINDS}
    quiet = trial(study, base, np.random.default_rng(2))
    loud = trial(study, base, np.random.default_rng(2), size=.03)
    print("nothing planted:", quiet[0], "30 ms planted:", loud[0], loud[1])
    assert not quiet[0] and loud[0]
    x = np.arange(0, 60, .5)
    both = nc.shared(x, x + .3)
    assert both.all()
    print("selftest passed")


if __name__ == "__main__":
    if sys.argv[1] == "--selftest":
        selftest()
    else:
        src, trains = load(sys.argv[1])
        if sys.argv[2] == "--extra":
            src = MORE
        trains = {k: trains[k] for p in src for k in p}
        work = Study(src, trains, doubtful(src, trains))
        if sys.argv[2] == "--develop":
            develop(work, int(sys.argv[3]) if len(sys.argv) > 3 else 20)
        elif sys.argv[2] in ("--score", "--extra"):
            score(work)
        elif sys.argv[2] == "--limit":
            limit(work, float(sys.argv[3]), int(sys.argv[4]))
