"""Post hoc checks after the blind review of the next-buzz branch (not part of the frozen verdict).

Usage: python3 -I experiments/next_buzz_review.py DIR
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import next_buzz as nb  # noqa: E402


def main():
    d = Path(sys.argv[1])
    raw_dev, raw_test = nb.load(d / "buzz_events.csv"), nb.load(d / "buzz_features.csv")
    dev = nb.eligible(nb.features(nb.dswp(raw_dev)), "DSWP")
    x = nb.eligible(nb.features(nb.ceti(raw_test)), "CETI")
    med = dev["log_prev_wait_raw"].median()
    dev, x = nb.fill_prev(dev, med), nb.fill_prev(x, med)
    print("REVIEW CHECKS (post hoc)")
    # R1. are the rate and peak coefficients really identical?
    for c in ["rate", "peak"]:
        m = nb.fit(dev, nb.RIVAL + [c])
        print(f"  R1. all-DSWP coefficient of {c}: {m[2][-1]:+.6f} per SD")
    print(f"  R1. corr(rate, peak) DSWP {np.corrcoef(dev['rate'], dev['peak'])[0, 1]:.3f}")
    full = nb.RIVAL + ["rate"]
    mR, mF = nb.fit(dev, nb.RIVAL), nb.fit(dev, full)
    pb, pf = nb.predict(mR, x, nb.RIVAL), nb.predict(mF, x, full)
    # R2. coverage: a missed next buzz inflates the wait. Drop long waits.
    for cap in [120, 180, 300]:
        m = (np.exp(x["y"]) <= cap).to_numpy()
        nb.summary(f"R2. waits <= {cap} s only", nb.per_unit(x[m], pb[m], pf[m]))
    # R2b. does the cue predict whether a wait is long (> 180 s), i.e. a possible gap?
    long = np.exp(x["y"]) > 180
    lo_r, hi_r = x.loc[long, "rate"].median(), x.loc[~long, "rate"].median()
    print(f"  R2b. median rate before waits > 180 s {lo_r:.2f} Hz (n {int(long.sum())}), others {hi_r:.2f} Hz")
    # R3. outcome as the release's own start-to-start column, CETI leave-one-tag-out, with log duration
    xs = x.copy()
    xs["y"] = np.log(xs["s2s"])
    r = nb.RIVAL + ["log_dur"]
    nb.summary("R3. CETI LOTO, target log start-to-start, rival + log duration",
               nb.per_unit(xs, nb.lowo(xs, r), nb.lowo(xs, r + ["rate"])))
    # R4. same speed definition on both sides: DSWP constant-speed column instead of pitch adaptive
    key = list(zip(dev["key"].str.split("|").str[0], dev["key"].str.split("|").str[1], dev["order"]))
    ix = raw_dev.set_index(["deployment_id", "dive_id", "buzz_order_in_dive"])
    kt = list(zip(x["unit"], x["key"].str.split("|").str[1], x["order"]))
    sp = raw_test.set_index(["unit_id", "dive_id", "buzz_order_in_dive"])["speed_3d_mps"].reindex(kt).to_numpy()
    for col in ["avg_speed_3d_m_s", "pitch_adaptive_speed_3d_m_s"]:
        d5 = dev.assign(speed=ix[col].reindex(key).to_numpy()).dropna(subset=["speed"])
        x5 = x.assign(speed=sp).dropna(subset=["speed"])
        r5 = nb.RIVAL + ["speed", "log_dur", "log_ramp"]
        nb.summary(f"R4. rival + speed ({col} on DSWP), duration, ramp",
                   nb.per_unit(x5, nb.predict(nb.fit(d5, r5), x5, r5),
                               nb.predict(nb.fit(d5, r5 + ["rate"]), x5, r5 + ["rate"])))
    # R5. pause share of the wait
    pause = raw_test.set_index(["unit_id", "dive_id", "buzz_order_in_dive"])["post_buzz_pause_s"].reindex(kt)
    share = (pause.to_numpy() / np.exp(x["y"].to_numpy()))
    print(f"  R5. post-buzz pause as share of the wait: median {np.nanmedian(share):.3f}, 90th pct {np.nanpercentile(share, 90):.3f}")
    # R6. why is CETI stronger than DSWP? in-sample DSWP gain and rival error by collection
    ud = nb.per_unit(dev, nb.predict(mR, dev, nb.RIVAL), nb.predict(mF, dev, full))
    nb.summary("R6. DSWP in-sample (all-DSWP fit)", ud)
    print(f"  R6. SD of rate DSWP {dev['rate'].std():.2f}, CETI {x['rate'].std():.2f}; "
          f"SD of log wait DSWP {dev['y'].std():.3f}, CETI {x['y'].std():.3f}")
    # R7. the three tags without movement data: their rate and wait distributions
    z = nb.features(nb.ceti(raw_test))
    z = z[z["y"].notna()]
    nok = z["depth"].isna()
    for lab, m in [("no movement", nok), ("movement", ~nok)]:
        print(f"  R7. {lab}: tags {sorted(z.loc[m, 'unit'].unique())}, n {int(m.sum())}, median rate "
              f"{z.loc[m, 'rate'].median():.2f} Hz, median wait {np.exp(z.loc[m, 'y']).median():.1f} s, "
              f"median order {z.loc[m, 'order'].median():.0f}")


if __name__ == "__main__":
    main()
