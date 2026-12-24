"""T-2037. Audit @meowfield's #1425 tables. No waveform or source assignment."""
import argparse
import csv
import hashlib
import io
import itertools
from pathlib import Path
import subprocess

import numpy as np

PREFIX = "dclde15-pace-coupling-"
REV = "81557bd2533e356b49079a8c81505ce2ffdad3e1"
URL = f"https://raw.githubusercontent.com/meowfield/whales2human/{REV}/experiments/"
HASH = {
    "bins": "ec0fae306b6f9495ebe8fc01ba3ce52c06000293e922219ad71b63e8c856c04d",
    "rows": "e96d8e0cd4a75f5273e34875b2ab2c9d7bb2f9d4a9611abedb74fa431640bde4",
    "posthoc-l32-rows": "8d05e47dea18e1bac18fbc09e54a43a5f6885ecdfa2a7022281bf702af585371",
}
DAYS = (11, 12, 14)
SHIFTS = range(0, 75, 5)


def read(name, folder):
    filename = PREFIX + name + ".tsv"
    raw = ((folder / filename).read_bytes() if folder else
           subprocess.check_output(["curl", "-q", "--proto", "=https", "-fsSL",
                                    "--max-time", "60", "--max-filesize", "300000",
                                    URL + filename]))
    if hashlib.sha256(raw).hexdigest() != HASH[name]:
        raise ValueError(f"{filename} changed. Check revision and line endings.")
    for row in csv.DictReader(io.StringIO(raw.decode()), delimiter="\t"):
        if (row["date_utc"] in {f"2012-12-{d}" for d in DAYS}
                and row["site"] == "DCPP-C" and row["split"] == "EVAL"
                and row["seg_idx"] == "0" and row["echo_veto_6"] == "0"
                and row.get("direction", "A_to_B") == "A_to_B"):
            yield int(row["date_utc"][-2:]), row


def build(folder):
    # Columns: date, file second, B level, B change, A change, B target change.
    grids = {d: np.full((2, 225), np.nan) for d in DAYS}
    seen = set()
    for d, r in read("bins", folder):
        k = int(r["bin_k"])
        assert (d, k) not in seen and float(r["seg_start_s"]) == 0
        seen.add((d, k))
        grids[d][:, k] = [float(r[c] or "nan") for c in ("r_a", "r_b")]
    assert len(seen) == 675
    original, matched, delayed = [], [], []
    for d, (a, b) in grids.items():
        for k in range(2, 225):
            def decision(j):
                return [d, 10*k, b[j], b[j]-b[j-1], a[j]-a[j-1], b[k]-b[k-1]]
            row = decision(k-1)
            if np.isfinite(row).all():
                original.append(row)
                if k >= 3 and np.isfinite(decision(k-2)).all():
                    matched.append(row)
                    delayed.append(decision(k-2))
    return tuple(np.asarray(x) for x in (original, matched, delayed))


def published(name, folder):
    keys = ("t_bin_s", "log_ici_B_prev", "dlog_ici_B_prev",
            "dlog_ici_A_prev", "dlog_ici_B_next")
    rows = []
    for day, r in read(name, folder):
        assert float(r["t_bin_s"]) == float(r["seg_start_s"]) + 10*int(r["bin_k"])
        rows.append([day] + [float(r[x]) for x in keys])
    return np.array(sorted(rows))


def counts(days):
    return [int(np.sum(days == d)) for d in DAYS]


def score(x):
    """Refit both ridge models on all other dates. Return squared errors and A slopes."""
    days, y = x[:, 0], x[:, -1]
    dates = np.unique(days)
    if len(dates) < 2:
        raise ValueError("Insufficient dates")
    loss = np.empty((len(x), 2))
    slopes = []
    for d in dates:
        train = days != d
        mu = y[train].mean()
        for col in (0, 1):
            z = x[:, 2:4+col]
            sd = z[train].std(axis=0)
            z = (z - z[train].mean(axis=0)) / np.where(sd < 1e-12, 1., sd)
            f = z[train]
            w = np.linalg.solve(f.T @ f + np.eye(f.shape[1]), f.T @ (y[train]-mu))
            loss[~train, col] = (y[~train] - mu - z[~train] @ w)**2
        slopes.append(w[-1])
    return loss, slopes


def avg(days, values):
    return np.mean([values[days == d].mean(axis=0) for d in np.unique(days)], axis=0)


def exposure(t, offset=0, history=20):
    # First burst whose end is strictly after the left edge, in tenths of a second.
    left = (t-history)*10
    j = np.floor_divide(left-50-10*offset, 750) + 1
    return 38 + 10*offset + 750*j < (t+10)*10


def summary(x, minimum=1, required=3):
    keep = [d for d, n in zip(DAYS, counts(x[:, 0])) if n >= minimum]
    if len(keep) < required:
        return "abstain"
    data = x[np.isin(x[:, 0], keep)]
    loss, slopes = score(data)
    b, f = avg(data[:, 0], loss)
    return (f"{b:.8f} {f:.8f} {b-f:+.8f} {100*(b-f)/b:+.3f}% "
            f"positive_A={sum(s > 0 for s in slopes)}/{len(keep)}")


def audit(x, label):
    day, t = x[:, :2].T
    loss, slopes = score(x)
    g = loss[:, 0] - loss[:, 1]
    print("\n" + label, counts(day), summary(x))
    print("day  n  base  augmented  gain  beta_A    n_in gain_in n_out gain_out D")
    inside = exposure(t)
    for d, beta in zip(DAYS, slopes):
        a = day == d
        i, o = g[a & inside], g[a & ~inside]
        b, f = loss[a].mean(axis=0)
        print(f"{d} {a.sum():3} {b:.8f} {f:.8f} {b-f:+.8f} {beta:+.7f}   "
              f"{len(i):3} {i.mean():+.8f} {len(o):3} {o.mean():+.8f} {o.mean()-i.mean():+.8f}")
    print("fixed outside", *[f"{v:.8f}" for v in avg(day[~inside], loss[~inside])])
    print("fixed inside ", *[f"{v:.8f}" for v in avg(day[inside], loss[inside])])
    print("offset  D  n_out by day | refit outside | refit with >=10")
    ds = []
    for offset in SHIFTS:
        mask = exposure(t, offset)
        diffs = []
        for d in DAYS:
            i, o = g[(day == d) & mask], g[(day == d) & ~mask]
            diffs.append(o.mean()-i.mean() if len(i) and len(o) else np.nan)
        ds.append(diffs)
        out = x[~mask]
        print(f"{offset:2} {np.mean(diffs):+.8f}", counts(out[:, 0]), "|",
              summary(out), "|", summary(out, 10, 2))
    ds = np.asarray(ds)
    if np.isfinite(ds).all():
        obs = ds[0].sum()
        rank = sum(row.sum() >= obs for row in ds)
        tail = sum(sum(v) >= obs for v in itertools.product(*ds.T))
        print(f"D rank {rank}/15, independent date placements >= observed {tail}/3375")
        print("D omitting each fixed fold", *[f"{np.delete(ds[0], k).mean():+.8f}" for k in range(3)])
        passed = avg(day[~inside], g[~inside]) >= 0 and sum(ds[0] > 0) >= 2 and rank == 1
        print("local explanation passes all gates:", bool(passed))
    else:
        print("Inconclusive phase rank: empty stratum")
    for d in DAYS:
        print(f"drop {d} refit:", summary(x[day != d], 1, 2),
              "| outside:", summary(x[(day != d) & ~inside], 1, 2))


def main(folder):
    raw, paired, delayed = build(folder)
    np.testing.assert_allclose(raw, published("rows", folder), rtol=0, atol=5.1e-9)
    assert counts(raw[:, 0]) == [37, 134, 13]
    np.testing.assert_allclose(avg(raw[:, 0], score(raw)[0]), [.048167, .052298],
                               atol=.000001, rtol=0)
    print("DCPP-C, December 2012. Counts ordered Dec 11, 12, 14.")
    print("Scores: baseline MSE, augmented MSE, gain, relative gain, positive slopes.")
    audit(raw, "Published selection")
    audit(published("posthoc-l32-rows", folder), "Alternative annotation")
    print("\nMatched timing control")
    for name, mask in [("all", np.ones(len(paired), bool)),
                       ("outside", ~exposure(paired[:, 1], history=30))]:
        for model, x in [("original", paired), ("delayed", delayed)]:
            print(name, model, counts(x[mask, 0]), summary(x[mask]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", type=Path, help="directory with the three pinned TSVs")
    main(parser.parse_args().offline)
