"""Rebuild search-travel cases by all time differences and augmented least squares."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import rdata


def prepare(rows):
    x = rows[["depth_first", "depth_mean", "pitch_mean", "fl_rate",
              "nBUZZ", "BUZZ_prop", "RC_prop"]].astype(float)
    d, m, p, s, n, b, r = (x[col] for col in x)
    base = rows.Session.eq("Baseline")
    good = base & np.isfinite(x).all(axis=1)
    # Minimum travel is displacement plus twice the distance outside the endpoints.
    delta = d.shift(-1) - d
    outside = np.maximum(0, np.maximum(m - np.maximum(d, d.shift(-1)),
                                      np.minimum(d, d.shift(-1)) - m))
    move = abs(delta) + 2*outside
    columns = [d, d.diff(), d.diff(3), d.diff(5), abs(d.diff()), d.gt(300), d.gt(600),
               p.shift(), s.shift(), n.shift(), b.shift(), r.shift(),
               r.shift().rolling(3).mean(), r.shift().rolling(5).mean(),
               abs(p.shift()), abs(p.shift()).rolling(5).mean(),
               move.shift(), move.shift().rolling(5).mean()]
    history = pd.concat(columns, axis=1).to_numpy(dtype=float)
    past = good.shift().rolling(5).sum().eq(5) & d.ge(100) & r.shift().gt(0)
    return dict(time=np.array([round(1000*t) for t in rows.Start_UTC]),
                ids=rows.index.to_numpy(), A=(past & good).to_numpy(),
                B=(base & past & np.isfinite(d)).to_numpy(), hist=history,
                val=x.to_numpy(), move=move.to_numpy(), net=abs(delta).to_numpy())


def rebuild(path):
    if sha256(path.read_bytes()).hexdigest() != (
        "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
    ):
        raise SystemExit("Incorrect S148M input")
    frame = rdata.read_rda(path)["mtab"]
    cases = []
    for prefix, links in [("sw05_199", ["ab", "bc", "ca"]),
                          ("sw17_182", ["ab", "ba"]), ("sw17_186", ["ab", "ba"])]:
        for src, dst in links:
            a = prepare(frame[frame.Tag_ID == prefix+src])
            b = prepare(frame[frame.Tag_ID == prefix+dst])
            lags = b["time"][:, None] - a["time"][None, :] - 60000
            keep = (lags >= 30000) & (lags < 90000) & b["B"][:, None] & a["A"][None, :]
            for j, i in zip(*np.where(keep)):
                key = (prefix+src+dst, a["ids"][i], b["ids"][j])
                y, pitch = b["move"][j], abs(b["val"][j, 2])
                if not np.isfinite(y + pitch):
                    print("Missing follow-up", *key)
                    continue
                own = b["hist"][j]
                both = np.r_[own, a["hist"][i], a["val"][i, 1:6],
                             abs(a["val"][i, 1] - b["val"][j, 0])]
                cases.append(dict(key=key, group=prefix, own=own, both=both,
                                  lag=lags[j, i]/1000, r=a["val"][i, -1], y=y,
                                  last=b["move"][j-1], pitch=pitch, net=b["net"][j],
                                  stable=b["move"][j-1] >= b["move"][j-2]))
    return pd.DataFrame(cases)


def fit(train, test, field, target):
    x = np.vstack(train[field])
    sd = x.std(axis=0)
    sd[sd == 0] = 1
    z = (x - x.mean(axis=0)) / sd
    # Fit the intercept explicitly. Only slope columns get penalty rows.
    design = np.column_stack((np.ones(len(x)), z))
    aug = np.vstack((design, np.sqrt(20)*np.eye(design.shape[1])[1:]))
    rhs = np.r_[train[target], np.zeros(z.shape[1])]
    beta = np.linalg.lstsq(aug, rhs, rcond=None)[0]
    return beta[0] + (np.vstack(test[field]) - x.mean(axis=0)) / sd @ beta[1:]


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Pass S148M file and pipe --cases output to this checker")
    data = rebuild(Path(sys.argv[1]))
    for group, test in data.groupby("group"):
        train = data[data.group != group]
        data.loc[test.index, "H"] = fit(train, test, "own", "y").clip(0)
        data.loc[test.index, "raw"] = fit(train, test, "both", "y")
        data.loc[test.index, "q"] = fit(train, test, "both", "r").clip(0, 60)
    data["C"] = data.raw.clip(0)
    data["e"] = data.r - data.q
    data["F"] = (data.raw - data.e/10).clip(0)
    data["gain"] = (data.C - data.F) * (data.C + data.F - 2*data.y)

    header = next(line for line in sys.stdin if line.startswith("direction,ar,br,"))
    print_rows = list(csv.DictReader(sys.stdin, fieldnames=header.strip().split(",")))
    results = {(r["direction"], int(r["ar"]), int(r["br"])): r for r in print_rows}
    assert len(results) == len(print_rows) == len(data) and set(results) == set(data.key)
    fields = "lag r q e pitch net y last H raw C F gain".split()
    observed = np.array([[float(results[key][name]) for name in fields] for key in data.key])
    assert all(str(t.stable) == results[t.key]["stable"] for t in data.itertuples())
    expected = data[fields].to_numpy()
    np.testing.assert_allclose(observed, expected, rtol=0, atol=1e-8)
    print("verified", len(data), "pairs, max absolute difference", abs(observed-expected).max())
    losses = data[["H", "C", "F"]].sub(data.y, axis=0)**2
    print("Equal-group MSE", losses.groupby(data.group).mean().mean().to_dict())
    # Descriptive decomposition added after scoring to show what endpoints missed.
    flat = data[(data.pitch <= .10) & (data.y >= 10)]
    print("Small tilt and >=10 m", len(flat), "of", sum(data.pitch <= .10),
          "including", sum(flat.net < 10), "below 10 m net")
    print(flat.loc[flat.net.idxmin(), ["key", "net", "pitch", "y"]].to_dict())


if __name__ == "__main__":
    main()
