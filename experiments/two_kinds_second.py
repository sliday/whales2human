"""Second program for both plans, written with pandas and without importing the first. python experiments/two_kinds_second.py INPUTS"""
import hashlib
import io
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy import optimize, stats
from scipy.io import loadmat

root = pathlib.Path(sys.argv[1])


def source(name):
    """The bytes of one input, refused if missing or not the listed version. Written apart from the first program."""
    listed = dict(reversed(line.split()) for line in pathlib.Path(__file__).with_name("two-kinds.sha256").read_text().splitlines())
    path = pathlib.Path(root) / name
    if name not in listed or not path.is_file():
        sys.exit(f"refused, missing or not listed: {name}")
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != listed[name]:
        sys.exit(f"refused, not the listed version: {name} {digest}")
    print("verified", digest, name)
    return io.BytesIO(data)


tab = pd.read_csv(source("S19A/retag.csv"), low_memory=False)
tab = tab[tab.Focal == 1].copy()
tab["day"] = tab.Tag.str[2:5]
g = [f"ICI{i}" for i in range(1, 41)]
pair = tab.merge(tab, on=["day", "nClicks"], suffixes=("", "_b"))
pair = pair[pair.Tag != pair.Tag_b]
gap = np.abs(pair[g].to_numpy() - pair[[c + "_b" for c in g]].to_numpy())
twice = set(pair.codaNUM2018[(gap <= .002).all(1)])
tab = tab.sort_values(["Tag", "TsTo"])
last = (tab.TsTo + tab.Duration).groupby(tab.Tag).shift()
tab["bout"] = (~(tab.TsTo - last < 10)).groupby(tab.Tag).cumsum()
meta = pd.read_csv(source("S58B/codamd.csv"))
c = tab.merge(meta[["codanum", "Duration", "codatype", "handv", "whale"]], left_on="codaNUM2018", right_on="codanum", suffixes=("", "_m"))
c = c[((c.Duration - c.Duration_m).abs() <= .001) & ~c.codaNUM2018.isin(twice)]
spec = pd.read_csv(source("S182C/clickspec.csv"))
hz = np.array([float(h) for h in spec.columns[2:]])
use = (hz >= 1000) & (hz < 10000)
raw = np.log(spec.iloc[:, 2:].to_numpy()[:, use])
spec = spec[["codanum", "clicknum"]].assign(row=np.arange(len(spec)), top=np.log(hz[use][raw.argmax(1)]))
have = spec.groupby("codanum").size()
c = c[c.codanum.map(have) == c.nClicks]
X = raw - raw.mean(1, keepdims=True)


def depth(tag, t):
    f = next((root / "S06").glob(f"sw??_{tag[2:]}prh*.mat"))
    m = loadmat(source(f"S06/{f.name}"), variable_names=["p", "fs"])
    return m["p"].ravel()[np.floor(m["fs"].ravel()[0] * t).astype(int)]


print("FIRST TEST")
rng, num, den, res = np.random.default_rng(7), [], [], {}
for tag in ("sw061b", "sw085a", "sw090a"):
    q = c[c.Tag == tag].copy()
    q["z"] = depth(tag, q.TsTo.to_numpy())
    k = q[["codanum", "z", "bout"]].merge(spec, on="codanum")
    x = X[k.row]
    S, D = (k.z < 5).to_numpy(), (k.z >= 30).to_numpy()
    a = x[D].mean(0) - x[S].mean(0)
    k["u"] = ((x - x[S].mean(0)) @ a) / (a @ a)
    lz = np.log1p(k.z / 10).to_numpy()
    up = (k.u > .5).to_numpy()
    fit = optimize.minimize(lambda b: np.logaddexp(0, b[0] + b[1] * lz).sum() - (b[0] + b[1] * lz)[up].sum() + 5e-7 * b @ b, [-5., 5.], method="BFGS")
    chance = 1 / (1 + np.exp(-(fit.x[0] + fit.x[1] * lz)))
    zone = k.z[(chance >= .2) & (chance <= .8)]
    R = k.z.between(zone.min(), zone.max()).to_numpy()
    mid = k.u.between(.3, .7).to_numpy()
    w = up[R].mean()
    two = (1 - w) * mid[S].mean() + w * mid[D].mean()
    m = k.groupby("codanum").agg(u=("u", "mean"), z=("z", "first")).reset_index().sort_values(["z", "codanum"]).reset_index(drop=True)
    m["local"] = [m.u[[j for j in range(i - 4, i + 5) if j != i and 0 <= j < len(m)]].mean() for i in range(len(m))]
    local = k.codanum.map(m.set_index("codanum").local).to_numpy()
    rest = np.concatenate([k.u[S] - k.u[S].mean(), k.u[D] - k.u[D].mean()])
    slide = np.mean([((v + rest >= .3) & (v + rest <= .7)).mean() for v in local[R]])
    num.append(R.sum() * (mid[R].mean() - two)), den.append(R.sum() * (slide - two))
    # another method: likelihood of range clicks, two ends mixed against one normal at the local mean
    sS, sD = k.u[S].std(), k.u[D].std()
    u = k.u[R].to_numpy()
    A, B = stats.norm.pdf(u, 0, sS), stats.norm.pdf(u, 1, sD)
    best = optimize.minimize_scalar(lambda v: -np.log(v * B + (1 - v) * A + 1e-300).sum(), bounds=(0, 1), method="bounded").x
    d = np.log(best * B + (1 - best) * A + 1e-300) - stats.norm.logpdf(u, local[R], np.sqrt((sS ** 2 + sD ** 2) / 2))
    res[tag] = pd.Series(d).groupby(k.bout[R].to_numpy()).agg(["sum", "size"])
    print(f"{tag}: {R.sum()} clicks, middle {mid[R].mean():.4f}, two kinds {two:.4f}, slide {slide:.4f}; log-likelihood per click, two ends minus slide {d.mean():+.3f}")
print(f"K {sum(num) / sum(den):+.4f}")
draws = []
for _ in range(4000):
    s = pd.concat([v.iloc[rng.integers(len(v), size=len(v))] for v in res.values()])
    draws.append(s["sum"].sum() / s["size"].sum())
print(f"all tags: {sum(v['sum'].sum() for v in res.values()) / sum(v['size'].sum() for v in res.values()):+.3f} [{np.quantile(draws, .025):+.3f}, {np.quantile(draws, .975):+.3f}], bouts resampled")

print("FOLLOW-UP, one regression per whale with a dummy for each tag and coda type")
new = dict(TBB=("119b", "091a", "097a"), FRUIT=("106a",), JOCASTA=("114b", "133a"), SAM=("091b",), LAIUS=("100a", "134a"), SOPH=("100b",), LADYO=("115b",))
y = spec.groupby("codanum").top.mean()
out = []
for whale, tags in new.items():
    q = pd.concat([c[(c.Tag == "sw" + t) & (c.handv == "a")].assign(z=lambda v, t=t: depth("sw" + t, v.TsTo.to_numpy())) for t in tags])
    x = np.log1p(q.z.clip(lower=0) / 10).to_numpy()
    dummy = pd.get_dummies(q.Tag + q.codatype).to_numpy(float)
    left = x - dummy @ np.linalg.lstsq(dummy, x, rcond=None)[0]
    b = np.linalg.lstsq(np.column_stack([x, dummy]), q.codanum.map(y).to_numpy(), rcond=None)[0][0]
    rank = stats.spearmanr(left, q.codanum.map(y) - dummy @ np.linalg.lstsq(dummy, q.codanum.map(y).to_numpy(), rcond=None)[0])[0]
    out.append((whale, len(q), b, left @ left, rank))
out = pd.DataFrame(out, columns=["whale", "codas", "slope", "S", "rank correlation"])
print(out.round(4).to_string(index=False))
o = out[out.S >= .5]
# another method: random-effects mean over whales, noise from codas SD .05
v = .05 ** 2 / o.S
tau = max(0, ((o.slope - np.average(o.slope, weights=1 / v)) ** 2 / v).sum() - len(o) + 1) / (sum(1 / v) - sum(v ** -2) / sum(1 / v))
w = 1 / (v + tau)
mean, se = np.average(o.slope, weights=w), np.sqrt((w * (o.slope - np.average(o.slope, weights=w)) ** 2).sum() / (len(o) - 1) / w.sum())
t = stats.t.ppf(.975, len(o) - 1)
print(f"random-effects mean {mean:+.4f} [{mean - t * se:+.4f}, {mean + t * se:+.4f}]")
