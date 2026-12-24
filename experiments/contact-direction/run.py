"""Rebuild the contact-direction study from separately acquired inputs."""
import csv
import hashlib
import itertools
import json
import math
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import motion as m
from signal_side import marks, prefix_reader, orientation
import tracks


def verify(root):
    pins = (HERE / "pins.sha256").read_text().splitlines()
    if len(pins) != 236:
        raise ValueError("manifest length")
    for row in pins:
        digest, name = row.split()
        with (root / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError("version mismatch on " + name)


def write(out, name, data):
    with (out / name).open("x", newline="") as f:
        if name.endswith(".csv"):
            writer = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(data)
        else:
            json.dump(data, f, indent=2, sort_keys=True, allow_nan=False,
                      default=lambda z:z.item())
            f.write("\n")


def calibration(rows, data, read):
    groups = {}
    for a in rows:
        if a.wearer:
            d = read(a, a.tick+10)[1]
            if d is not None:
                h, _ = orientation(data, a.tick)
                groups.setdefault(a.rec, []).append((h[0], d))
    pts = [np.median(v, axis=0) for v in groups.values() if len(v) >= 5]
    x, y = np.array(pts).T
    slope, intercept = np.polyfit(x, y, 1)
    err = y - slope*x - intercept
    return dict(chunks=len(x), measured=sum(map(len, groups.values())), slope=slope,
                offset=intercept, r2=1-err.var()/y.var(), rmse=np.mean(err**2)**.5)


def rotation(h, p, s, y, groups):
    num = math.prod(map(len, groups))
    exact = num <= 100000
    size = num if exact else 10000
    rng = np.random.default_rng(1474)
    null = np.zeros(size)
    # Make the Cartesian product by mixed radix. Shifts stay in their own REC.
    div = 1
    for g in groups:
        idx = (np.arange(size)//div % len(g) if exact
               else rng.integers(len(g), size=size))
        div *= len(g)
        loss = m.loss(y[g], h[g])
        gains = [sum(loss-m.loss(y[g], h[g]+m.correction(p[g], np.roll(s[g], k))))
                 for k in range(len(g))]
        null += np.array(gains)[idx]
    null /= len(h)
    gain = np.mean(m.loss(y,h)-m.loss(y,h+m.correction(p,s)))
    return dict(exact=exact, shifts=size, upper=np.mean(null >= gain-1e-10),
                mean=null.mean(), q95=np.percentile(null, 95),
                mixed_chunks=sum(int(len(set(s[g])) > 1) for g in groups))


def panel(rows, predict, name=None, out=None):
    if not rows:
        return {"n": 0}
    h = predict(rows)
    y = np.asarray([v.y for v in rows])
    p = np.asarray([v.x[1] for v in rows])
    s = np.asarray([v.side for v in rows])
    n = np.asarray([v.clicks for v in rows])
    recs = np.array([v.row.rec.split("_")[-1] for v in rows])
    groups = [np.flatnonzero(recs == r) for r in dict.fromkeys(recs)]
    displaced = s.copy()
    for g in groups:
        displaced[g] = np.roll(s[g], 1)
    a = m.correction(p, s) != 0
    predictions = m.forecasts(h, p, s, n, displaced)
    losses = {k:m.loss(y,v) for k,v in predictions.items()}
    gain = losses["history"]-losses["conditional"]

    def subset(g):
        if not len(g):
            return {"n": 0}
        scores = {k: z[g].mean() for k, z in losses.items()}
        return dict(n=len(g), corrections=int(a[g].sum()), gain=gain[g].mean(),
                    loss=scores, vs_auto=scores["automatic"]-scores["conditional"],
                    helped=int((gain[g] > 1e-10).sum()),
                    hurt=int((gain[g] < -1e-10).sum()))

    summary = subset(np.arange(len(y)))
    summary.update(active=subset(np.flatnonzero(a)), left=subset(np.flatnonzero(s < 0)),
                   right=subset(np.flatnonzero(s > 0)), dense_count=int((n>=5).sum()),
                   chunks={recs[g[0]]:subset(g) for g in groups},
                   omit={recs[g[0]]:gain[recs != recs[g[0]]].mean()
                         for g in groups if len(g)<len(y)},
                   null=rotation(h,p,s,y,groups))
    if name:
        # Locators and error contributions only. No trajectory, audio, lag or onset.
        write(out, name, [dict(line=v.row.line, active=int(a[i]),
                change=round(gain[i], 7), versus_auto=round(
                    losses["automatic"][i]-losses["conditional"][i], 7))
                for i,v in enumerate(rows)])
    return summary


def prior(rows, data, predict):
    before, shared = [], []
    for a in rows:
        t = a.row.tick-100
        b = m.history(data, t)
        end = m.heading(data, t+60)
        if b is not None and np.isfinite(end):
            shared.append(a)
            before.append(m.Trial(a.row, b[0], m.wrap(end-b[1]), a.side, a.clicks))
    return {"now": panel(shared,predict), "before": panel(before,predict)}


def score_social(rows, data, read, predict, out):
    results = dict(calibration=calibration(rows, data, read))
    for key, kw in [("primary",{}), ("early",dict(shift=-5)), ("late",dict(shift=5)),
                    ("body",dict(body=True)), ("loose",dict(guard=0)),
                    ("unspaced",dict(spacing=0)), ("distinct",dict(distinct=True))]:
        trials, counts = m.collect(rows,data,read,**kw)
        val = panel(trials, predict, "errors.csv" if key == "primary" else None, out)
        results[key] = dict(counts=counts,score=val)
        if key == "primary":
            results["placebo"] = prior(trials, data, predict)
    return results


def simulate(training, out):
    sets, rows = [], []
    for tag, trials in training.items():
        if not trials:
            continue  # keep in exclusion ledger, no score possible
        predict = m.fit([a for k,v in training.items() if k != tag for a in v])
        h = predict(trials)
        y = np.array([v.y for v in trials])
        p = np.array([v.x[1] for v in trials])
        sets.append((p,y,h))
        rows.append(dict(tag=tag, n=len(p), can_correct=int((abs(p)>=3).sum()), straight=m.loss(y,0).mean(),
                         momentum=m.loss(y,p).mean(), history=m.loss(y,h).mean()))
    write(out,"movement.csv",rows)
    rng = np.random.default_rng(610)
    p,y,h = (np.concatenate(z) for z in zip(*sets, strict=True))
    sizes = np.array([len(z[0]) for z in sets])
    def means(x):
        return np.add.reduceat(x, np.r_[0, np.cumsum(sizes)[:-1]]) / sizes
    scenarios = []
    for rate, error in itertools.product((0.,.5,1.), (0.,.2)):
        results = []
        for _ in range(1000):
            s = rng.choice([-1.,1.],size=len(y))
            response = rng.random(len(y)) < rate
            observed = np.where(rng.random(len(y)) < error, -s, s)
            z = m.wrap(y+2*m.correction(p,s)*response)
            target = m.loss(z, h+m.correction(p,observed))
            a = means(m.loss(z,h)-target)
            b = means(m.loss(z,h+m.reversal(p))-target)
            results.append([a.mean(),b.mean(),int((b>0).sum())])
        a, b, wins = np.array(results).T
        scenarios.append(dict(rate=rate, error=error, gain=a.mean(),
                   vs_auto=b.mean(), mean_win=np.mean((a>0)&(b>0)),
                   pass_rate=np.mean((a>0)&(b>0)&(wins>=9))))
    return scenarios


def run(root, out):
    verify(root)
    out.mkdir(exist_ok=True, parents=True)
    tags = ["sw"+stem[5:] for stem in m.DATES]
    rows = marks(root,tags+[m.TARGET])
    train, inventory = {}, {}
    for stem,tag in zip(m.DATES,tags,strict=True):
        train[tag], inventory[tag] = m.collect(rows[tag], m.load(root, stem))
    fit = m.fit([a for seq in train.values() for a in seq])
    data = m.load(root,"sw15_061b")
    target = rows[m.TARGET]
    social = score_social(target,data,prefix_reader(root,target),fit,out)
    write(out,"social.json",social)
    write(out,"tracks.json",tracks.report(root))
    write(out,"training.json",dict(inventory=inventory, simulations=simulate(train,out)))
    for key in ["primary","body","loose","early","late","distinct","unspaced"]:
        v = social[key]["score"]
        print(key, v["n"], "active", v.get("corrections",0), "gain", v.get("gain"))
    print("One stereo tag date. One separate track rehearsal. No paired-coda test.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: python3 -IB run.py DATA_DIR EMPTY_OUTPUT_DIR")
    run(Path(sys.argv[1]), Path(sys.argv[2]))
