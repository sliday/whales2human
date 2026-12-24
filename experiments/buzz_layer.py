"""T-163. One-minute vertical forecasts. Positive changes mean deeper."""

import argparse
import hashlib
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
# Table 1, UTC attachment day-of-year (in the tag ID) and minute.
PAIRS = {1: ("241a", "241b"), 3: ("244a", "245a"), 8: ("255b", "255c"), 9: ("259a", "259b")}
ON = {
    "241a": "08:32",
    "241b": "09:43",
    "244a": "19:20",
    "245a": "19:22",
    "255b": "07:11",
    "255c": "08:03",
    "259a": "09:25",
    "259b": "10:28",
}
FIELDS = ["depth_first", "fluken", "BUZZ_pres", "DW_2h", "UPAS_2h", "TS"]


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected Wensveen et al. Supplementary_data.Rdata")
    data = rdata.read_rda(path)
    m = data["mtab"]
    m["base"] = data["fitBool_baseline"]
    tags = {}
    print("mtab rows", len(m))
    for name, hhmm in ON.items():
        tag = m[m.ind == "sw19_" + name]
        # POSIXct returned as Unix seconds by rdata 1.1.0.
        t = tag.datetime.to_numpy()
        on = datetime.strptime("2019" + name[:3] + hhmm, "%Y%j%H:%M")
        delay = t[0] - on.replace(tzinfo=UTC).timestamp()
        assert 0 <= delay < 120 and np.all(np.diff(t) == 60)
        values = tag[FIELDS].to_numpy(dtype=float, na_value=np.nan)
        assert set(values[np.isfinite(values[:, 2]), 2]) <= {0, 1}
        base = tag.base.to_numpy()
        run = np.cumsum(base & ~np.r_[False, base[:-1]]) * base
        tags[name] = t, tag.index.to_numpy(), run, values
        print(name, len(t), "start offset s", round(delay, 1), "control", base.sum())
    # Post hoc consistency check only. The flags could share a source clock.
    for a, b in PAIRS.values():
        ta, tb = [tags[k][0][tags[k][3][:, 5] == 1] for k in (a, b)]
        delta = ta[:, None] - tb
        print(
            a,
            b,
            "TS totals",
            len(ta),
            len(tb),
            "overlaps at -10/0/+10 min",
            [int((abs(delta - d) < 60).any(axis=1).sum()) for d in (-600, 0, 600)],
        )
    return tags


def history(x, i):
    """At bin start i. No strokes or buzz label from i itself."""
    last = x[i - 5 : i, :]
    changes = np.diff(x[i - 5 : i + 1, 0])[::-1]
    return np.r_[
        x[i, 0],
        changes,
        abs(changes[0]),
        changes[:3].sum(),
        last[-1, 1:3],
        last[:, 1:3].mean(axis=0),
        last[-1, 3:],
    ]


def select(tags, shift=0, audit=False):
    rows = []
    for group, pair in PAIRS.items():
        for b, a in (pair, pair[::-1]):
            tb, rb, br, B = tags[b]
            ta, ra, ar, A = tags[a]
            counts = Counter()
            for i, t in enumerate(tb):
                if i < 5 or not br[i] or br[i - 5] != br[i]:
                    counts["B history/mask"] += 1
                    continue
                if i + 1 == len(tb) or br[i + 1] != br[i] or not np.isfinite(B[i + 1, 0]):
                    counts["B endpoint"] += 1
                    continue
                # Shift the query time. Shifting a saturated index would reuse
                # the last donor minute after the end of a shorter deployment.
                j = np.searchsorted(ta, t - 120 + 60 * shift, side="right") - 1
                if (
                    j < 5
                    or j + 1 >= len(ta)
                    or not ar[j]
                    or ar[j - 5] != ar[j + 1]
                    or ar[j - 5] != ar[j]
                ):
                    counts["A coverage"] += 1
                    continue
                gap = t - ta[j + 1]
                assert 60 <= gap + 60 * shift < 120
                h = history(B, i)
                layer = A[j : j + 2, 0].mean()
                diff = layer - B[i, 0]
                direction = np.sign(diff)
                c = np.r_[
                    h, history(A, j), A[j + 1, 0] - A[j, 0], A[j, 1], diff, abs(diff), direction
                ]
                if not np.isfinite(c).all() or not np.isfinite(A[j, 2]):
                    counts["missing input"] += 1
                    continue
                if min(layer, B[i, 0]) < 100:
                    counts["shallow"] += 1
                    continue
                if abs(diff) < 50:
                    counts["close"] += 1
                    continue
                overlap = (tb < ta[j + 1]) & (tb + 60 > ta[j])
                rows.append(
                    {
                        "group": group,
                        "b": b,
                        "i": rb[i],
                        "a": a,
                        "j": ra[j],
                        "gap": gap,
                        "runB": br[i],
                        "runA": ar[j],
                        "cue": int(A[j, 2]),
                        "s": direction,
                        "last": h[1],
                        "clear": not B[overlap, 2].any(),
                        "y": B[i + 1, 0] - B[i, 0],
                        "h": h,
                        "c": c,
                    }
                )
                counts["scored"] += 1
            assert counts.total() == len(tb)
            if audit:
                print(b, dict(counts))
    return pd.DataFrame(rows)


def ridge(x, y, test):
    mu, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1
    z = (x - mu) / sd
    center = y.mean(axis=0)
    coef = np.linalg.solve(z.T @ z + 30 * np.eye(z.shape[1]), z.T @ (y - center))
    return center + ((test - mu) / sd) @ coef


def predict(rows):
    out = rows.copy()
    h, c = np.stack(rows.h), np.stack(rows.c)
    y = rows[["y", "cue"]].to_numpy()
    for g in rows.group.unique():
        test = (rows.group == g).to_numpy()
        out.loc[test, "H"] = ridge(h[~test], y[~test, 0], h[test])
        out.loc[test, ["C", "p"]] = ridge(c[~test], y[~test], c[test])
    out["p"] = out.p.clip(0, 1)
    out["u"] = (out.cue - out.p) * out.s
    out["F"] = out.C + 5 * out.u
    out["reverse"] = out.C - 5 * out.u
    out["always"] = out.C + 5 * out.s
    out["saved"] = (out.y - out.C) ** 2 - (out.y - out.F) ** 2
    return out


def weights(r):
    n = r.groupby("b").b.transform("size")
    k = r.groupby("group").b.transform("nunique")
    return 1 / (n * k * r.group.nunique()).to_numpy()


def summary(label, r):
    if r.empty:
        print(label, "no forecasts")
        return
    w = weights(r)
    scores = [w @ (r.y - r[key]) ** 2 for key in ("last", "H", "C", "F", "reverse", "always")]
    cross = w @ ((r.y - r.C) * r.u)
    norm = w @ (r.u**2)
    best = max(0, cross / norm) if norm else 0.0
    wins, losses = (r.saved > 0).sum(), (r.saved < 0).sum()
    print(
        label,
        len(r),
        r.cue.sum(),
        wins,
        losses,
        len(r) - wins - losses,
        *(f"{x:.6f}" for x in [*scores, w @ r.saved, best, best**2 * norm]),
    )
    return best**2 * norm


def rotations(r):
    # Rotate the residual before multiplying by the local direction.
    rng = np.random.default_rng(241)
    totals = np.zeros(1999)
    w = weights(r)
    blocks = r.groupby(["b", "runB", "runA"]).indices
    for idx in blocks.values():
        z = r.iloc[idx]
        residual = (z.cue - z.p).to_numpy()
        e = ((z.y - z.C) * z.s).to_numpy()
        offsets = rng.integers(len(idx), size=len(totals))
        delta = 5 * residual[(np.arange(len(idx)) - offsets[:, None]) % len(idx)]
        totals += (delta * (2 * e - delta)) @ w[idx]
    hits = (totals >= w @ r.saved - 1e-9).sum()
    print(
        "rotation blocks, draws >= observed, tail, 2.5/50/97.5 percentiles",
        len(blocks),
        hits,
        (hits + 1) / 2000,
        np.percentile(totals, [2.5, 50, 97.5]),
    )


def diagnostics(r):
    """Post hoc descriptions. No further fitting or case selection."""
    w = weights(r)
    print("E(error*u), E(u^2)", w @ ((r.y - r.C) * r.u), w @ r.u**2)
    print("MSE H + correction", w @ (r.y - r.H - 5 * r.u) ** 2)
    # B's depth change from t-4 to t-3 minutes ends before A's cue bin.
    # Count only movement in the same direction, with no change of side
    # between t-3 and t relative to the reference layer.
    h = np.stack(r.h)
    same_side = (np.stack(r.c)[:, -3] + h[:, 7]) * r.s > 0
    before = (h[:, 4] * r.s > 0) & same_side
    after = r.y * r.s > 0
    for cue, sub in r.groupby("cue"):
        mask = r.cue == cue
        print(
            "cue, n, toward before forecast, after, after & pre-cue, contribution",
            cue,
            len(sub),
            (sub["last"] * sub.s > 0).sum(),
            (mask & after).sum(),
            (mask & after & before).sum(),
            w[mask] @ sub.saved,
        )
    # Delete one test loss at a time, keeping fits and recipient weights fixed.
    by_b = r.groupby("b").saved
    deleted = w @ r.saved + w * (by_b.transform("mean") - r.saved) / (
        1 - 1 / by_b.transform("size")
    )
    print("single loss deletions", deleted.min(), deleted.max())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    tags = read(args.source)
    rows = select(tags, audit=True)
    r = predict(rows)
    print("set n buzz win loss tie last H C F reverse always saved best_m max_saved")
    for name, part in r.groupby("b"):
        summary(name, part)
    bounds = [summary(name, part) for name, part in r.groupby("group")]
    summary("all", r)
    rotations(r)
    for g in PAIRS:
        summary(f"omit-{g}", predict(rows[rows.group != g]))
    summary("no-prior-approach", r[r.s * r["last"] <= 0])
    summary("first-runs", r[(r.runA == 1) & (r.runB == 1)])
    summary("no-B-buzz-overlap", r[r.clear])
    for shift in (-1, 1):
        summary(f"A-shift{shift:+}", predict(select(tags, shift)))
    print("post hoc mean of separate bounds", np.mean(bounds))
    diagnostics(r)
    if args.details:
        print(r.drop(columns=["h", "c"]).to_csv(index=False, float_format="%.12g"), end="")


if __name__ == "__main__":
    main()
