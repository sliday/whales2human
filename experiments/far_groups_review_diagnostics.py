"""Post-score own-average and deletion diagnostics for T-1090 / #1913.

Run: python -I experiments/far_groups_review_diagnostics.py
Uses the committed derived tables and inherited T-1090 geometry. These are
post-score sensitivities, not part of the frozen test or a replication.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import far_groups as fg
import far_groups_one_to_one as audit

N = 10_000
SEED = 20_261_223
TARGET_ORDER = fg.ORDER.index(("D", "C"))
TARGET_BIN = list(fg.LAGS).index(8.0)


def inputs():
    for name, digest in audit.FILES.items():
        actual = hashlib.sha256((HERE / name).read_bytes()).hexdigest()
        if actual != digest:
            raise SystemExit(f"SHA mismatch {name}: {actual}")
    ship = np.loadtxt(HERE / "far-groups-ship.csv", delimiter=",", skiprows=1).T
    array = fg.Array(ship)
    return fg.trains(fg.read_calls(HERE / "far-groups-codas.csv", array), array)


def counts(legs):
    all_counts = fg.answers(legs).astype(np.int64)
    matched_counts = audit.one_to_one(legs)[0]
    return all_counts, matched_counts


def zscores(draws):
    mean = draws.mean(axis=0)
    sd = np.maximum(draws.std(axis=0), 0.5)
    return (draws - mean) / sd


def family_p(null_scores, observed_score):
    return (1 + np.count_nonzero(null_scores >= observed_score - 1e-12)) / (N + 1)


def own_average_z(count, shifted_mean):
    # Match far_groups_posthoc.py: allocate each pair-period's observed
    # all-lag total across bins in proportion to its within-shift mean.
    total = count.sum(axis=-1, keepdims=True)
    mean = np.broadcast_to(shifted_mean, count.shape)
    baseline = mean * total / np.maximum(shifted_mean.sum(axis=-1, keepdims=True), 1e-12)
    return (count - baseline) / np.sqrt(np.maximum(baseline, 0.5))


def main():
    legs = inputs()
    nlegs = len(legs)
    obs_all, obs_match = counts(legs)
    obs_leg_all = np.stack([counts([leg])[0] for leg in legs])
    obs_leg_match = np.stack([counts([leg])[1] for leg in legs])
    rng = np.random.default_rng(SEED)
    null_all = np.empty((N, *obs_all.shape), dtype=np.int64)
    null_match = np.empty_like(null_all)
    # Period/leg omission is computed from the same draws and stream. Each
    # stored leg tensor allows exact omission without rerunning the RNG.
    leg_all = np.zeros((N, nlegs, *obs_all.shape), dtype=np.int16)
    leg_match = np.zeros_like(leg_all)
    for k in range(N):
        shifted = audit.shifted(legs, rng)
        for j, leg in enumerate(shifted):
            a, m = counts([leg])
            leg_all[k, j] = a
            leg_match[k, j] = m
        null_all[k] = leg_all[k].sum(axis=0)
        null_match[k] = leg_match[k].sum(axis=0)

    print("INPUTS: all three committed SHA-256 values verified")
    print("DIAGNOSTIC: post-score; same per-leg 20–60 s shifts, seed 20261223, 10000 draws")
    for label, observed, null in (("all", obs_all, null_all), ("matched", obs_match, null_match)):
        shifted_mean = null.mean(axis=0)
        nz = own_average_z(observed, shifted_mean)
        nullz = own_average_z(null, shifted_mean)
        chosen = nz[0, TARGET_ORDER, TARGET_BIN]
        nullmax = nullz.max(axis=(1, 2, 3))
        print(f"OWN_AVERAGE,{label},selected_z={chosen:.5f},max240_p={family_p(nullmax, chosen):.5f}")
        print("OWN_AVERAGE_TOP," + label + "," + str(np.unravel_index(int(nz.argmax()), nz.shape)))

    # Omit whole named legs, then recompute the scan-aware max statistic
    # against the same deletion applied to every shift draw.
    names = list(fg.LEGS)
    for j, name in enumerate(names):
        oa = obs_all - obs_leg_all[j]
        om = obs_match - obs_leg_match[j]
        na = null_all - leg_all[:, j]
        nm = null_match - leg_match[:, j]
        for label, observed, null in (("all", oa, na), ("matched", om, nm)):
            zz = zscores(null)
            obs_z = (observed - null.mean(axis=0)) / np.maximum(null.std(axis=0), 0.5)
            score = obs_z[0, TARGET_ORDER, TARGET_BIN]
            p = family_p(zz.max(axis=(1, 2, 3)), score)
            print(f"LEAVE_LEG,{name},{label},selected_count={observed[0,TARGET_ORDER,TARGET_BIN]},z={score:.5f},max240_p={p:.5f}")

    # Period omissions are reported as selected-bin counts and scan-aware p.
    for period in range(2):
        keep = [j for j, (p, _) in enumerate(legs) if p != period]
        for label, observed, per_leg in (("all", obs_all, leg_all), ("matched", obs_match, leg_match)):
            nn = per_leg[:, keep].sum(axis=1)
            obs_keep = np.zeros_like(observed)
            for j in keep:
                obs_keep += counts([legs[j]])[0 if label == "all" else 1]
            zz = zscores(nn)
            score = ((obs_keep - nn.mean(axis=0)) / np.maximum(nn.std(axis=0), 0.5))[0, TARGET_ORDER, TARGET_BIN]
            print(f"LEAVE_PERIOD,{period},{label},selected_count={obs_keep[0,TARGET_ORDER,TARGET_BIN]},z={score:.5f},max240_p={family_p(zz.max(axis=(1,2,3)),score):.5f}")


if __name__ == "__main__":
    main()
