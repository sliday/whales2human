"""Independently pair forward from A and audit T-194 --details output."""

import hashlib
import io
import sys
from math import isfinite
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadr
import rdata
from scipy.spatial.distance import cdist


def rebuild(folder, transfer):
    if transfer:
        path = folder / "Supplementary_data.Rdata"
        sha = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
        names = ["ind", "datetime", "depth_first", "fluken", "BUZZ_pres"]
        sets = {"19-1": "241a 241b", "19-3": "244a 245a",
                "19-8": "255b 255c", "19-9": "259a 259b"}
    else:
        path = folder / "Manuscript_mtab_etab.Rd"
        sha = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
        names = ["Tag_ID", "Start_UTC", "depth_first", "fl_rate", "nBUZZ"]
        sets = {"05-199": "199a 199b 199c", "17-182": "182a 182b", "17-186": "186a 186b"}
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"Unexpected file: {path.name}")
    # pyreadr doesn't expose all R attributes and separate logical vectors.
    meta = rdata.read_rda(path)
    table = pyreadr.read_r(str(path), use_objects=["mtab"])["mtab"][names].copy()
    table.index = meta["mtab"].index
    if transfer:
        table = table[meta["fitBool_baseline"]]
    first_end = {}
    histories, outcomes, rows = {}, {}, []
    for group, ids in sets.items():
        stop = {"17-182": "2017-07-01 22:18", "17-186": "2017-07-06 04:12"}.get(group)
        tags = ids.split()
        for tag in tags:
            t = table[table[names[0]] == f"sw{group[:2]}_{tag}"]
            if stop:
                t = t[t[names[1]] <= pd.Timestamp(stop)]
            data = {round(ts.timestamp()*1000): (row, z, s, flag)
                    for row, _, ts, z, s, flag in t.itertuples(name=None)}
            first_end[tag] = min(ms for ms in data if ms+60000 not in data)
            summaries, labels = {}, {}
            for ms, (row, z, s, flag) in data.items():
                times = range(ms-300000, ms+60000, 60000)
                if not all(key in data for key in times):
                    continue
                bins = [data[key] for key in times]
                depths = [v[1] for v in bins]
                strokes = [v[2] for v in bins[:5]]
                flags = [v[3] for v in bins[:5]]
                if not all(map(isfinite, depths+strokes+flags)):
                    continue
                flags = [int(f > 0) for f in flags]
                v = [abs(b-a) for a, b in zip(depths, depths[1:])]
                one = (4*strokes[-1] > sum(strokes[:4])) ^ (4*v[-1] > sum(v[:4]))
                motion = [z, z-depths[4], v[-1], z-depths[0], sum(v)/5, strokes[-1],
                          sum(strokes)/5, int(one)]
                summaries[ms] = (row, motion, flags, bins[4][0])
                if ms+60000 in data and isfinite(s) and isfinite(data[ms+60000][1]):
                    distance = abs(data[ms+60000][1]-z)
                    vertical = 5*distance > sum(v)
                    tie = 5*s == sum(strokes) or 5*distance == sum(v)
                    labels[ms] = (int(vertical) + 2*int(5*s > sum(strokes)), tie)
                    if transfer and row in (27816, 28750, 32882):
                        print(row, "strokes vs prior mean", s, sum(strokes)/5,
                              "absolute change vs prior mean", distance, sum(v)/5)
            histories[tag], outcomes[tag] = summaries, labels

        for j, a in enumerate(tags):
            b = tags[(j+1) % len(tags)]
            for end, (_, am, af, cue_row) in histories[a].items():
                for t, (y, tie) in outcomes[b].items():
                    if not 60000 <= t-end < 120000:
                        continue
                    row, bm, bf, _ = histories[b][t]
                    if bm[0] < 100:
                        continue
                    x = bm + [bf[-1], sum(bf)/5] + am + [sum(af[:4])/4, abs(am[0]-bm[0])]
                    # Last complete B minute by cue onset, on B's clock.
                    prior_start = t + ((end-60000-t)//60000 - 1)*60000
                    early = end <= first_end[a] and t+60000 <= first_end[b]
                    rows.append(dict(group=group, A=a, B=b, row=row, cue_row=cue_row,
                                     lag=(t-end)/1000, prior=bm[7], y=y, cue=af[-1],
                                     before=outcomes[b].get(prior_start, (-1,))[0],
                                     x=x, early=early, tie=tie))
    return pd.DataFrame(rows).sort_values("row").reset_index(drop=True)


def check(folder, output, transfer):
    train = rebuild(folder, False)
    raw = rebuild(folder, True) if transfer else train
    lines = output.read_text(encoding="utf-8-sig").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("group,B,row,"))
    saved = pd.read_csv(io.StringIO("\n".join(lines[start:]))).sort_values("row").reset_index(drop=True)
    keys = raw.drop(columns=["x", "early", "tie"])
    pd.testing.assert_frame_equal(keys, saved[keys.columns], check_dtype=False, check_exact=True)
    for group, part in raw.groupby("group"):
        fit = train[train.group != group]
        for width in (10, 20):
            x = np.stack(fit.x)[:, :width]
            variance = x.var(axis=0)
            variance[variance == 0] = np.inf
            dist = cdist(np.stack(part.x)[:, :width], x, "seuclidean", V=variance)
            idx = np.argsort(dist, axis=1, kind="stable")[:, :50]
            frequency = np.eye(4)[fit.y.to_numpy()[idx]].sum(axis=1)
            observed = np.eye(4)[part.y]
            loss = ((frequency + 1 - observed*54)**2).sum(axis=1)/54**2
            expected = saved.loc[part.index]
            np.testing.assert_allclose(loss, expected["H" if width == 10 else "C"], rtol=0, atol=1e-10)
        q = (fit.cue.to_numpy()[idx].sum(axis=1) + 1) / 52
        base = (frequency[:, 1:3].sum(axis=1) + 2) / 54
        move = (part.cue.to_numpy()-q) * (frequency.min(axis=1)+1)/108
        error = part.y.isin([1, 2]).to_numpy() - base
        gain = move * (2*error-move)
        for key, value in {"q": q, "p": base, "gain": gain, "F": loss-gain}.items():
            np.testing.assert_allclose(value, expected[key], rtol=0, atol=1e-10)
        raw.loc[part.index, "saving"] = gain
        raw.loc[part.index, "base"] = base
        raw.loc[part.index, "updated"] = base + move
    print("Pooled probability of one increase by flag")
    print(raw.assign(actual=raw.y.isin([1, 2])).groupby("cue")[["actual", "base", "updated"]].mean())
    for name, block in [("verified", raw), ("no ties", raw[~raw.tie]),
                        ("initial blocks", raw[raw.early])]:
        means = block.groupby(["group", "B"]).saving.mean().groupby(level=0).mean()
        print(name, len(block), block.B.nunique(), means.mean(), means.round(7).to_dict())
    # Direct forward count. Keep a second tally using each target at most once.
    all_pairs, disjoint = [], []
    for _, block in raw.groupby("B"):
        prev = None
        last_used = -1
        for now in block.itertuples():
            if prev and now.row == prev.row+1 and now.cue != prev.cue:
                assert now.cue_row == prev.cue_row+1
                diff = (now.cue-prev.cue) * ((now.y in (1, 2)) - (prev.y in (1, 2)))
                all_pairs.append(diff)
                if prev.row > last_used:
                    disjoint.append(diff)
                    last_used = now.row
            prev = now
    for name, pairs in [("all", all_pairs), ("disjoint", disjoint)]:
        print(name, "buzz only, zero only, tied", *(pairs.count(d) for d in (1, -1, 0)))


if __name__ == "__main__":
    check(Path(sys.argv[1]), Path(sys.argv[2]), "--transfer" in sys.argv[3:])
