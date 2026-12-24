"""T-NEW next buzz: does a feeding buzz's own sound forecast the wait to the same whale's next buzz?

Usage:
  python3 -I experiments/next_buzz.py DIR dev    # DSWP 2014-18 only, leave-one-whale-out, picks the cue
  python3 -I experiments/next_buzz.py DIR test   # frozen DSWP model scored once on CETI 2024

DIR holds buzz_events.csv (DSWP) and buzz_features.csv (CETI 2024) from
Zaffina et al. release 8ae26d8 (data/dswp/ and data/ceti2024/).
Plan: experiments/next-buzz-plan.md.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SHA = {
    "buzz_events.csv": "69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a",
    "buzz_features.csv": "1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27",
}
RIVAL = ["log_order", "depth", "pre_vz", "vz", "log_elapsed", "log_prev_wait", "first"]
CUES = ["log_ramp", "log_dur", "rate", "peak", "ramp_share"]
PRIMARY = "rate"  # frozen from the dev output (experiments/next-buzz-dev.md) before the test was run
LAMBDA = 0.01
SEED = 20261222
NBOOT = 10000
NPERM = 1000
RAMP_FLOOR = 0.05  # s, floor before the log (ramp-up can be listed as 0)


def load(path):
    p = Path(path)
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    if h != SHA[p.name]:
        raise SystemExit(f"checksum mismatch for {p.name}: {h}")
    return pd.read_csv(p)


def dswp(df):
    x = pd.DataFrame({
        "unit": df["individual_id"].astype(str),
        "key": df["deployment_id"].astype(str) + "|" + df["dive_id"].astype(str),
        "order": df["buzz_order_in_dive"].astype(int),
        "start": df["buzz_start_s"].astype(float),
        "dur": df["buzz_duration_s"].astype(float),
        "ramp": df["ramp_up_duration_s"].astype(float),
        "rate": df["median_click_rate_hz"].astype(float),
        "peak": df["max_click_rate_hz"].astype(float),
        "depth": df["avg_depth_m"].astype(float),
        "vz": df["avg_vertical_speed_m_s"].astype(float),
        "pre_vz": df["pre_buzz_vertical_velocity_m_s"].astype(float),
        "dive_elapsed": df["buzz_end_s"].astype(float),
    })
    x = x.sort_values(["key", "order"]).reset_index(drop=True)
    g = x.groupby("key")
    nxt_ok = g["order"].shift(-1) == x["order"] + 1
    x["wait"] = np.where(nxt_ok, g["start"].shift(-1) - (x["start"] + x["dur"]), np.nan)
    return x


def ceti(df):
    x = pd.DataFrame({
        "unit": df["unit_id"].astype(str),
        "key": df["unit_id"].astype(str) + "|" + df["dive_id"].astype(str),
        "order": df["buzz_order_in_dive"].astype(int),
        "dur": df["buzz_duration_s"].astype(float),
        "ramp": df["ramp_up_duration_s"].astype(float),
        "rate": df["median_click_rate_hz"].astype(float),
        "peak": df["max_click_rate_hz"].astype(float),
        "depth": df["depth_mean_m"].astype(float),
        "vz": df["vertical_speed_mps"].astype(float),
        "pre_vz": df["pre_buzz_vertical_speed_mps"].astype(float),
        "s2s": df["time_to_next_buzz_s"].astype(float),
        "dive_elapsed": np.nan,
    })
    x = x.sort_values(["key", "order"]).reset_index(drop=True)
    g = x.groupby("key")
    nxt_ok = g["order"].shift(-1) == x["order"] + 1
    x["wait"] = np.where(nxt_ok, x["s2s"] - x["dur"], np.nan)
    # start relative to the dive's first listed buzz: cumulative earlier start-to-start intervals
    x["start"] = g["s2s"].transform(lambda s: s.shift(1).fillna(0.0).cumsum())
    # an earlier missing interval makes every later start unknown
    bad = g["s2s"].transform(lambda s: s.isna().cumsum().shift(1).fillna(0) > 0)
    x.loc[bad.astype(bool), "start"] = np.nan
    return x


def features(x):
    g = x.groupby("key")
    # every order 1..k present before the current buzz
    x["complete_hist"] = (x["order"] == g.cumcount() + 1)
    first_start = g["start"].transform("first")
    x["elapsed"] = x["start"] - first_start + x["dur"]
    prev_end = g["start"].shift(1) + g["dur"].shift(1)
    x["prev_wait"] = np.where(x["order"] > 1, x["start"] - prev_end, np.nan)
    x["first"] = (x["order"] == 1).astype(float)
    x["log_order"] = np.log(x["order"])
    x["log_elapsed"] = np.log1p(x["elapsed"])
    x["log_prev_wait_raw"] = np.log(x["prev_wait"].where(x["prev_wait"] > 0))
    x["log_ramp"] = np.log(np.maximum(x["ramp"], RAMP_FLOOR))
    x["log_dur"] = np.log(x["dur"])
    x["ramp_share"] = x["ramp"] / x["dur"]
    x["y"] = np.log(x["wait"].where(x["wait"] > 0))
    return x


def eligible(x, label):
    n0 = len(x)
    steps = [("no next listed buzz in the same dive", x["y"].isna()),
             ("gap in order before the buzz", ~x["complete_hist"]),
             ("missing depth or vertical speed", x[["depth", "vz", "pre_vz"]].isna().any(axis=1)),
             ("missing cue", x[["ramp", "dur", "rate", "peak"]].isna().any(axis=1)),
             ("missing elapsed or previous wait", x["log_elapsed"].isna()
              | ((x["order"] > 1) & x["log_prev_wait_raw"].isna()))]
    keep = pd.Series(True, index=x.index)
    print(f"{label}: listed buzzes {n0}")
    for name, m in steps:
        drop = keep & m
        print(f"  excluded, {name}: {int(drop.sum())}")
        keep &= ~m
    out = x[keep].copy()
    print(f"  scored {len(out)} buzz ends, {out['key'].nunique()} dives, {out['unit'].nunique()} tags/whales")
    return out


def fill_prev(x, med):
    x = x.copy()
    x["log_prev_wait"] = x["log_prev_wait_raw"].fillna(med)
    return x


def weights(x):
    return 1.0 / (x["unit"].nunique() * x.groupby("unit")["unit"].transform("size").to_numpy())


def fit(x, cols):
    X = x[cols].to_numpy(float)
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1.0
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    w = weights(x)
    P = LAMBDA * np.eye(Z.shape[1]); P[0, 0] = 0
    b = np.linalg.solve(Z.T @ (w[:, None] * Z) + P, Z.T @ (w * x["y"].to_numpy(float)))
    return mu, sd, b


def predict(m, x, cols, override=None):
    mu, sd, b = m
    X = x[cols].to_numpy(float).copy()
    if override is not None:
        X[:, cols.index(override[0])] = override[1]
    return b[0] + ((X - mu) / sd) @ b[1:]


def per_unit(x, pb, pf):
    y = x["y"].to_numpy(float)
    t = pd.DataFrame({"unit": x["unit"].to_numpy(), "eb": (y - pb) ** 2, "ef": (y - pf) ** 2,
                      "ab": np.abs(np.exp(y) - np.exp(pb)), "af": np.abs(np.exp(y) - np.exp(pf))})
    u = t.groupby("unit").agg(n=("eb", "size"), msle_R=("eb", "mean"), msle_cue=("ef", "mean"),
                              mae_R_s=("ab", "mean"), mae_cue_s=("af", "mean"))
    u["gain"] = u["msle_R"] - u["msle_cue"]
    return u


def boot_ci(g):
    rng = np.random.default_rng(SEED)
    b = np.array([g[rng.integers(0, len(g), len(g))].mean() for _ in range(NBOOT)])
    return np.percentile(b, [2.5, 97.5])


def lowo(x, cols):
    p = np.zeros(len(x))
    for w in x["unit"].unique():
        te = (x["unit"] == w).to_numpy()
        tr = x[~te]
        med = tr["log_prev_wait_raw"].median()
        p[te] = predict(fit(fill_prev(tr, med), cols), fill_prev(x[te], med), cols)
    return p


def dev_mode(d):
    x = eligible(features(dswp(load(d / "buzz_events.csv"))), "DSWP 2014-18 (development)")
    print(f"  ramp-up <= {RAMP_FLOOR} s floored: {int((x['ramp'] <= RAMP_FLOOR).sum())}")
    pb = lowo(x, RIVAL)
    ub = per_unit(x, pb, pb)
    print(f"  rival R leave-one-whale-out MSLE (whale mean) {ub['msle_R'].mean():.6f}, "
          f"MAE {ub['mae_R_s'].mean():.2f} s")
    best = None
    for c in CUES:
        u = per_unit(x, pb, lowo(x, RIVAL + [c]))
        lo, hi = boot_ci(u["gain"].to_numpy())
        share = (u["gain"] > 0).mean()
        med = x["log_prev_wait_raw"].median()
        coef = fit(fill_prev(x, med), RIVAL + [c])[2][-1]
        print(f"  +{c:<10} gain {u['gain'].mean():+.6f} [{lo:+.6f}, {hi:+.6f}]  positive "
              f"{(u['gain'] > 0).sum()}/{len(u)}  all-DSWP coef {coef:+.4f} per SD")
        if u["gain"].mean() > 0 and share >= 0.6 and (best is None or u["gain"].mean() > best[1]):
            best = (c, u["gain"].mean())
    # sensitivity: elapsed time from dive start (DSWP only)
    xs = x.assign(log_dive_elapsed=np.log1p(x["dive_elapsed"]))
    r2 = RIVAL + ["log_dive_elapsed"]
    pb2 = lowo(xs, r2)
    for c in CUES:
        u = per_unit(xs, pb2, lowo(xs, r2 + [c]))
        print(f"  sensitivity, R + dive-start elapsed, +{c:<10} gain {u['gain'].mean():+.6f} "
              f"positive {(u['gain'] > 0).sum()}/{len(u)}")
    pick = best[0] if best else "log_ramp"
    print(f"SELECTED primary cue by the plan's rule: {pick}"
          + ("" if best else " (no candidate passed; literature default)"))


def test_mode(d):
    if PRIMARY is None:
        raise SystemExit("PRIMARY is not frozen; run dev and commit the selection first")
    dev = eligible(features(dswp(load(d / "buzz_events.csv"))), "DSWP 2014-18 (development)")
    x = eligible(features(ceti(load(d / "buzz_features.csv"))), "CETI 2024 (held out)")
    med = dev["log_prev_wait_raw"].median()
    dev, x = fill_prev(dev, med), fill_prev(x, med)
    full = RIVAL + [PRIMARY]
    mR, mF = fit(dev, RIVAL), fit(dev, full)
    print(f"frozen primary cue {PRIMARY}; coefficient {mF[2][-1]:+.4f} per DSWP SD")
    pb, pf = predict(mR, x, RIVAL), predict(mF, x, full)
    u = per_unit(x, pb, pf)
    print(u.round(4).to_string())
    g = u["gain"].to_numpy()
    lo, hi = boot_ci(g)
    share = (u["gain"] > 0).mean()
    obs = g.mean()
    rng = np.random.default_rng(SEED)
    cue = x[PRIMARY].to_numpy(float)
    idx = [np.flatnonzero((x["unit"] == w).to_numpy()) for w in u.index]
    ge = 0
    for _ in range(NPERM):
        perm = cue.copy()
        for ii in idx:
            perm[ii] = cue[rng.permutation(ii)]
        up = per_unit(x, pb, predict(mF, x, full, (PRIMARY, perm)))
        ge += up["gain"].mean() >= obs
    p = (1 + ge) / (1 + NPERM)
    print(f"CETI 2024: tags {len(u)}, buzz ends {int(u['n'].sum())}")
    print(f"  MSLE R {u['msle_R'].mean():.6f}  R+{PRIMARY} {u['msle_cue'].mean():.6f}  gain {obs:+.6f}")
    print(f"  MAE R {u['mae_R_s'].mean():.3f} s  R+{PRIMARY} {u['mae_cue_s'].mean():.3f} s")
    print(f"  tag bootstrap 95% CI {lo:+.6f} to {hi:+.6f}; positive tags {(u['gain'] > 0).sum()}/{len(u)}")
    print(f"  within-tag permutation p = {p:.4f}")
    y = x["y"].to_numpy(float)
    print(f"  event-weighted gain {((y - pb) ** 2 - (y - pf) ** 2).mean():+.6f}")
    drop = [np.delete(g, i).mean() for i in range(len(g))]
    print(f"  drop-one-tag gain range {min(drop):+.6f} to {max(drop):+.6f}")
    held = obs > 0 and lo > 0 and share >= 0.6 and p < 0.05
    print("VERDICT:", "held" if held else ("weakened" if obs > 0 else "failed"))


def summary(label, u):
    g = u["gain"].to_numpy()
    lo, hi = boot_ci(g)
    print(f"  {label}: tags {len(u)}, n {int(u['n'].sum())}, MSLE R {u['msle_R'].mean():.6f}, "
          f"gain {g.mean():+.6f} [{lo:+.6f}, {hi:+.6f}], positive {(g > 0).sum()}/{len(g)}")


def perm_gain(x, pb, m, full, groups, obs, n=NPERM):
    rng = np.random.default_rng(SEED)
    cue = x[PRIMARY].to_numpy(float)
    idx = [np.flatnonzero((x[groups] == k).to_numpy()) for k in x[groups].unique()]
    ge = 0
    for _ in range(n):
        perm = cue.copy()
        for ii in idx:
            perm[ii] = cue[rng.permutation(ii)]
        ge += per_unit(x, pb, predict(m, x, full, (PRIMARY, perm)))["gain"].mean() >= obs
    return (1 + ge) / (1 + n)


def posthoc_mode(d):
    """Post hoc attempts to break the frozen result. Added after the verdict was printed."""
    print("POST HOC (not part of the frozen verdict)")
    raw_dev, raw_test = load(d / "buzz_events.csv"), load(d / "buzz_features.csv")
    dev = eligible(features(dswp(raw_dev)), "DSWP")
    x = eligible(features(ceti(raw_test)), "CETI")
    med = dev["log_prev_wait_raw"].median()
    dev, x = fill_prev(dev, med), fill_prev(x, med)
    full = RIVAL + [PRIMARY]
    mR, mF = fit(dev, RIVAL), fit(dev, full)
    pb, pf = predict(mR, x, RIVAL), predict(mF, x, full)
    obs = per_unit(x, pb, pf)["gain"].mean()
    # 1. within-dive permutation: is it the buzz's own rate or the dive's average rate?
    print(f"  1. within-dive permutation p = {perm_gain(x, pb, mF, full, 'key', obs):.4f}")
    # 2. rival refit on CETI itself (leave-one-tag-out), removing collection miscalibration
    summary("2. CETI leave-one-tag-out refit of both models", per_unit(x, lowo(x, RIVAL), lowo(x, full)))
    # 3. outcome without the post-buzz pause: next echolocation event to the next buzz
    pause = raw_test.set_index(["unit_id", "buzz_order_in_dive", "dive_id"])["post_buzz_pause_s"]
    xp = x.copy()
    xp["pause"] = pause.reindex(list(zip(x["unit"], x["order"], x["key"].str.split("|").str[1]))).to_numpy()
    xp["y"] = np.log((np.exp(xp["y"]) - xp["pause"]).where(lambda s: s > 0))
    xp = xp.dropna(subset=["y"])
    devp = dev.copy()
    devp["pause"] = raw_dev.set_index(["deployment_id", "dive_id", "buzz_order_in_dive"])[
        "post_buzz_pause_s"].reindex(list(zip(dev["key"].str.split("|").str[0],
                                              dev["key"].str.split("|").str[1], dev["order"]))).to_numpy()
    devp["y"] = np.log((np.exp(devp["y"]) - devp["pause"]).where(lambda s: s > 0))
    devp = devp.dropna(subset=["y"])
    summary("3. wait minus post-buzz pause, refit on DSWP",
            per_unit(xp, predict(fit(devp, RIVAL), xp, RIVAL), predict(fit(devp, full), xp, full)))
    # 4. add the post-buzz pause itself to the rival (uses the pause: not available at the last click)
    devp["log_pause"], xp["log_pause"] = np.log(devp["pause"]), np.log(xp["pause"])
    r4 = RIVAL + ["log_pause"]
    summary("4. original wait, rival + log pause (needs the pause to end)",
            per_unit(xp.assign(y=np.log(np.exp(xp["y"]) + xp["pause"])),
                     predict(fit(devp.assign(y=np.log(np.exp(devp["y"]) + devp["pause"])), r4), xp, r4),
                     predict(fit(devp.assign(y=np.log(np.exp(devp["y"]) + devp["pause"])), r4 + [PRIMARY]),
                             xp, r4 + [PRIMARY])))
    # 5. add during-buzz 3-D speed and peak rate to the rival (tactic proxies)
    dev5 = dev.assign(speed=raw_dev.set_index(["deployment_id", "dive_id", "buzz_order_in_dive"])[
        "pitch_adaptive_speed_3d_m_s"].reindex(list(zip(dev["key"].str.split("|").str[0],
                                                        dev["key"].str.split("|").str[1],
                                                        dev["order"]))).to_numpy())
    x5 = x.assign(speed=raw_test.set_index(["unit_id", "dive_id", "buzz_order_in_dive"])[
        "speed_3d_mps"].reindex(list(zip(x["unit"], x["key"].str.split("|").str[1], x["order"]))).to_numpy())
    dev5, x5 = dev5.dropna(subset=["speed"]), x5.dropna(subset=["speed"])
    r5 = RIVAL + ["speed", "log_dur", "log_ramp"]
    summary("5. rival + 3-D speed, log duration, log ramp",
            per_unit(x5, predict(fit(dev5, r5), x5, r5), predict(fit(dev5, r5 + [PRIMARY]), x5, r5 + [PRIMARY])))
    # 6. acoustic-only rival keeps the 100 rows without movement data
    r6 = ["log_order", "log_elapsed", "log_prev_wait", "first"]
    z = features(ceti(raw_test))
    z = z[z["y"].notna() & z["complete_hist"] & z["log_elapsed"].notna()
          & ~((z["order"] > 1) & z["log_prev_wait_raw"].isna())].copy()
    z = fill_prev(z, med)
    summary("6. acoustic-only rival, all rows with a next buzz",
            per_unit(z, predict(fit(dev, r6), z, r6), predict(fit(dev, r6 + [PRIMARY]), z, r6 + [PRIMARY])))
    nok = z[z["depth"].isna()]
    summary("6b. same, only rows without movement data",
            per_unit(nok, predict(fit(dev, r6), nok, r6), predict(fit(dev, r6 + [PRIMARY]), nok, r6 + [PRIMARY])))
    # 7. first buzz of the dive only / later buzzes only
    for lab, m in [("7a. first buzz of dive", x["order"] == 1), ("7b. order >= 2", x["order"] >= 2)]:
        summary(lab, per_unit(x[m], pb[m.to_numpy()], pf[m.to_numpy()]))
    # 8. direction check: CETI-only slope of the residual on rate, by tag
    r = x["y"].to_numpy() - pb
    s = [np.polyfit(x.loc[x["unit"] == w, PRIMARY], r[(x["unit"] == w).to_numpy()], 1)[0]
         for w in x["unit"].unique()]
    print(f"  8. per-tag slope of rival residual on rate (log s per Hz): negative {sum(v < 0 for v in s)}/{len(s)},"
          f" median {np.median(s):+.4f}")
    # 9. collection shift in the cue
    print(f"  9. median rate DSWP {dev[PRIMARY].median():.2f} Hz, CETI {x[PRIMARY].median():.2f} Hz;"
          f" mean rival residual on CETI {r.mean():+.4f}")


def main():
    d = Path(sys.argv[1])
    {"dev": dev_mode, "test": test_mode, "posthoc": posthoc_mode}[sys.argv[2]](d)


if __name__ == "__main__":
    main()
