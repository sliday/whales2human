"""Does a hunting whale swim toward the depth where a companion has just buzzed?  Written from plan.md alone.
Usage: calc.py <data folder>   prints the numbers and writes result.json next to this file.
Needs clicks.npz (made once from clall.txt by cache_clicks.py; made here if it is missing)."""
import json, os, subprocess, sys, warnings
import numpy as np

DATA, HERE = sys.argv[1], os.path.dirname(os.path.abspath(__file__))
SEED, DRAWS = 20261224, 4999
DATES = {
    "2003-09-10 Mediterranean": {"sw03_253a": 0.0, "sw03_253b": 582.55, "sw03_253c": 2363.91},
    "2018-05-20 Dominica": {"sw18_140a": 0.0, "sw18_140b": 2093.46},
    "2019-08-29 Norway": {"sw19_241a": 1567067565.2, "sw19_241b": 1567071795.2},
    "2021-08-03 Azores": {"sw21_215a": 0.0, "sw21_215b": 13570.05}}


def baseline_minutes():
    import rdata
    warnings.simplefilter("ignore")
    d = rdata.conversion.convert(rdata.parser.parse_file(os.path.join(DATA, "S160W", "Supplementary_data.Rdata")))
    ind, t, ok = d["mtab"]["ind"].astype(str).values, d["mtab"]["datetime"].values, np.asarray(d["fitBool_baseline"], bool)
    return {tag: np.sort(t[(ind == tag) & ok]) for tag in DATES["2019-08-29 Norway"]}


class Whale:
    def __init__(self, tag, t, z, offset, base):
        self.tag, self.t, self.z, self.base = tag, t + offset, z, base
        t = self.t
        gap = np.diff(t)
        # hunts
        cut = np.flatnonzero(gap >= 480)
        first, last = np.r_[0, cut + 1], np.r_[cut, len(t) - 1]
        self.hunts = np.array([(t[a], t[b]) for a, b in zip(first, last) if t[b] - t[a] >= 600 and np.median(z[a:b + 1]) >= 200])
        # buzzes: runs of >= 10 gaps under 0.1 s, then runs less than 1 s apart joined
        fast = np.r_[False, gap < 0.1, False].astype(int)
        up, down = np.flatnonzero(np.diff(fast) == 1), np.flatnonzero(np.diff(fast) == -1)   # gaps up..down-1 are fast
        runs = [[t[a], t[b]] for a, b in zip(up, down) if b - a >= 10]
        self.buzz = []
        for a, b in runs:
            if self.buzz and a - self.buzz[-1][1] < 1:
                self.buzz[-1][1] = b
            else:
                self.buzz.append([a, b])
        self.buzz = np.array(self.buzz)
        self.buzz_len = float(np.median(self.buzz[:, 1] - self.buzz[:, 0]))
        self.fit()

    def depth(self, x):
        i = np.clip(np.searchsorted(self.t, x, side="right"), 1, len(self.t) - 1)
        near = np.minimum(x - self.t[i - 1], self.t[i] - x) <= 10
        ok = near & (x >= self.t[0]) & (x <= self.t[-1])
        return np.where(ok, np.interp(x, self.t, self.z), np.nan)

    def hunt(self, x):
        """number of the hunt that holds x, else -1, and seconds since it began"""
        i = np.searchsorted(self.hunts[:, 0], x, side="right") - 1
        ok = (i >= 0) & (x <= self.hunts[np.maximum(i, 0), 1])
        return np.where(ok, i, -1), np.where(ok, x - self.hunts[np.maximum(i, 0), 0], np.nan)

    def features(self, x):
        z, (h, since) = self.depth(x), self.hunt(x)
        with np.errstate(divide="ignore", invalid="ignore"):
            lg = np.where(since > 0, np.log(np.where(since > 0, since, 1) / 60), np.nan)
        c = z - self.med
        return np.column_stack([np.ones_like(x), z - self.depth(x - 60), z - self.depth(x - 20), c, c * c, lg, lg * lg])

    def fit(self):
        x = np.concatenate([np.arange(a + 60, b - 60 + 1e-9, 5.0) for a, b in self.hunts])
        z = self.depth(x)
        x = x[z >= 200]
        self.med = float(np.median(self.depth(x)))
        X, y = self.features(x), self.depth(x + 60) - self.depth(x)
        ok = np.isfinite(X).all(axis=1) & np.isfinite(y)
        self.beta = np.linalg.lstsq(X[ok], y[ok], rcond=None)[0]
        self.nfit, self.resid_sd = int(ok.sum()), float(np.std(y[ok] - X[ok] @ self.beta))

    def surplus(self, x):
        """depth change over the next 60 s minus the whale's own forecast (positive down)"""
        return self.depth(x + 60) - self.depth(x) - self.features(x) @ self.beta

    def baseline(self, x):
        if self.base is None:
            return np.ones(len(x), bool)
        i = np.searchsorted(self.base, x, side="right") - 1
        return (i >= 0) & (x - self.base[np.maximum(i, 0)] < 60)


def direction(S, L):
    """counted moments of one sender -> listener, their scores, and the cases as indices into them"""
    start, end = max(S.t[0], L.t[0]) + 70, min(S.t[-1], L.t[-1]) - 130
    m = start + 5.0 * np.arange(int((end - start) // 5) + 1)
    D, z = S.depth(m - 5), L.depth(m)
    hs, _ = S.hunt(m - 5)
    h0, since = L.hunt(m)
    h1, _ = L.hunt(m + 60)
    after = L.surplus(m)
    with np.errstate(invalid="ignore"):
        ok = (hs >= 0) & (D >= 200) & (h0 >= 0) & (h0 == h1) & (since >= 60) & (z >= 200) & (np.abs(D - z) >= 30)
    ok &= np.isfinite(after) & S.baseline(m) & L.baseline(m)
    sign = np.sign(D - z)
    s = m - 5 - S.buzz_len - 60                       # start of the minute before
    before = L.surplus(s)
    before[L.hunt(s)[0] != h0] = np.nan
    idx = np.flatnonzero(ok)
    place = np.full(len(m), -1); place[idx] = np.arange(len(idx))
    cases = []
    for e in S.buzz[:, 1]:
        k = np.flatnonzero((m >= e + 5) & (m <= e + 10) & ok)
        if len(k):
            cases.append(place[k[0]])
    return dict(name=f"{S.tag}>{L.tag}", grid=len(m), after=(sign * after)[idx], before=(sign * before)[idx], cases=np.array(cases, int))


def main():
    cache = os.path.join(HERE, "clicks.npz")
    if not os.path.exists(cache):
        subprocess.run([sys.executable, "-B", os.path.join(HERE, "cache_clicks.py"), DATA], check=True)
    C, base = np.load(cache), baseline_minutes()
    counts, scores, dirs = {}, {}, []
    for date, tags in DATES.items():
        W = {t: Whale(t, C[t + "_t"], C[t + "_z"], o, base.get(t)) for t, o in tags.items()}
        for t, w in W.items():
            print(f"{t}: hunts {len(w.hunts)}, buzzes {len(w.buzz)}, median buzz {w.buzz_len:.3f} s, fit moments {w.nfit}, residual sd {w.resid_sd:.2f} m")
            counts.update({f"{t}_hunts": len(w.hunts), f"{t}_buzzes": len(w.buzz), f"{t}_fit_moments": w.nfit})
            scores[f"{t}_median_buzz_s"], scores[f"{t}_forecast_residual_sd_m"] = round(w.buzz_len, 6), round(w.resid_sd, 6)
        for s in W:
            for l in W:
                if s != l:
                    dirs.append(dict(direction(W[s], W[l]), date=date))
    rng = np.random.default_rng(SEED)
    # sums and numbers over the cases of a direction for the true place (row 0) and every draw
    for d in dirs:
        n, c = len(d["after"]), d["cases"]
        lo, hi = (24, n - 24) if n >= 49 else (1, n - 1)
        if n < 49:
            print("NOTE: too few counted moments for a two-minute step:", d["name"], n)
        k = np.r_[0, rng.integers(lo, hi + 1, DRAWS)] if hi >= lo else np.zeros(DRAWS + 1, int)
        at = (c[None, :] + k[:, None]) % max(n, 1)
        a, b = d["after"][at], d["before"][at]
        both = np.isfinite(b)
        d.update(A=a.sum(1), N=np.full(DRAWS + 1, len(c)), B=np.where(both, b, 0).sum(1), M=both.sum(1), AB=np.where(both, a - b, 0).sum(1))

    def result(sub, num, den):
        v = sum(d[num] for d in sub) / np.maximum(sum(d[den] for d in sub), 1)
        return float(v[0]), float(v[1:].mean()), float((1 + (v[1:] >= v[0] - 1e-12).sum()) / (DRAWS + 1)), float(np.quantile(v[1:], .95))

    print()
    for d in dirs:
        o, m, p, q = result([d], "A", "N")
        print(f"{d['date']:26s}{d['name']:22s} grid {d['grid']:6d} counted {len(d['after']):5d} buzz cases {len(d['cases']):4d} score {o:+8.3f} chance {m:+7.3f} p {p:.4f}")
        counts.update({f"{d['name']}_counted_moments": len(d["after"]), f"{d['name']}_cases": len(d["cases"])})
        scores[f"{d['name']}_score_m"], scores[f"{d['name']}_chance_mean_m"], scores[f"{d['name']}_p"] = round(o, 6), round(m, 6), round(p, 6)
    for date in DATES:
        sub = [d for d in dirs if d["date"] == date]
        o, m, p, q = result(sub, "A", "N")
        counts[f"{date}_cases"], counts[f"{date}_counted_moments"] = sum(len(d["cases"]) for d in sub), sum(len(d["after"]) for d in sub)
        scores[f"{date}_score_m"], scores[f"{date}_chance_mean_m"], scores[f"{date}_p"] = round(o, 6), round(m, 6), round(p, 6)
        print(f"{date:26s} cases {counts[date + '_cases']:4d} score {o:+.4f} chance {m:+.4f} p {p:.4f}")
    main_o, main_m, main_p, main_q = result(dirs, "A", "N")
    bo, bm, bp, _ = result(dirs, "B", "M")
    do, dm, dp, _ = result(dirs, "AB", "M")
    counts["cases_all"], counts["counted_moments_all"] = sum(len(d["cases"]) for d in dirs), sum(len(d["after"]) for d in dirs)
    counts["cases_with_minute_before"], counts["draws"] = int(sum(d["M"][0] for d in dirs)), DRAWS
    loo = {}
    for date in DATES:
        o, m, p, _ = result([d for d in dirs if d["date"] != date], "A", "N")
        loo[date] = o - m
        scores[f"without_{date}_score_minus_chance_m"], scores[f"without_{date}_p"] = round(o - m, 6), round(p, 6)
    scores.update(score_m=round(main_o, 6), chance_mean_m=round(main_m, 6), score_minus_chance_m=round(main_o - main_m, 6), p=round(main_p, 6),
                  chance_95_percent_quantile_m=round(main_q, 6), before_score_m=round(bo, 6), before_chance_mean_m=round(bm, 6), before_p=round(bp, 6),
                  after_minus_before_m=round(do, 6), after_minus_before_chance_mean_m=round(dm, 6), after_minus_before_p=round(dp, 6))
    c1, c2, c3 = main_p <= .05, min(loo.values()) > 0, dp <= .05
    verdict = "not supported" if not c1 else "supported on reused recordings, not a demonstrated response" if c2 and c3 else "inconclusive"
    reason = (f"score {main_o:+.4f} m on {counts['cases_all']} cases, chance {main_m:+.4f} m, one-sided p {main_p:.4f}; 1 p<=.05: {c1}; "
              f"2 above chance without any one date: {c2} (smallest {min(loo.values()):+.4f} m); 3 after beats before: {c3} "
              f"(difference {do:+.4f} m on {counts['cases_with_minute_before']} cases, p {dp:.4f})")
    print(f"\nALL cases {counts['cases_all']} counted {counts['counted_moments_all']} {verdict}: {reason}\nwithout one date: {loo}")
    json.dump(dict(counts=counts, scores=scores, verdict=verdict, verdict_reason=reason, linked_used=[],
                   blocked=None, not_done="far pair 2017-07-05 (needs S148M, never decides), side reports, made-up worlds",
                   saw_published_result=False), open(os.path.join(HERE, "result.json"), "w"), indent=1)


main()
