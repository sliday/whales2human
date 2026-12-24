"""T-191. Forecast departure at a shallow minute boundary. See surface-buzz-plan.md."""

import argparse
import hashlib
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadr

TRAIN = ("Manuscript_mtab_etab.Rd",
         "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb")
TEST = ("Supplementary_data.Rdata",
        "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8")
EARLY = {199: ("199a", "199b", "199c"), 182: ("182a", "182b"), 186: ("186a", "186b")}
LATE = {1: ("241a", "241b"), 3: ("244a", "245a"), 8: ("255b", "255c"), 9: ("259a", "259b")}
STOP = {"182": "2017-07-01 22:18", "186": "2017-07-06 04:12"}
MINUTE = pd.Timedelta(minutes=1)
H = ["depth", "change", "age", "capped", "deepest", "last", "strokes", "activity"]
C = H + ["end", "first", "second", "net", "effort", "prior", "total"]
MODELS = ["H", "C", "F", "reverse", "raise"]


def load(folder, transfer):
    name, digest = TEST if transfer else TRAIN
    path = folder / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Wrong SHA-256 for {name}")
    data = pyreadr.read_r(str(path))
    m = data["mtab"]
    time, tag, buzz, stroke = (("datetime", "ind", "BUZZ_pres", "fluken") if transfer
                               else ("Start_UTC", "Tag_ID", "nBUZZ", "fl_rate"))
    # Positions in the original mtab, starting at 1, independent of R row names.
    m = m[[time, tag, "depth_first", buzz, stroke]].copy()
    m.columns = ["time", "tag", "z", "buzz", "stroke"]
    m["row"] = np.arange(1, len(m) + 1)
    rounded = m.time.dt.round("100ms")
    assert (rounded - m.time).abs().max() < pd.Timedelta(microseconds=1)
    m["time"] = rounded
    m["ok"] = True
    if transfer:
        m["ok"] = data["fitBool_baseline"].iloc[:, 0].fillna(False).to_numpy()
        assert m.buzz.dropna().isin([0, 1]).all()
    else:
        m["buzz"] = m.buzz.gt(0).astype(float).where(np.isfinite(m.buzz))
    tracks = {}
    for key, g in m.groupby("tag", observed=True):
        code = key[-4:]
        g = g.sort_values("time").reset_index(drop=True)
        if code[:3] in STOP:
            g["ok"] = g.time <= pd.Timestamp(STOP[code[:3]])
        assert g.time.is_unique and g.time.notna().all()
        tracks[code] = g
    return tracks


def history(g, n):
    """Require n *completed* minutes of activity plus depth at the next boundary."""
    contiguous = g.time.diff(n).eq(n * MINUTE)
    assert g.time.diff().dropna().ge(MINUTE).all()
    depth = g.ok & np.isfinite(g.z)
    activity = np.isfinite(g.stroke) & g.buzz.isin([0, 1])
    return (contiguous & depth.rolling(n + 1).sum().eq(n + 1)
            & activity.shift(1, fill_value=False).rolling(n).sum().eq(n))


def pair(a, b, shift=0):
    # A anchor is the end of the second cue minute. Never read its new activity.
    x = pd.DataFrame(dict(
        anchor=a.time + pd.Timedelta(seconds=shift), covered=history(a, 5),
        a1=a.row.shift(2), a2=a.row.shift(), end=a.z, first=a.z.diff().shift(),
        second=a.z.diff(), net=a.z.diff(5), effort=a.stroke.shift().rolling(2).mean(),
        prior=a.buzz.shift(3).rolling(3).mean(), total=a.buzz.shift().rolling(2).sum(),
        order=a.buzz.shift() - a.buzz.shift(2)))
    # Count through the current sample. Break a spell at gaps or missing depth.
    shallow = b.ok & b.z.le(10)
    starts = ~shallow | ~shallow.shift(fill_value=False) | b.time.diff().ne(MINUTE)
    spell = b.row.where(starts).ffill().astype(int)
    age = b.groupby(spell).cumcount().add(1).clip(upper=11)
    r = pd.DataFrame(dict(
        time=b.time, limit=b.time - MINUTE, B=b.tag, row=b.row, spell=spell,
        depth=b.z, change=b.z.diff(), age=age, capped=age.clip(upper=6),
        deepest=b.z.rolling(11).max(), last=b.stroke.shift(),
        strokes=b.stroke.shift().rolling(10).mean(), activity=b.buzz.shift().rolling(10).mean(),
        after=b.z.shift(-1), y=b.z.shift(-1).ge(30).astype(int)))
    r = pd.merge_asof(r, x, left_on="limit", right_on="anchor", direction="backward")
    r["lag"] = (r.time - r.anchor).dt.total_seconds()
    r["A"] = a.tag.iloc[0]
    follow = (b.ok & np.isfinite(b.z)).shift(-1, fill_value=False) & b.time.diff().shift(-1).eq(MINUTE)
    gates = {"B_history": history(b, 10), "B_follow": follow, "shallow": age.ge(2) & shallow,
             "deepening": r.change.le(2), "A_history": r.covered.eq(True) & r.lag.ge(60) & r.lag.lt(120)}
    counts = Counter(input=len(r))
    for label, ok in gates.items():
        counts[label] = len(r) - int(ok.loc[r.index].sum())
        r = r.loc[ok].copy()
    counts.update(kept=len(r), both=int(r.total.eq(2).sum()), neither=int(r.total.eq(0).sum()))
    assert np.isfinite(r[C + ["after", "order"]]).all().all()
    return r, counts


def sample(tracks, groups, shift=0, alternate=False):
    pieces, totals = [], Counter()
    for group, ids in groups.items():
        for i, b in enumerate(ids):
            a = "254a" if alternate else ids[i-1]
            r, counts = pair(tracks[a], tracks[b], shift)
            totals.update(counts)
            pieces.append(r.assign(group=group))
    print("Exclusions through A_history, then retained rows and ties", dict(totals))
    return pd.concat(pieces, ignore_index=True)


def logistic(training, columns):
    """Minimize penalized logistic loss by Newton steps with a free intercept."""
    values = training[columns].to_numpy(float)
    mu, sd = values.mean(axis=0), values.std(axis=0)
    sd[sd == 0] = 1
    x = np.column_stack([np.ones(len(training)), (values - mu) / sd])
    y = training.y.to_numpy()
    beta = np.zeros(x.shape[1])
    penalty = np.diag([0] + [10] * len(columns))
    for _ in range(60):
        p = sigmoid(x @ beta)
        grad = x.T @ (p - y) + penalty @ beta
        hess = (x.T * (p * (1 - p))) @ x + penalty
        if np.max(np.abs(grad)) < 1e-9:
            def predict(frame):
                return beta[0] + ((frame[columns].to_numpy(float) - mu) / sd) @ beta[1:]
            return predict
        beta -= np.linalg.solve(hess, grad)
    raise ArithmeticError("Logistic fit did not converge")


def sigmoid(z):
    return np.exp(-np.logaddexp(0, -z))


def forecast(sample_rows, h, c):
    r = sample_rows.loc[sample_rows.total.eq(1)].reset_index(drop=True)
    assert r.row.is_unique and r.order.isin([-1, 1]).all()
    z, step = c(r), np.log(2) / 2
    p = {"H": sigmoid(h(r)), "C": sigmoid(z), "F": sigmoid(z + step * r.order),
         "reverse": sigmoid(z - step * r.order), "raise": sigmoid(z + step)}
    for key, prob in p.items():
        r["p_" + key] = prob
        r[key] = (prob - r.y) ** 2
    r["gain"] = r.C - r.F
    r["gradient"] = (r.p_C - r.y) * r.order
    return r


def mean_gain(r):
    return r.groupby("group").gain.mean().mean()


def rotations(r):
    # Swapping a label swaps F and reverse. Reuse their losses at fixed C.
    rng = np.random.default_rng(312)
    sims = np.zeros(1999)
    weight = 1 / (r.groupby("group").y.transform("size") * r.group.nunique())
    movable = 0
    for _, s in r.groupby("spell", sort=True):
        order = s.order.to_numpy()
        if np.ptp(order):
            movable += len(s)
        offsets = rng.integers(len(s), size=(len(sims), 1))
        rotated = order[(np.arange(len(s)) - offsets) % len(s)]
        delta = np.where(rotated == order, s.gain.to_numpy(), (s.C - s.reverse).to_numpy())
        sims += delta @ weight.loc[s.index].to_numpy()
    n = np.count_nonzero(sims >= mean_gain(r) - 1e-14)
    print(f"Within spells: {movable} movable, {n}/1999 at least as good, tail {(1+n)/2000:.4f}")


def summary(label, r):
    print(label, len(r), "forecasts,", r.y.sum(), "departures,", r.spell.nunique(), "spells")
    if not r.empty:
        print(r.groupby("group")[MODELS + ["gain", "gradient"]].mean().mean().round(9).to_dict())


def describe(r, details):
    summary("Discordant", r)
    print("Lag range (seconds)", r.lag.min(), r.lag.max(), "Distinct buzz-positive minutes",
          len(np.unique(np.where(r.order == 1, r.a2, r.a1))))
    for keys in [["group"], ["B", "order"], ["order"]]:
        parts = r.groupby(keys, observed=True)
        out = parts.y.agg(["size", "sum"]).join(parts.spell.nunique())
        print(out.join(parts[MODELS + ["gain", "gradient"]].mean()).to_string(float_format="%.8f"))
    print("Improved, worse, tied", (r.gain > 0).sum(), (r.gain < 0).sum(), (r.gain == 0).sum())
    if details:
        cols = ["group", "A", "a1", "a2", "lag", "order", "B", "row", "spell",
                "age", "depth", "change", "after", "y", "p_H", "p_C", "p_F", "C", "F", "gain"]
        print(r[cols].astype({"a1": int, "a2": int, "order": int}).to_csv(index=False, lineterminator="\n"), end="")


def diagnostics(train, r):
    # Adjacent forecasts may have the same positive minute on opposite sides.
    keep, last = [], {}
    for i, b, first, second in zip(r.index, r.B, r.a1, r.a2):
        if first > last.get(b, 0):
            keep.append(i)
            last[b] = second
    summary("Disjoint A windows", r.loc[keep])
    rates = train.groupby("age").y.agg(["size", "sum"])
    p = r.age.map((rates["sum"] + 0.5) / (rates["size"] + 1))
    print("Age alone", ((p - r.y) ** 2).groupby(r.group).mean().mean())
    no_strokes = logistic(train, [x for x in C if x not in ("last", "strokes")])
    summary("Omit B strokes from C and F", forecast(r, logistic(train, H), no_strokes))


def reuse_audit(tracks, r):
    """Post hoc. A lone positive can occupy both sides of adjacent forecasts."""
    positive = r.a2.where(r.order == 1, r.a1)
    twice = positive.duplicated(keep=False)
    print(r.groupby([twice.rename("reused"), "order"]).y.agg(["size", "sum"]))
    assert not r.loc[twice & (r.order == 1), "y"].any()
    summary("First use only", r[~positive.duplicated()])
    summary("Without 9", r[r.group != 9])
    print("Pooled minutes", r[["C", "F", "gain"]].mean().to_dict())
    print("Fraction of net loss from 9", r.loc[r.group == 9, "gain"].mean()
          / r.groupby("group").gain.mean().sum())
    print("At 0.5, positive forecasts", (r[["p_C", "p_F"]] >= 0.5).sum().to_dict())

    # Of the 01s, how many could supply a 10 next? For diagnosis only.
    following = pd.concat(tracks.values()).set_index("row")
    recent = r[r.order == 1]
    a = following.loc[recent.a2 + 1]
    assert (a.tag.to_numpy() == recent.A.to_numpy()).all()
    assert (a.time.to_numpy() == recent.anchor.to_numpy()).all()
    isolated = recent[(a.ok & a.buzz.eq(0)).to_numpy()]
    print("01 with subsequent A zero", len(isolated), "departures", isolated.y.sum(),
          "B too deep", (isolated.after > 10).sum(),
          "B still shallow but deepening too fast",
          ((isolated.after <= 10) & (isolated.after - isolated.depth > 2)).sum(),
          "used again", twice.loc[isolated.index].sum())


def challenge(tracks, r, h, c):
    rotations(r)
    for key in ["group", "spell"]:
        gains = {k: float(mean_gain(r[r[key] != k])) for k in r[key].unique().tolist()}
        print("Omit", key, "min/max", min(gains.items(), key=lambda x: x[1]),
              max(gains.items(), key=lambda x: x[1]))
    summary("No deepening", r[r.change <= 0])
    summary("Already shallow", r[r.age >= 5])
    for shift in [-20, 20]:
        summary(f"A clock {shift:+d}s", forecast(sample(tracks, LATE, shift), h, c))
    other = forecast(sample(tracks, {8: LATE[8]}, alternate=True), h, c)
    common = r.loc[(r.group == 8) & r.row.isin(other.row), "row"]
    summary("8 with original A", r[r.row.isin(common)])
    summary("8 with 254a", other[other.row.isin(common)])
    joint = r[r.row.isin(common)]
    if len(joint):
        same = joint.order == joint.row.map(other.set_index("row").order)
        print("Orders agree", same.sum(), "Substitute order only", joint.F.where(same, joint.reverse).mean())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    train = sample(load(args.folder, False), EARLY)
    print("Fit", len(train), "rows,", train.y.sum(), "departures")
    h, c = logistic(train, H), logistic(train, C)
    if args.transfer:
        tracks = load(args.folder, True)
        r = forecast(sample(tracks, LATE), h, c)
        describe(r, args.details)
        challenge(tracks, r, h, c)
        diagnostics(train, r)
        reuse_audit(tracks, r)
    else:
        print("In sample only")
        r = forecast(train, h, c)
        describe(r, args.details)
        diagnostics(train, r)


if __name__ == "__main__":
    main()
