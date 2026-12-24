"""Does a foraging sperm whale interrupt its regular clicking after another whale's coda?  Implements plan.md.

python3 -I experiments/coda-hush/score.py D --test          self-tests on made-up clicks
python3 -I experiments/coda-hush/score.py D --gate          counts and power, codas moved by minutes only
python3 -I experiments/coda-hush/score.py D [--moves 999]   the score, its controls and the sensitivity table

D/S08K holds the click tables of #1171, D/coda those of #1415 (see README.md here). Click detection, the tracker and
the coda finder are imported unchanged from #1090, #1171 and #1415.
"""

import argparse
import multiprocessing
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import hawaii_coda_effect as hc

GAP, TIMES = 4.0, 3.0  # a silence: at least this many seconds and this many of the whale's own median intervals
AFTER = 4.0  # s after the coda's last click in which a silence may begin
BEFORE, LEAST = 15.0, 8  # s of history, regular intervals needed in it
APART = 1.0  # ms between the directions of caller and listener
MOVE, SEED = (60.0, 600.0), 20261223
EARLY = -10.0  # s, the same question asked just before the coda
SMALL, PAIRS, ENCOUNTERS = 0.08, 20, 3  # a change too small to matter; at least this many pairs in this many encounters
KINDS = ("pause", "loss", "none")


def outcome(B, t0, t1, way, gap=GAP, after=AFTER, apart=APART):
    """pause, loss, none, or None if B was not clicking steadily just before t0 (uses only clicks before t0)."""
    i = np.searchsorted(B.t, t0)  # first click at or after t0
    a = np.searchsorted(B.t, t0 - BEFORE)
    if i - a < LEAST + 1 or B.t[0] > t0 - BEFORE:
        return None
    x, ok = B.x[a : i - 1], B.ok[a : i - 1]
    if ok.sum() < LEAST:
        return None
    m = np.median(x[ok])
    long = max(gap, TIMES * m)
    if x.max() >= long or t0 - B.t[i - 1] > 2 * m or abs(np.median(B.z[a:i]) - way) < apart:
        return None
    for k in range(i - 1, len(B.t)):  # k: the click after which the silence begins
        if B.t[k] > t1 + after:
            return "none"
        if k == len(B.t) - 1:
            return "loss"
        if B.x[k] >= long:
            return "pause"
    return "none"


def history(B, t0):
    """The listener's own last 15 s: pace, last three intervals against it, share of irregular intervals, their spread."""
    i, a = np.searchsorted(B.t, t0), np.searchsorted(B.t, t0 - BEFORE)
    x, ok = B.x[a : i - 1], B.ok[a : i - 1]
    m = np.median(x[ok])
    return [np.log(m), np.log(np.median(x[-3:]) / m), 1 - ok.mean(), np.log(x[ok] / m).std()]


def cases(rec, events, move=0.0):
    """One row per pair: did a pause begin, then the listener's own history."""
    out = []
    for t0, t1, way, *_ in events:
        t0, t1 = t0 + move, t1 + move
        if t1 + AFTER + 12.0 > rec["end"]:
            continue
        for k in np.flatnonzero((rec["lo"] <= t0 - BEFORE) & (rec["hi"] >= t0 - 4.0)):
            w = outcome(rec["tracks"][k], t0, t1, way)
            if w:
                out.append([w == "pause"] + history(rec["tracks"][k], t0))
    return np.array(out, float).reshape(-1, 5)


def count(rec, events, move=0.0, only=None, **kw):
    """Over the pairs of one recording: number of pauses, losses, pairs, and events with a pair."""
    c, used = dict.fromkeys(KINDS, 0), 0
    lo, hi = rec["lo"], rec["hi"]
    for t0, t1, way, *half in events:
        t0, t1 = t0 + move, t1 + move
        seen = False
        if t1 + kw.get("after", AFTER) + 12.0 > rec["end"]:  # the tracker needs 12 s to call a silence a pause
            continue
        for k in np.flatnonzero((lo <= t0 - BEFORE) & (hi >= t0 - 4.0)):
            B = rec["tracks"][k]
            if only and not only(half, B):
                continue
            w = outcome(B, t0, t1, way, **kw)
            if w:
                c[w] += 1
                seen = True
        used += seen
    n = sum(c.values())
    return c["pause"], c["loss"], n, used


_JOB = {}


def one(job):
    seed, name, shift, kw = job
    rng = np.random.default_rng((SEED, max(seed, 0)))
    out = []
    for r in _JOB["r"]:
        move = 0.0 if seed < 0 else rng.uniform(*MOVE) * rng.choice([-1, 1])
        out.append(count(r, r[name], move + shift, r.get("only"), **kw))
    return out


def run(recs, name, seeds, procs, shift=0.0, **kw):
    """moves by encounters by (pauses, losses, pairs, events)"""
    _JOB["r"] = recs
    with multiprocessing.get_context("fork").Pool(procs) as pool:
        raw = np.array(pool.map(one, [(s, name, shift, kw) for s in seeds], chunksize=8), float)
    enc = sorted({r["enc"] for r in recs})
    return enc, np.stack([raw[:, [r["enc"] == e for r in recs]].sum(1) for e in enc], 1)


def excess(real, null, what=0):
    """Share of pairs with the outcome, minus the share each encounter shows with its codas moved."""
    base = null[:, :, what].sum(0) / np.maximum(null[:, :, 2].sum(0), 1)
    part = lambda q: q[..., what] - q[..., 2] * base
    return part(real).sum(-1) / np.maximum(real[..., 2].sum(-1), 1), part(real), base


def verdict(real, null, what=0):
    from scipy.stats import t as student

    seen, part, base = excess(real, null, what)
    chance = excess(null, null, what)[0]
    p = (1 + (np.abs(chance) >= abs(seen) - 1e-12).sum()) / (1 + len(null))
    n, k = real[:, 2], np.flatnonzero(real[:, 2])
    left = np.array([(part.sum() - part[j]) / max(n.sum() - n[j], 1) for j in k])
    jack = np.sqrt((len(k) - 1) / len(k) * ((left - left.mean()) ** 2).sum()) if len(k) > 1 else np.nan
    se = np.nanmax([jack, chance.std()])
    half = student.ppf(0.975, max(len(k) - 1, 1)) * se
    return {"x": seen, "p": p, "half": half, "sd": chance.std(), "base": (n * base).sum() / max(n.sum(), 1), "left": left}


def load(D):
    import csv

    here = Path(__file__).resolve().parents[1]
    rows = list(csv.DictReader(open(here / "hawaii-coda-effect-detections.csv")))
    enc = {(r["date"], r["detection"]): r["encounter"] for r in rows}
    big = {"2017-07-16": "1706-53", "2017-07-31": "1706-121", "2017-09-18": "1706-287", "2017-10-28": "1706-264"}
    out = []
    for path in sorted((D / "S08K").glob("20*.npy")) + sorted((D / "coda").glob("20*.npy")):
        date, det = path.stem[:10], path.stem[11:]
        time, delay = hc.read(path)
        found = hc.runs(time, delay)
        calls = hc.codas(found, delay)
        T = hc.tracks(time, delay)
        e = enc.get((date, det)) if det else enc.get((date, big[date].split("-")[1]), big[date])
        out.append({"name": path.stem, "date": date, "enc": e or path.stem, "tracks": T, "end": time[-1],
                    "lo": np.array([x.t[0] for x in T]), "hi": np.array([x.t[-1] for x in T]),
                    "calls": calls, "codas": hc.first(calls), "clicks": hc.triggers(found, calls, "slow", 4),
                    "bursts": hc.triggers(found, calls, "burst", 3)})
    return out


def show(label, real, null, what=0):
    v = verdict(real, null, what)
    print(f"{label}: {int(real[:, what].sum())} of {int(real[:, 2].sum())} pairs ({int(real[:, 3].sum())} events, "
          f"{int((real[:, 2] > 0).sum())} encounters), {v['base']:.4f} expected; excess {v['x']:+.4f} "
          f"(95% {v['x'] - v['half']:+.4f} to {v['x'] + v['half']:+.4f}), p {v['p']:.4f}, SD of moves {v['sd']:.4f}")
    return v


def gate(recs, moves, procs):
    enc, null = run(recs, "calls", range(moves), procs)
    print("encounter, codas, bouts, tracks | codas moved: events, pairs, pause share, loss share")
    for k, e in enumerate(enc):
        s = [r for r in recs if r["enc"] == e]
        n = null[:, k]
        if n[:, 2].sum():
            print(f"{e:10s} {sum(len(r['calls']) for r in s):5d} {sum(len(r['codas']) for r in s):4d} {sum(len(r['tracks']) for r in s):5d} | "
                  f"{n[:, 3].mean():6.1f} {n[:, 2].mean():6.1f} {n[:, 0].sum() / n[:, 2].sum():.4f} {n[:, 1].sum() / n[:, 2].sum():.4f}")
    print(f"all: {null[:, :, 3].sum(1).mean():.1f} events, {null[:, :, 2].sum(1).mean():.1f} pairs; SD of the excess: "
          f"pause {excess(null, null)[0].std():.4f}, loss {excess(null, null, 1)[0].std():.4f}")
    rng = np.random.default_rng(1)
    print("planted extra pauses among pairs that would not pause: p <= .05, and also a 95% interval above zero")
    for q in (0, 0.03, 0.05, 0.08, 0.1, 0.15, 0.2):
        hit = both = 0
        for s in range(min(400, moves)):
            real = null[s].copy()
            real[:, 0] += rng.binomial((real[:, 2] - real[:, 0] - real[:, 1]).astype(int), q)
            v = verdict(real, null)
            hit += v["p"] <= 0.05
            both += v["p"] <= 0.05 and v["half"] < v["x"]
        print(f"  {q:.2f}: {hit / min(400, moves):.0%}, {both / min(400, moves):.0%}")


def reading(v, real, before, sounds, mixed):
    same = lambda u: u["p"] <= 0.05 and u["x"] * np.sign(v["x"]) >= abs(v["x"]) / 2
    if (real[:, 2] >= PAIRS).sum() < ENCOUNTERS:
        return "too few cases"
    if v["p"] <= 0.05 and v["half"] < abs(v["x"]):
        if same(before):
            return "already under way before the coda"
        if same(mixed):
            return "made by the detector"
        if any(map(same, sounds)):
            return "after any sound"
        return "falls silent after a coda" if v["x"] > 0 else "clicks on after a coda"
    if v["p"] > 0.05 and abs(v["x"]) + v["half"] <= SMALL:
        return "no change of more than 8 points"
    return "undetermined"


def mixtures(D):
    """#1171's recordings added to themselves 13 to 25 minutes later: caller from one half, listener from the other."""
    import beat_pace_posthoc as post

    out = []
    for date in hc.bp.HELD_OUT:
        t0, d0 = hc.read(D / "S08K" / f"{date}.npy")
        for later in post.LATER:
            time, delay = hc.read(D / "S08K" / "mix" / f"{date}-{later}.npy")
            own = post.known(time, delay, t0, d0), post.known(time, delay, t0 - 60 * later, d0)
            only = own[0] & ~own[1], own[1] & ~own[0]
            T = []
            for n, i in enumerate(hc.bp.follow(time, delay)):
                B = hc.bp.Train(n, time[i], delay[i])
                B.z = delay[i][np.append(True, np.diff(time[i]) > hc.bp.REPEAT)]
                B.half = post.side((only[0][i].mean(), only[1][i].mean()), post.ALIEN[0])
                T.append(B)
            calls = []
            for t, u, way in hc.codas(hc.runs(time, delay), delay):
                q = (time >= t - 1e-6) & (time <= u + 1e-6) & (np.abs(delay - way) < 0.15)
                half = post.side((only[0][q].mean(), only[1][q].mean()), post.ALIEN[0])
                if half:
                    calls.append((t, u, way, half))
            out.append({"name": f"{date}-{later}", "enc": date, "tracks": T, "end": time[-1], "calls": calls,
                        "lo": np.array([x.t[0] for x in T]), "hi": np.array([x.t[-1] for x in T]),
                        "only": lambda half, B: B.half and half[0] != B.half})
    return out


def logistic(X, y, ridge=1.0):
    X = np.column_stack([np.ones(len(X)), X])
    b = np.zeros(X.shape[1])
    L = np.diag([0.0] + [ridge] * (X.shape[1] - 1))
    for _ in range(50):
        p = 1 / (1 + np.exp(-X @ b))
        step = np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + L, X.T @ (y - p) - L @ b)
        b += step
        if np.abs(step).max() < 1e-9:
            break
    return b


def forecast(recs, moves=40):
    """Leave one encounter out: the listener's own history, then the same plus the average change after a coda."""
    enc = sorted({r["enc"] for r in recs})
    rng = np.random.default_rng((SEED, 7))
    real = {e: np.vstack([cases(r, r["calls"]) for r in recs if r["enc"] == e]) for e in enc}
    away = {e: np.vstack([cases(r, r["calls"], rng.uniform(*MOVE) * rng.choice([-1, 1])) for r in recs if r["enc"] == e for _ in range(moves)]) for e in enc}
    use = [e for e in enc if len(real[e]) >= PAIRS]
    gains, left = [], []
    for e in use:
        A = np.vstack([away[f] for f in enc if f != e])
        mu, sd = A[:, 1:].mean(0), A[:, 1:].std(0)
        b = logistic((A[:, 1:] - mu) / sd, A[:, 0])
        prob = lambda Q: 1 / (1 + np.exp(-(b[0] + ((Q[:, 1:] - mu) / sd) @ b[1:])))
        shift = np.vstack([real[f] for f in enc if f != e])
        shift = (shift[:, 0] - prob(shift)).mean() - (A[:, 0] - prob(A)).mean()
        y, p = real[e][:, 0], prob(real[e])
        own, cue = ((y - p) ** 2).mean(), ((y - np.clip(p + shift, 0.001, 0.999)) ** 2).mean()
        flat = ((y - A[:, 0].mean()) ** 2).mean()
        gains.append(own - cue)
        left.append((y - p).mean() - (away[e][:, 0] - prob(away[e])).mean())
        print(f"   {e}: {len(y)} pairs, {int(y.sum())} pauses, {p.sum():.1f} from own history; Brier constant {flat:.4f}, own {own:.4f}, with coda {cue:.4f}")
    print(f"forecast: mean Brier gain from the coda {np.mean(gains):+.5f}, better on {sum(g > 0 for g in gains)} of {len(use)}; "
          f"pauses beyond own history, equal encounters {np.mean(left):+.4f}")


def score(recs, D, moves, procs):
    seeds = range(-1, moves)
    def ask(label, name, what=0, by=False, rs=recs, **kw):
        enc, both = run(rs, name, seeds, procs, **kw)
        v = show(label, both[0], both[1:], what)
        if by:
            part = excess(both[0], both[1:], what)
            for e, n, x, b in zip(enc, both[0], part[1], part[2]):
                if n[2]:
                    print(f"   {e}: {int(n[what])} of {int(n[2])}, expected {b * n[2]:.1f}")
            print("   leaving out one encounter: " + ", ".join(f"{x:+.3f}" for x in v["left"]))
        return v, both[0]
    v, real = ask("PRIMARY, pause after a coda", "calls", by=True)
    before, _ = ask("pause just before the coda", "calls", shift=EARLY)
    a, _ = ask("pause after ordinary clicks", "clicks")
    b, _ = ask("pause after a burst", "bursts")
    mixed, _ = ask("added recordings, nobody can respond", "calls", rs=mixtures(D))
    ask("track lost after a coda", "calls", what=1)
    ask("track lost just before the coda", "calls", what=1, shift=EARLY)
    ask("pause after the first coda of a bout", "codas", by=True)
    print("READING:", reading(v, real, before, (a, b), mixed))
    forecast(recs)
    print("sensitivity, no vote")
    for gap, after in ((3.0, 4.0), (5.0, 4.0), (4.0, 2.0), (4.0, 10.0)):
        ask(f"   silence {gap:.0f} s, within {after:.0f} s", "calls", gap=gap, after=after)
    ask("   directions 2 ms apart", "calls", apart=2.0)


def self_test():
    class T:
        pass

    def track(t, z=0.0):
        return hc.bp.Train(0, np.asarray(t, float), np.full(len(t), z))

    def made(t):
        B = track(t)
        B.z = np.zeros(len(B.t))
        return B

    from functools import partial

    outcome = partial(globals()["outcome"], gap=3.0, after=10.0)
    s = np.arange(0, 60, 0.5)
    assert outcome(made(s), 30.2, 31, 5) == "none"
    assert outcome(made(s), 30.2, 31, 0.5) is None  # same direction
    assert outcome(made(s), 5, 6, 5) is None  # too little history
    assert outcome(made(np.r_[s[s < 33], s[s > 37]]), 30.2, 31, 5) == "pause"
    assert outcome(made(np.r_[s[s < 30.2], s[s > 34]]), 30.2, 31, 5) == "pause"  # begins with the coda
    assert outcome(made(np.r_[s[s < 28], s[s > 32]]), 30.2, 31, 5) is None  # already silent
    assert outcome(made(s[s < 36]), 30.2, 31, 5) == "loss"
    assert outcome(made(np.r_[s[s < 43], s[s > 47]]), 30.2, 31, 5) == "none"  # too late
    assert outcome(made(np.r_[s[s < 33], s[s > 34.9]]), 30.2, 31, 5) == "none"  # too short
    u = np.arange(0, 60, 1.6)
    assert outcome(made(np.r_[u[u < 33], u[u > 34]]), 30.2, 31, 5) == "none"  # one missed slow click
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data", type=Path)
    for f in ("--test", "--gate"):
        ap.add_argument(f, action="store_true")
    ap.add_argument("--moves", type=int, default=999)
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    if a.test:
        return self_test()
    if a.gate:
        return gate(load(a.data), a.moves, a.procs)
    score(load(a.data), a.data, a.moves, a.procs)


if __name__ == "__main__":
    main()
