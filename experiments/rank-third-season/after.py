"""Post hoc, after the score: which days carry it, and does it hold by encounter? Needs NumPy.
python3 -I after.py
"""
import datetime as dt, importlib.util, pathlib
import numpy as np
s = importlib.util.spec_from_file_location("rank", pathlib.Path(__file__).resolve().parent / "rank.py")
R = importlib.util.module_from_spec(s)
s.loader.exec_module(R)
for name, which, per in (("2017-2018", "season", 1), ("2019-2020", "heading", 2)):
    files = R.load(which, per)
    for way in R.WAYS:
        rows = R.pair_minutes(files, way)
        day, site, w, real, met, z = R.measure(rows)
        gap, days = real - met, np.unique(day)
        date = {d: dt.datetime.strptime(d[3:], "%Y%m%d") for d in days}
        met_no, last, n = {}, None, 0
        for d in sorted(days, key=lambda d: (d[:3], date[d])):             # an encounter ends after three days without whales
            n += last is None or d[:3] != last[:3] or (date[d] - date[last]).days > 3
            met_no[d], last = n, d
        enc = np.array([met_no[d] for d in day])
        print(f"{name}, {way}: {len(days)} days in {n} encounters")
        for d in sorted(days, key=lambda d: -w[day == d].sum())[:6]:
            m = day == d
            print(f"   {d} encounter {met_no[d]}: {m.sum()} pair-minutes, weight {w[m].sum() / w.sum():.0%}, real {(w * real)[m].sum() / w[m].sum():+.2f}, less strangers {(w * gap)[m].sum() / w[m].sum():+.2f}")
        rng = np.random.default_rng(0)
        v = R.interval(enc, w * gap, w, rng)
        top = max(set(enc), key=lambda e: w[enc == e].sum())
        m = enc != top
        u = R.interval(enc[m], (w * gap)[m], w[m], rng)
        print(f"   by encounter {v[0]:+.3f} ({v[1]:+.3f} to {v[2]:+.3f}); without the heaviest, {w[~m].sum() / w.sum():.0%} of the weight, {u[0]:+.3f} ({u[1]:+.3f} to {u[2]:+.3f}), {m.sum()} pair-minutes")
        # strangers only from other encounters
        far = np.array([np.mean([w[k] @ np.cos(2 * np.angle(z[i, a] - z[k, b])) / w[k].sum() for a in (0, 1) for b in (0, 1)])
                        if (k := (enc != enc[i]) & (site == site[i])).any() else np.nan for i in range(len(w))])
        g = np.isfinite(far)
        x = R.interval(day[g], (w * (real - far))[g], w[g], rng)
        print(f"   strangers from other encounters only {x[0]:+.3f} ({x[1]:+.3f} to {x[2]:+.3f})")
