"""T-194. Does a feeding buzz predict which movements increase together?"""

import argparse
import hashlib
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import rdata


TRAIN = {"05-199": ("199a", "199b", "199c"), "17-182": ("182a", "182b"),
         "17-186": ("186a", "186b")}
TEST = {"19-1": ("241a", "241b"), "19-3": ("244a", "245a"),
        "19-8": ("255b", "255c"), "19-9": ("259a", "259b")}
STOP = {"17-182": "2017-07-01T22:18+00:00", "17-186": "2017-07-06T04:12+00:00"}
CELLS = np.eye(4)
MOVE = np.array([-1, 1, 1, -1])  # neither, depth only, strokes only, both


@dataclass
class Record:
    row: np.ndarray
    time: np.ndarray
    depth: np.ndarray
    strokes: np.ndarray
    buzz: np.ndarray
    use: np.ndarray

    def covered(self, i):
        # Five full minutes and the first depth at boundary i.
        if not 5 <= i < len(self.time):
            return False
        return (self.use[i-5:i+1].all() and np.isfinite(self.depth[i-5:i+1]).all()
                and np.isfinite(self.strokes[i-5:i]).all()
                and np.isfinite(self.buzz[i-5:i]).all())

    def outcome(self, i):
        v = np.abs(np.diff(self.depth[i-5:i+2]))
        s = self.strokes[i-5:i+1]
        return 2 * int(s[-1] > s[:-1].mean()) + int(v[-1] > v[:-1].mean())

    def history(self, i, caller=False):
        z = self.depth[i-5:i+1]
        d = np.diff(z)
        s = self.strokes[i-5:i]
        b = self.buzz[i-5:i]
        one = (s[-1] > s[:-1].mean()) != (abs(d[-1]) > abs(d[:-1]).mean())
        # Only the caller's movement through the cue minute goes into C.
        flags = [b[:-1].mean()] if caller else [b[-1], b.mean()]
        return [z[-1], d[-1], abs(d[-1]), z[-1]-z[0], abs(d).mean(),
                s[-1], s.mean(), float(one), *flags]


def load(folder, groups):
    transfer = groups == TEST
    if transfer:
        path = folder / "Supplementary_data.Rdata"
        digest = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
        key, fields = "ind", ["datetime", "depth_first", "fluken", "BUZZ_pres"]
    else:
        path = folder / "Manuscript_mtab_etab.Rd"
        digest = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
        key, fields = "Tag_ID", ["Start_UTC", "depth_first", "fl_rate", "nBUZZ"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected file: {path.name}")
    data = rdata.read_rda(path)
    table = data["mtab"]
    table["period"] = data["fitBool_baseline"] if transfer else True
    result = {}
    for group, names in groups.items():
        for name in names:
            frame = table[table[key] == f"sw{group[:2]}_{name}"]
            # rdata returns POSIXct as Unix seconds. Preserve fractions.
            t, z, strokes, flag = frame[fields].to_numpy(float, na_value=np.nan).T
            assert len(t) > 5 and (np.diff(t) == 60).all()
            assert datetime.fromtimestamp(t[0], timezone.utc).strftime("%j") == name[:3]
            assert (np.diff(frame.index) == 1).all() and frame.period.notna().all()
            use = frame.period.to_numpy(bool)
            if group in STOP:
                use = use & (t <= datetime.fromisoformat(STOP[group]).timestamp())
            known = np.isfinite(flag)
            assert (flag[known] >= 0).all()
            if transfer:
                assert set(flag[known]) <= {0, 1}
            buzz = np.where(known, (flag > 0).astype(float), np.nan)
            result[name] = Record(frame.index.to_numpy(), t, z, strokes, buzz, use)
    print(path.name, len(table), "rows, selected", sum(len(r.row) for r in result.values()))
    return result


def cases(tags, groups, shift=0):
    rows = []
    for group, names in groups.items():
        counts = Counter()
        for a, b in zip(names, names[1:] + names[:1]):
            A, B = tags[a], tags[b]
            for i, t in enumerate(B.time):
                if not B.covered(i):
                    counts["B_history_or_period"] += 1
                    continue
                if B.depth[i] < 100:
                    counts["shallow"] += 1
                    continue
                j = np.searchsorted(A.time, t - 60 - shift, side="right") - 1
                if not A.covered(j) or t - (A.time[j] + shift) >= 120:
                    counts["A_clock_or_history"] += 1
                    continue
                if (i+1 == len(B.time) or not B.use[i+1] or
                        not np.isfinite([B.strokes[i], B.depth[i+1]]).all()):
                    counts["followup_or_period"] += 1
                    continue

                h = B.history(i)
                x = h + A.history(j, caller=True) + [abs(A.depth[j] - B.depth[i])]
                lag = t - (A.time[j] + shift)
                assert 60 <= lag < 120
                # Earlier outcome must finish no later than cue onset.
                k = np.searchsorted(B.time, A.time[j-1] + shift, side="right") - 1
                before = B.outcome(k-1) if B.covered(k-1) else -1
                rows.append(dict(group=group, B=b, row=B.row[i], A=a, cue_row=A.row[j-1],
                                 lag=round(lag, 4), hour=int(t // 3600), prior=int(h[7]),
                                 before=before, cue=int(A.buzz[j-1]), y=B.outcome(i), x=x))
                counts["scored"] += 1
        assert sum(counts.values()) == sum(len(tags[n].row) for n in names)
        if not shift:
            print(group, dict(counts))
    return pd.DataFrame(rows)


def neighbours(train, test, dimensions):
    train = train.sort_values("row")
    x = np.stack(train.x)[:, :dimensions]
    sd = x.std(axis=0)
    sd[sd == 0] = np.inf
    assert len(x) >= 50 and set(train.group).isdisjoint(test.group)
    indices = []
    for point in test.x:
        dist = np.square((x - point[:dimensions]) / sd).sum(axis=1)
        indices.append(np.argsort(dist, kind="stable")[:50])
    cells = CELLS[train.y.to_numpy()[indices]].sum(axis=1)
    flags = train.cue.to_numpy()[indices].sum(axis=1)
    return (cells + 1) / 54, (flags + 1) / 52


def predict(train, test):
    # Development excludes the entire target group. Transfer uses all development.
    parts = []
    for group, f in test.groupby("group", sort=False):
        fit = train[train.group != group]
        h, _ = neighbours(fit, f, 10)
        c, q = neighbours(fit, f, 20)
        r = f.cue.to_numpy() - q
        step = c.min(axis=1) * r
        updated = c + 0.25 * step[:, None] * MOVE
        h_update = h + 0.25 * (h.min(axis=1) * r)[:, None] * MOVE
        reverse = 2*c - updated
        for p in (updated, reverse):
            assert (p > 0).all()
            for axis in (1, 2):
                np.testing.assert_allclose(p.reshape(-1, 2, 2).sum(axis=axis),
                                           c.reshape(-1, 2, 2).sum(axis=axis), atol=1e-14, rtol=0)
        y = CELLS[f.y.to_numpy()]
        lc, lu = [np.square(p - y).sum(axis=1) for p in (c, updated)]
        one = y[:, 1:3].sum(axis=1)
        prob = c[:, 1:3].sum(axis=1)
        error = one - prob
        # Same saving when forecasting just the event "exactly one increase".
        np.testing.assert_allclose(lc - lu, error**2 - (error - step/2)**2, atol=1e-14)
        out = f.drop(columns="x").assign(q=q, r=r, small=c.min(axis=1), one=one, p=prob,
                                         H=np.square(h-y).sum(axis=1),
                                         H_cue=np.square(h_update-y).sum(axis=1), C=lc, F=lu,
                                         reverse=np.square(reverse-y).sum(axis=1),
                                         gain=lc-lu, binary=error**2,
                                         updated=(error-step/2)**2,
                                         linear=4*step*error, penalty=4*step**2)
        out[["neither", "depth", "strokes", "both"]] = c
        parts.append(out)
    return pd.concat(parts, ignore_index=True)


def weights(f):
    size = f.groupby("B").row.transform("size")
    tags = f.groupby("group").B.transform("nunique")
    return (1 / (size * tags * f.group.nunique())).to_numpy()


def score(f, name, full=False):
    w = weights(f)
    print(name, len(f), "gain %.9f" % (w @ f.gain))
    if not full:
        return
    a, b = w @ f.linear, w @ f.penalty
    best = np.clip(a / (2*b), 0, 1)
    for flag, part in f.groupby("cue"):
        cells = np.bincount(part.y, minlength=4)
        earlier = part[part.before >= 0]
        print(" cue", flag, cells.tolist(), "prior to cue",
              earlier.before.isin([1, 2]).sum(), "/", len(earlier))
    metrics = ["H", "H_cue", "C", "F", "reverse", "binary", "updated", "linear", "penalty"]
    print(" ", " ".join("%s=%.9f" % (key, w @ f[key]) for key in metrics))
    print(" wins", (f.gain > 0).sum(), "losses", (f.gain < 0).sum(),
          "best weight %.6f gain %.9f" % (best, best*a-best**2*b))
    print(" gain contributions (zero, buzz)", *(w @ (f.gain * (f.cue == j)) for j in (0, 1)))


def switches(f, name):
    # Adjacent clocks on both tags, holding recipient fixed.
    same = (f.B == f.B.shift()) & (f.row.diff() == 1) & (f.cue_row.diff() == 1)
    pre = f.before.isin([1, 2]).astype(int).where(f.before >= 0)
    for sign in (1, -1):
        select = same & (f.cue.diff() == sign)
        after = sign * f.one.diff()[select]
        earlier = sign * pre.diff()[select].dropna()
        print("switch", name, "on" if sign == 1 else "off",
              "buzz only, zero only, tied", *(int((after == k).sum()) for k in (1, -1, 0)),
              "earlier", *(int((earlier == k).sum()) for k in (1, -1, 0)))


def rotations(f):
    # Same cell slack and outcomes. Shift only how unexpected A's flag was.
    rng = np.random.default_rng(941)
    w = weights(f)
    null = np.zeros(1999)
    movable = 0
    for _, part in f.groupby(["B", "hour"]):
        n = len(part)
        shifts = rng.integers(n, size=(len(null), 1))
        r = part.r.to_numpy()[(np.arange(n) - shifts) % n]
        if part.r.nunique() > 1:
            movable += n
        delta = part.small.to_numpy() * r / 2
        errors = (part.one - part.p).to_numpy()
        null += ((2*errors - delta) * delta) @ w[part.index]
    ge = (null >= w @ f.gain - 1e-12).sum()
    print("rotations", movable, "movable", ge, "of", len(null), "tail", (ge+1)/2000)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    tags = load(args.folder, TRAIN)
    train = cases(tags, TRAIN)
    groups, test = TRAIN, train
    if args.transfer:
        tags = load(args.folder, TEST)
        groups, test = TEST, cases(tags, TEST)
    f = predict(train, test)
    print("lag range", f.lag.min(), f.lag.max(), "distinct cue rows", f.cue_row.nunique())
    for group, part in f.groupby("group"):
        score(part, group, full=True)
        switches(part, group)
    score(f, "overall", full=True)
    switches(f, "all")
    for b, part in f.groupby("B"):
        score(part, b)
    rotations(f)
    for group in groups:
        score(f[f.group != group], "omit " + group)
    by_hour = {}
    for hour in f.hour.unique():
        kept = f[f.hour != hour]
        by_hour[hour] = weights(kept) @ kept.gain
    print("omit hour", len(by_hour), "range", min(by_hour.values()), max(by_hour.values()))
    score(f[f.prior == 0], "not already one")
    for shift in (-20, 20):
        score(predict(train, cases(tags, groups, shift)), f"clock {shift:+}")
    if args.details:
        print(f.to_csv(index=False, float_format="%.12g", lineterminator="\n"), end="")


if __name__ == "__main__":
    main()
