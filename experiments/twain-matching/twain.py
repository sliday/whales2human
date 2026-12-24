#!/usr/bin/env python3
"""T-2689: did the humpback Twain match the timing of the calls played to her?

python3 -I twain.py madeup             made-up sessions only (no real answer is used)
python3 -I twain.py rebuild TIMELINE   the published numbers, from Fig. 4C and the timeline
python3 -I twain.py score TIMELINE     the planned score
python3 -I twain.py need               how many exchanges a new session would need
TIMELINE is TimelineOfInteraction.pdf of Zenodo 8247515. Needs numpy and Poppler's pdftotext.
"""
import hashlib
import math
import re
import subprocess
import sys

import numpy as np

# Fig. 4C of McCowan et al. 2023 (PeerJ 11:e16349, CC BY 4.0): seconds of the 27 "E-T pairs".
# First number: silence before the broadcast. Second: silence from the broadcast to Twain's call.
FIG4C = [(26, 37), (11, 6), (9, 12), (11, 8), (10, 17), (8, 11), (12, 10), (10, 17), (10, 13),
         (12, 11), (10, 10), (10, 5), (6, 23), (12, 14),
         (34, 11), (12, 5), (9, 18), (17, 3), (9, 20), (15, 8), (28, 12), (10, 11), (10, 32),
         (19, 3), (21, 3), (11, 27), (11, 15)]
PHASE = [1] * 14 + [2] * 13
FROM_BROADCAST = [0, 14, 20]        # pairs 1, 15, 21: the event before the broadcast was a broadcast
SHA = "5b7462f2e146e5164b1ab44c4814609e1fdaa6a9ede9d3b806b1f9798fab6559"
ALPHA = 0.02                        # upper tail for "she matched"
LOWER = 0.02                        # lower tail for "the opposite"
PERM = 1999


def matched(x, y):
    """The authors' rule: the smaller part is at least 41% of the sum (rounded to whole percent)."""
    s = np.minimum(x, y) / (np.asarray(x) + y)
    return np.floor(100 * s + .5) >= 41


def odds(m, ph):
    a, n1 = m[ph == 1].sum(), (ph == 1).sum()
    b, n2 = m[ph == 2].sum(), (ph == 2).sum()
    if min(a, n1 - a, b, n2 - b) == 0:
        a, b, n1, n2 = a + .5, b + .5, n1 + 1, n2 + 1
    o = (a / (n1 - a)) / (b / (n2 - b))
    z = math.log(o) / math.sqrt(1 / a + 1 / (n1 - a) + 1 / b + 1 / (n2 - b))
    return o, math.erfc(abs(z) / math.sqrt(2))


def residuals(a, ly, ph):
    """Take out of a: each phase's average, a steady drift in each phase, her previous delay."""
    n = len(ly)
    cols = []
    for p in np.unique(ph):
        i = np.where(ph == p)[0]
        c = np.zeros(n)
        c[i] = 1
        cols.append(c)
        if len(i) > 2:
            d = np.zeros(n)
            d[i] = np.arange(len(i)) - (len(i) - 1) / 2
            cols.append(d)
    cols.append(np.r_[ly.mean(), ly[:-1]])
    q, _ = np.linalg.qr(np.array(cols).T)
    return a - q @ (q.T @ a)


def link(x, y, ph, rng, perm=PERM):
    """Partial correlation of log delays, with both tails from shuffles inside each phase."""
    lx, ly = np.log(x), np.log(y)
    a, b = residuals(lx, ly, ph), residuals(ly, ly, ph)
    norm = math.sqrt((a @ a) * (b @ b))
    order = np.argsort(rng.random((perm, len(b))) + 10 * np.asarray(ph), axis=1)
    base = np.argsort(np.asarray(ph), kind="stable")
    sh = np.empty_like(order)
    sh[:, base] = order
    s = b[sh] @ a
    o = a @ b
    return o / norm, (1 + (s >= o - 1e-12).sum()) / (perm + 1), (1 + (s <= o + 1e-12).sum()) / (perm + 1)


def mirror(x, y, ph):
    """The same number with the NEXT silence before a broadcast, which she cannot have heard yet."""
    x2, y2, p2 = np.log(x[1:]), np.log(y[:-1]), ph[:-1]
    a, b = residuals(x2, y2, p2), residuals(y2, y2, p2)
    return (a @ b) / math.sqrt((a @ a) * (b @ b))


def rule(x, y, ph, rng, perm=PERM):
    r, up, lo = link(x, y, ph, rng, perm)
    m = mirror(x, y, ph)
    v = "matched" if up <= ALPHA and r > m else "opposite" if lo <= LOWER else "not shown"
    return v, r, up, lo, m


# ---------- made-up sessions ----------

def session(whale, people, rng, length=1150):
    """One session, event by event. Returns pairs by the authors' rule."""
    g = rng.standard_normal
    drift, prev_y, last_t = g(), 11., None
    ev = [(0., "E"), (17., "E"), (43., "E")]
    t = 43.
    out = []
    before = 26.                    # silence before the present broadcast
    while t < length:
        ph = 1 if t < 413 else 2    # 11:26:31 less 11:19:38, the first agitated blow
        s = .45 if ph == 1 else .75
        drift = .8 * drift + .6 * g()
        # the moment of her next call
        if whale == "clock":        # her own beat, whatever is played
            c = (22 if ph == 1 else 25) * math.exp(.35 * (.8 * drift + .6 * g()))
            nxt = (last_t if last_t is not None else t) + c
            while nxt <= t:
                nxt += .5
        elif whale == "own delay":  # answers after a delay of her own
            nxt = t + 11 * math.exp(s * g())
        elif whale == "own delay, drifting":
            nxt = t + 11 * math.exp(s * (.8 * drift + .6 * g()))
        elif whale == "follows":    # every answer follows the last silence; scatter gives 64% matches
            nxt = t + before * math.exp(.40 * g())
        else:
            raise ValueError(whale)
        patience = 30 * math.exp(.2 * g()) + (10 if len(ev) == 3 else 0)
        if nxt - t > max(patience, 0):          # no answer in time: they play again
            ev.append((t + patience, "E"))
            before, t = patience, t + patience
            continue
        y = nxt - t
        if y >= 2:
            out.append((before, y, ph))
            prev_y = y
        last_t = nxt
        if people == "steady":      # play about ten seconds after her call
            w = 10.5 * math.exp((.2 if ph == 1 else .4) * g())
        elif people == "copy":      # the people take over her last delay
            w = min(40, max(3, prev_y * math.exp(.3 * g())))
        else:
            raise ValueError(people)
        ev.append((nxt, "T"))
        before, t = w, nxt + w
        ev.append((t, "E"))
    x, y, ph = (np.array(v) for v in zip(*out))
    return np.maximum(np.round(x), 1), np.maximum(np.round(y), 1), ph


def usable(x, y, ph):
    return (ph == 1).sum() >= 6 and (ph == 2).sum() >= 6


def madeup():
    rng = np.random.default_rng(20261224)
    print("Whole made-up sessions, 2,000 each. Shares of sessions.")
    print(f"{'whale':<22}{'people':<8}{'pairs':>6}{'match1':>8}{'match2':>8}{'OR>=9.9':>9}{'pub p<.05':>10}"
          f"{'matched':>9}{'opposite':>9}{'r':>7}")
    for w in ("clock", "own delay", "own delay, drifting", "follows"):
        for p in ("steady", "copy"):
            n, m1, m2, big, pub, yes, opp, rr = [], [], [], [], [], [], [], []
            while len(n) < 2000:
                x, y, ph = session(w, p, rng)
                if not usable(x, y, ph):
                    continue
                m = matched(x, y)
                o, pv = odds(m, ph)
                v, r, *_ = rule(x, y, ph, rng, 399)
                n.append(len(x)); m1.append(m[ph == 1].mean()); m2.append(m[ph == 2].mean())
                big.append(o >= 9.9); pub.append(pv < .05 and o > 1)
                yes.append(v == "matched"); opp.append(v == "opposite"); rr.append(r)
            print(f"{w:<22}{p:<8}{np.mean(n):6.0f}{np.mean(m1):8.2f}{np.mean(m2):8.2f}{np.mean(big):9.3f}"
                  f"{np.mean(pub):10.3f}{np.mean(yes):9.3f}{np.mean(opp):9.3f}{np.median(rr):7.2f}")
    print()
    print("Answers made up, silences before the broadcasts as in Fig. 4C (27 pairs), 2,000 each.")
    x = np.array([a for a, _ in FIG4C], float)
    ph = np.array(PHASE)
    s = np.where(ph == 1, .5, .8)
    g = rng.standard_normal
    for name in ("own delay", "own delay, drifting", "follows, every answer", "follows, phase 1 only",
                 "follows, 1 answer in 3", "follows, 2 answers in 3"):
        res, rr, one, m1 = [], [], [], []
        for _ in range(2000):
            own = np.log(11) + s * g(27)
            if name == "own delay, drifting":
                d = np.zeros(27); d[0] = g()
                for i in range(1, 27):
                    d[i] = .8 * d[i - 1] + .6 * g()
                own = np.log(11) + s * (.8 * d + .6 * g(27))
            near = np.log(x) + rng.uniform(-.36, .36, 27)       # inside the authors' limits
            if name == "follows, every answer":
                own = np.log(x) + .40 * g(27)                   # scatter that gives 64% matches
            elif name == "follows, phase 1 only":
                own = np.where(ph == 1, np.log(x) + .40 * g(27), own)
            elif name[9:10] in "12" and name[9:10]:
                own = np.where(rng.random(27) < int(name[9]) / 3, near, own)
            y = np.maximum(np.round(np.exp(own)), 1)
            v, r, *_ = rule(x, y, ph, rng, 399)
            res.append(v); rr.append(r); m1.append(matched(x, y)[ph == 1].mean())
            i = ph == 1
            one.append(link(x[i], y[i], ph[i], rng, 399)[1] <= ALPHA)
        print(f"{name:<24} matches in phase 1 {np.mean(m1):.2f}  matched {np.mean([v == 'matched' for v in res]):.3f}"
              f"  opposite {np.mean([v == 'opposite' for v in res]):.3f}  r: 5% point {np.quantile(rr, .05):+.2f}, "
              f"middle {np.median(rr):+.2f}, 95% point {np.quantile(rr, .95):+.2f}  phase 1 alone {np.mean(one):.3f}")


# ---------- the real session ----------

def timeline(path):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("not the expected file")
    text = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, check=True).stdout
    clock, hyd = [], []
    for line in text.split("\n"):
        m = re.match(r"\x0c?(11:\d\d(?::\d\d)?)\s*(?:([ET]\d+)\s+([YN]))?\s*$", line)
        if m:
            clock.append((m[1], m[2]))
            continue
        m = re.match(r"\s*(B\d|Head Lunge)?\s*(\d+):(\d\d)\s*$", line)
        if m:
            hyd.append((m[1], int(m[2]) * 60 + int(m[3])))
    assert len(clock) == len(hyd) == 82
    ev = []
    for (c, name), (other, h) in zip(clock, hyd):
        p = c.split(":")
        t = (int(p[1]) - 16) * 60 + int(p[2]) if len(p) == 3 else h      # T33 has no seconds on the clock
        if name or other:
            ev.append((t, name or other))
    return ev


def pairs_from(ev):
    """Every broadcast: silence before it, delay to Twain's call if she called before the next broadcast."""
    blow = {n: t for t, n in ev if n[0] == "B"}
    calls = [(t, n) for t, n in ev if re.match(r"[ET]\d", n)]
    rows = []
    for i, (t, n) in enumerate(calls):
        if n[0] != "E" or i == 0:
            continue
        nx = calls[i + 1] if i + 1 < len(calls) else (None, "-")
        ph = 1 if t < blow["B3"] else 2 if t < blow["B6"] else 3
        rows.append((n, calls[i - 1][1], t - calls[i - 1][0], nx[1], None if nx[1][0] != "T" else nx[0] - t, ph))
    return rows


def rebuild(path):
    x, y = (np.array(v, float) for v in zip(*FIG4C))
    ph = np.array(PHASE)
    m = matched(x, y)
    o, p = odds(m, ph)
    print(f"Fig. 4C by the authors' rule: phase 1 {m[ph == 1].sum()}/14, phase 2 {m[ph == 2].sum()}/13, "
          f"odds ratio {o:.1f}, p {p:.3f}. Published: 9.9, p .016")
    print("Every broadcast after the first, timeline clock: silence before (s), Twain's delay (s)")
    for r in pairs_from(timeline(path)):
        print("  ", *r)


def score(path):
    rng = np.random.default_rng(27)
    x, y = (np.array(v, float) for v in zip(*FIG4C))
    ph = np.array(PHASE)
    m = matched(x, y)

    def row(name, x, y, ph):
        v, r, up, lo, mi = rule(x, y, ph, rng, 19999)
        print(f"{name:<44} n {len(x):2d}  r {r:+.2f}  upper p {up:.4f}  lower p {lo:.4f}  mirror {mi:+.2f}  {v}")
    row("PLANNED: all 27 pairs", x, y, ph)
    row("phase 1 alone", x[:14], y[:14], ph[:14])
    row("phase 2 alone", x[14:], y[14:], ph[14:])
    k = np.ones(27, bool)
    k[FROM_BROADCAST] = False
    row("without pairs 1, 15, 21", x[k], y[k], ph[k])
    t = [(a, max(b, 1), c) for _, _, a, _, b, c in pairs_from(timeline(path)) if b is not None and c < 3]
    row("timeline, every answered broadcast", *(np.array(v, float) for v in zip(*t)))
    s1, s2, so = [], [], []
    for _ in range(19999):
        z = np.r_[y[rng.permutation(14)], y[14 + rng.permutation(13)]]
        q = matched(x, z)
        s1.append(q[:14].sum()); s2.append(q[14:].sum()); so.append(odds(q, ph)[0])
    for name, o, s in (("phase 1", m[:14].sum(), s1), ("phase 2", m[14:].sum(), s2)):
        s = np.array(s)
        print(f"matches by the authors' rule, {name}: {o}; her delays shuffled inside the phase: middle "
              f"{np.median(s):.0f}, average {s.mean():.1f}, 95% range {np.quantile(s, .025):.0f} to "
              f"{np.quantile(s, .975):.0f}, share as high {(s >= o).mean():.3f}")
    so = np.array(so)
    print(f"odds ratio of the phases after shuffling: middle {np.median(so):.1f}, share 9.9 or more "
          f"{(so >= odds(m, ph)[0] - 1e-9).mean():.3f}")


def need():
    """New sessions: silences before the calls drawn by lot from 5 to 40 s, or steady at about 10 s."""
    rng = np.random.default_rng(5)
    g = rng.standard_normal
    print("Share of sessions in which the rule says 'matched' (phases: two halves).")
    for how in ("by lot, 5 to 40 s", "steady, about 10 s"):
        for n in (12, 20, 30, 40, 60, 100, 150):
            out = {}
            for w in ("own delay", "follows, every answer", "follows, 1 answer in 3"):
                c = 0
                for _ in range(1000):
                    x = np.exp(rng.uniform(math.log(5), math.log(40), n)) if how[0] == "b" else 10.5 * np.exp(.2 * g(n))
                    y = np.log(11) + .65 * g(n)
                    if "every" in w:
                        y = np.log(x) + .40 * g(n)
                    elif "1 answer" in w:
                        y = np.where(rng.random(n) < 1 / 3, np.log(x) + rng.uniform(-.36, .36, n), y)
                    c += rule(x, np.exp(y), np.repeat([1, 2], [n // 2, n - n // 2]), rng, 399)[0] == "matched"
                out[w] = c / 1000
            print(f"{how:<20} {n:4d} exchanges  " + "  ".join(f"{k}: {v:.2f}" for k, v in out.items()))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode in ("madeup", "need"):
        {"madeup": madeup, "need": need}[mode]()
    elif mode in ("rebuild", "score") and len(sys.argv) == 3:
        {"rebuild": rebuild, "score": score}[mode](sys.argv[2])
    else:
        sys.exit(__doc__)
