"""Post hoc checks after the independent review of the next-buzz branch (not part of the frozen verdict).

Usage: python3 -I experiments/next_buzz_indep.py DIR

Reuses the frozen reader and models of next_buzz.py, which is unchanged.
I1 tag coverage, I2 size of the waits, I3 within-dive cyclic rotation of the
cue (the null used by T-1400), I4 the previous and the next buzz's rate,
I5 how well the definition check can tell start-to-start from end-to-start,
I6 the frozen models scored with time_to_next_buzz_s read as end-to-start.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import next_buzz as nb  # noqa: E402

NROT = 2000
NSUB = 10000


def neighbours(x):
    """Rate of the previous and the next listed buzz in the same dive (exact consecutive order)."""
    g = x.groupby("key")
    x["prev_rate"] = np.where(g["order"].shift(1) == x["order"] - 1, g["rate"].shift(1), np.nan)
    x["next_rate"] = np.where(g["order"].shift(-1) == x["order"] + 1, g["rate"].shift(-1), np.nan)
    return x


def ceti_end_to_start(df):
    """CETI reader with time_to_next_buzz_s taken as the wait itself (end to next start)."""
    x = nb.ceti(df)
    g = x.groupby("key")
    nxt_ok = g["order"].shift(-1) == x["order"] + 1
    x["wait"] = np.where(nxt_ok, x["s2s"], np.nan)
    step = x["dur"] + x["s2s"]
    x["start"] = step.groupby(x["key"]).transform(lambda s: s.shift(1).fillna(0.0).cumsum())
    bad = g["s2s"].transform(lambda s: s.isna().cumsum().shift(1).fillna(0) > 0)
    x.loc[bad.astype(bool), "start"] = np.nan
    return x


def gains(x, pb, pf):
    return nb.per_unit(x, pb, pf)


def main():
    d = Path(sys.argv[1])
    raw_dev, raw_test = nb.load(d / "buzz_events.csv"), nb.load(d / "buzz_features.csv")
    dev = nb.eligible(neighbours(nb.features(nb.dswp(raw_dev))), "DSWP")
    x = nb.eligible(neighbours(nb.features(nb.ceti(raw_test))), "CETI")
    med = dev["log_prev_wait_raw"].median()
    dev, x = nb.fill_prev(dev, med), nb.fill_prev(x, med)
    full = nb.RIVAL + ["rate"]
    mR, mF = nb.fit(dev, nb.RIVAL), nb.fit(dev, full)
    pb, pf = nb.predict(mR, x, nb.RIVAL), nb.predict(mF, x, full)
    obs = gains(x, pb, pf)["gain"].mean()
    print("INDEPENDENT REVIEW CHECKS (post hoc)")
    print(f"  frozen gain recomputed {obs:+.6f}")

    # I1. which CETI tags have movement data and a scorable next buzz
    t = raw_test.groupby("unit_id").agg(n=("dive_id", "size"),
                                        move=("depth_mean_m", lambda s: bool(s.notna().any())),
                                        nxt=("time_to_next_buzz_s", lambda s: int(s.notna().sum())))
    mv = t[t["move"]]
    print(f"  I1. CETI tags {len(t)}; with movement data {len(mv)}; of these without a listed next buzz: "
          f"{list(mv.index[mv['nxt'] == 0])} ({', '.join(str(v) for v in mv.loc[mv['nxt'] == 0, 'n'])} buzz)")
    z = nb.features(nb.ceti(raw_test))
    z = z[z["y"].notna()]
    nm = z["depth"].isna()
    print(f"  I1. rows with a listed next buzz {len(z)} on {z['unit'].nunique()} tags; without movement data "
          f"{int(nm.sum())} on {sorted(z.loc[nm, 'unit'].unique())}")

    # I2. size of the scored waits
    w = np.exp(x["y"])
    print(f"  I2. scored wait (end to next start): median {w.median():.1f} s, mean {w.mean():.1f} s, "
          f"quartiles {w.quantile(.25):.1f} to {w.quantile(.75):.1f} s")

    # I3. within-dive cyclic rotation: keeps each dive's run of rates in order, breaks its link to its own wait
    rng = np.random.default_rng(nb.SEED)
    cue = x["rate"].to_numpy(float)
    groups = [np.flatnonzero((x["key"] == k).to_numpy()) for k in x["key"].unique()]
    groups = [ii for ii in groups if len(ii) > 1]
    ge = 0
    for _ in range(NROT):
        r = cue.copy()
        for ii in groups:
            r[ii] = np.roll(cue[ii], int(rng.integers(1, len(ii))))
        ge += gains(x, pb, nb.predict(mF, x, full, ("rate", r)))["gain"].mean() >= obs
    print(f"  I3. within-dive cyclic rotation ({NROT} draws, {len(groups)} dives rotated): "
          f"p = {(1 + ge) / (1 + NROT):.4f}")

    # I4. the neighbouring buzzes' rates
    nxt = nb.RIVAL + ["next_rate"]
    dn = dev[dev["next_rate"].notna()]
    nb.summary("I4a. placebo: next buzz's rate instead of own (future)",
               gains(x, pb, nb.predict(nb.fit(dn, nxt), x, nxt)))
    dp, xp = dev[dev["prev_rate"].notna()], x[x["prev_rate"].notna()]
    rp = nb.RIVAL + ["prev_rate"]
    nb.summary("I4b. previous buzz's rate added to the rival (known)",
               gains(xp, nb.predict(nb.fit(dp, nb.RIVAL), xp, nb.RIVAL), nb.predict(nb.fit(dp, rp), xp, rp)))
    nb.summary("I4c. own rate beyond rival + previous buzz's rate",
               gains(xp, nb.predict(nb.fit(dp, rp), xp, rp), nb.predict(nb.fit(dp, rp + ["rate"]), xp, rp + ["rate"])))
    print(f"  I4. corr(own rate, next buzz's rate) CETI {np.corrcoef(x['rate'], x['next_rate'])[0, 1]:.3f}, "
          f"DSWP {np.corrcoef(dev['rate'], dev['next_rate'])[0, 1]:.3f}")

    # I5. can the definition check tell the two readings apart? Subsample DSWP pairs to the CETI size.
    a = nb.dswp(raw_dev)
    a = a[a["wait"].notna()]
    e2s, dur = a["wait"].to_numpy(), a["dur"].to_numpy()
    s2s = e2s + dur
    c = raw_test["time_to_next_buzz_s"].dropna()
    n, low = len(c), float(c.min())
    print(f"  I5. DSWP pairs {len(a)}: end-to-start below own duration {np.mean(e2s < dur):.4f}; "
          f"CETI rows with time_to_next {n}, lowest {low:.2f} s")
    rng = np.random.default_rng(nb.SEED)
    none_below = min_e = min_s = both = 0
    for _ in range(NSUB):
        i = rng.choice(len(a), n, replace=False)
        nb_ok, me_ok = not (e2s[i] < dur[i]).any(), e2s[i].min() >= low
        none_below += nb_ok
        min_e += me_ok
        both += nb_ok and me_ok
        min_s += s2s[i].min() >= low
    print(f"  I5. random {n} DSWP pairs ({NSUB} draws): no end-to-start wait below its duration "
          f"{none_below / NSUB:.3f}; lowest end-to-start >= {low:.2f} s {min_e / NSUB:.3f}; "
          f"both {both / NSUB:.3f}; lowest start-to-start >= {low:.2f} s {min_s / NSUB:.3f}")

    # I6. frozen DSWP models, CETI column read as end-to-start
    xe = nb.fill_prev(nb.eligible(nb.features(ceti_end_to_start(raw_test)), "CETI read as end-to-start (I6b)"), med)
    xt = x.assign(y=np.log(x["s2s"]))
    nb.summary("I6a. target only read as end-to-start (rival features as frozen)",
               gains(xt, nb.predict(mR, xt, nb.RIVAL), nb.predict(mF, xt, full)))
    nb.summary("I6b. end-to-start throughout (target, previous wait, elapsed)",
               gains(xe, nb.predict(mR, xe, nb.RIVAL), nb.predict(mF, xe, full)))


if __name__ == "__main__":
    main()
