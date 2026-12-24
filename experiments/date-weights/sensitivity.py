"""Checks asked for in the review of #2251 by @siriusfreak and @crimeacs. All of them after the score. None decides anything.

  sensitivity.py D PART     D as for moves.py. PART is 'lead' (point 4), 'time' (3), or 'once', 'page', 'all' (1 and 2)
                            for a set of gaps as in replies.py

1. How much of the weighted gain depends on the way dates are put together: three estimates of the spread between dates,
   an error of its own for each date, equal votes with a plain t interval, without the date with 23 gaps, and the seven
   dates outside the primary set.
2. What a broken pairing gives. If it makes the forecast worse, beating it is easy.
3. The rule for codas credited to two whales with a limit on time.
4. The one lead, belly down after 1+1+3, on its own: without each date, and allowing for the number of cells looked at.
Needs numpy, scipy.
"""
import csv
import importlib.util
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.stats import binom, t as student

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m                            # so that worker processes find its functions
    spec.loader.exec_module(m)
    return m


rp, mv = load("replies"), load("moves")
og, pl, sc = rp.og, rp.pl, mv.sc
TABLE = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
SMALL, KIND, BELLY, QUESTIONS = "2014-04-24", "1+1+3", 2, ("everything", "timing", "just started")


def line(name, g, se, tau2=None):
    """Weighted mean with a 95% interval as in pool.py, for a spread between dates that is given or found by REML."""
    k = len(g)
    if tau2 is None:
        mean, err, tau, w = pl.pool(g, se)
    else:
        w = 1 / (se ** 2 + tau2)
        mean, tau = (w * g).sum() / w.sum(), np.sqrt(tau2)
        err = np.sqrt(max(1, (w * (g - mean) ** 2).sum() / (k - 1)) / w.sum())
        w = w / w.sum()
    lo, hi = pl.interval(mean, err, k)
    print(f"    {name:44} {mean:+.4f} ({lo:+.4f} to {hi:+.4f}), spread {tau:.3f}, largest weight {w.max():.0%}, above zero {(g > 0).sum()} of {k}")


def spreads(g, se):
    """Spread between dates squared: DerSimonian and Laird, then Paule and Mandel."""
    k, w = len(g), 1 / se ** 2
    q = (w * (g - (w * g).sum() / w.sum()) ** 2).sum()
    dl = max(0, (q - k + 1) / (w.sum() - (w ** 2).sum() / w.sum()))

    def excess(tau2):
        w = 1 / (se ** 2 + tau2)
        return (w * (g - (w * g).sum() / w.sum()) ** 2).sum() - k + 1

    lo, hi = 0., 10.
    if excess(0) > 0:
        for _ in range(200):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if excess(mid) > 0 else (lo, mid)
    return dl, lo


def own_errors(x, date, rec):
    """Standard error of each date from its own recordings only, 0 if it has just one."""
    out = []
    for d in np.unique(date):
        r = np.bincount(np.unique(rec[date == d], return_inverse=True)[1], x[date == d] - x[date == d].mean())
        out.append(np.sqrt((r ** 2).sum() * len(r) / max(1, len(r) - 1)) / (date == d).sum() if len(r) > 1 else 0)
    return np.array(out)


def clock(r):
    """Second of the day at which a coda of the table starts: when the tag went on, plus the time since then."""
    h, m, s = map(int, r["TagOnTime"].split(":"))
    return 3600 * h + 60 * m + s + float(r["TsTo"])


def near(path):
    """As rp.disputed, but the two codas must start within 10 s of each other on the clocks of the two tags, or within 10 s of
    a whole hour apart: on 2015-03-31 one clock is an hour off. Also prints how far apart all matched pairs are."""
    day, own, far, bad = {**og.DEV, **og.REUSED}, {}, [], set()
    with open(path, encoding="utf-8", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), start=2):
            if r["Tag"] in day and r["Focal"] == "1.0":
                n = int(float(r["nClicks"]))
                own.setdefault((day[r["Tag"]], n), []).append((i, r["Tag"], np.array([float(r[f"ICI{k}"]) for k in range(1, min(n, 41))]), r))
    for (d, _), v in own.items():
        for i, a in enumerate(v):
            for b in v[i + 1:]:
                if a[1] != b[1] and len(a[2]) and np.abs(a[2] - b[2]).max() < .002:
                    apart = abs(clock(a[3]) - clock(b[3]))
                    far.append((d, apart))
                    if apart < 10 or abs(apart - 3600) < 10:
                        bad |= {a[0], b[0]}
    apart = np.array([q for _, q in far])
    print(f"  {len(far)} pairs match: {(apart < 10).sum()} within 10 s, {(abs(apart - 3600) < 10).sum()} an hour apart (all on "
          f"{', '.join(sorted({d for d, q in far if abs(q - 3600) < 10}))}), {((apart >= 10) & (abs(apart - 3600) >= 10)).sum()} further apart (all on "
          f"{', '.join(sorted({d for d, q in far if q >= 10 and abs(q - 3600) >= 10}))})")
    return bad


def timing(path, part):
    opps, recs, ftr, days = rp.setup(path, part)
    date, rec = rp.labels(opps)
    g = rp.gains(opps, ftr, og.cols(ftr[1], og.a_matrix(opps, recs), rp.MODELS), days, QUESTIONS)
    print(f"== {part}: {len(opps)} gaps, {len(days)} dates, tags with a gap: {len({o['key'][0] for o in opps})}")
    for q in QUESTIONS:
        d, m, se = rp.together(g[q], date, rec)
        print(f"  {q}, bits per gap (95% interval)")
        half = student.ppf(.975, len(m) - 1) * m.std(ddof=1) / np.sqrt(len(m))
        print(f"    {'equal votes, plain t interval':44} {m.mean():+.4f} ({m.mean() - half:+.4f} to {m.mean() + half:+.4f})")
        line("weighted, as planned", m, se)
        for name, tau2 in zip(("spread by DerSimonian and Laird", "spread by Paule and Mandel"), spreads(m, se)):
            line(name, m, se, tau2)
        own = own_errors(g[q], date, rec)
        if own.all():
            line("each date with an error of its own", m, own)
        else:
            print(f"    each date with an error of its own           not possible, {(own == 0).sum()} dates have one recording")
        some = d != SMALL
        line(f"without {SMALL} (equal votes {m[some].mean():+.4f})", m[some], se[some])
        if part == "all":
            other = ~np.isin(d, sorted(set(og.DEV.values())))
            line(f"only the other seven dates, {np.isin(date, d[other]).sum()} gaps", m[other], se[other])
    with ProcessPoolExecutor(4 if part == "all" else 2) as ex:
        null = list(ex.map(rp.null_job, [(path, part, "shift", s) for s in range(200)], chunksize=5))
    for q in (*QUESTIONS, "rest of timing"):
        v = np.array([r[q][:2] for r in null])
        print(f"  200 broken pairings, {q}: equal votes mean {v[:, 0].mean():+.4f}, 95% below {np.quantile(v[:, 0], .95):+.4f}; "
              f"weighted mean {v[:, 1].mean():+.4f}, 95% below {np.quantile(v[:, 1], .95):+.4f}, largest {v[:, 1].max():+.4f}")


def limited(path):
    print("== all, with a limit on time in the rule for codas credited to two whales")
    out = near(path)
    opps, recs, _ = og.build([r for r in og.read(path) if r["row"] not in out])
    ftr, days = og.assemble(opps), sorted({o["date"] for o in opps})
    date, rec = rp.labels(opps)
    g = rp.gains(opps, ftr, og.cols(ftr[1], og.a_matrix(opps, recs), rp.MODELS), days, QUESTIONS)
    for q in QUESTIONS:
        _, m, se = rp.together(g[q], date, rec)
        line(f"{q}, {len(opps)} gaps", m, se)


def lead(root):
    print("== belly down after 1+1+3, of gravity: 95% interval, p of its t value, p against 2,000 turned exchanges")
    for part in ("labelled", "compass"):
        data, c = mv.real(root, part)
        e, turn = mv.steady_leftovers(sc.views(data), c), mv.turned(c, 2000, np.random.default_rng(1079))
        for without in ("", *np.unique(c.date)) if part == "labelled" else ("",):
            cells = mv.reactions(e, c, turn, without)[0]
            d, b, err = cells[KIND]
            if without and without not in mv.reactions(e, c, turn)[0][KIND][0]:
                continue
            mean, sd = pl.pool(b[:, 0, BELLY], err[:, BELLY])[:2]
            z = pl.pool(b[:, :, BELLY].T, err[:, BELLY])[0]
            z, k = abs(z - z[1:].mean()), len(d)
            lo, hi = pl.interval(mean, sd, k)
            name = part + (f", without {without}" if without else "")
            print(f"  {name:32} {mean:+.4f} ({lo:+.4f} to {hi:+.4f}), {(b[:, 0, BELLY] > 0).sum()} of {k} dates up, "
                  f"p {2 * student.sf(abs(mean / sd), k - 1):.3f}, {sc.tail(z[0], z[1:]):.3f}")
            if not without:
                up = (b[:, 0, BELLY] > 0).sum()
                for cellcount, what in ((len(cells), "kinds"), (len(cells) * 5, "kinds and measures")):
                    lo, hi = pl.interval(mean, sd, k, 1 - .05 / cellcount)
                    print(f"      allowing for {cellcount} {what}: {lo:+.4f} to {hi:+.4f}")
                print(f"      {up} or more of {k} dates up by luck: {binom.sf(up - 1, k, .5):.3f}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit("--help" not in sys.argv)
    root, what = sys.argv[1:]
    table = str(Path(root) / TABLE)
    lead(root) if what == "lead" else limited(table) if what == "time" else timing(table, what)
