"""Did the tag slide on the whale the way the published turn of S06 says? Rules 8 to 12 of plan.md.

slide.py S06 --planted   first: slides of known size planted in the 16 files with one fixed turn
slide.py S06             the 11 files whose turn changes, then the hours each file is off; writes slides.csv and nose.csv
Needs NumPy and SciPy. About a minute.
"""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.signal import butter, sosfiltfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from axis import SIGN, axis, beats, between, blocks, mend, parts, table  # noqa: E402

UP = np.radians(5.6)
TYPICAL = np.array([np.cos(UP), 0, np.sin(UP)])  # the middle of the readable dives, rule 8
UNSTEADY = ["sw16_133b"]  # its magnetometer cannot be read, T-1613


def unit(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def basis(a, m):
    e, f = unit(a), unit(np.cross(a, m))
    return np.stack([e, f, np.cross(e, f)], -1)


def record(path):
    """Everything in blocks of 5 s: time, rise, gravity in the tag's own frame, the published turn C from tag to whale."""
    d = loadmat(path, variable_names=["p", "fs", "A", "M", "Aw", "Mw"])
    fs = float(d["fs"].item())
    s, p = round(5 * fs), mend(d["p"], fs)
    A, M, Aw, Mw = (d[k].astype(float) for k in ("A", "M", "Aw", "Mw"))
    mid = np.arange(s // 2, len(p) // s * s, s)
    C = np.einsum("nij,nkj->nik", basis(Aw[mid], Mw[mid]), basis(A[mid], M[mid]))
    P = blocks(p, s)
    swing = sosfiltfilt(butter(4, [0.12, 0.35], "band", fs=fs, output="sos"),
                        np.nan_to_num(M / np.nanmedian(np.linalg.norm(M, axis=1))), axis=0)
    return dict(tag=Path(path).name[:9], fs=fs, s=s, dt=s / fs, t=mid / fs, p=p, u=-np.gradient(P) * fs / s, G=unit(blocks(A, s)), C=C, swing=swing)


def fixed(r):
    """One turn for the whole record?"""
    C = r["C"][np.isfinite(r["C"]).all(axis=(1, 2))]
    return np.degrees(np.arccos(np.clip((np.einsum("nij,ij->n", C, C[len(C) // 2]) - 1) / 2, -1, 1))).max() < 1


def side(v):
    return float(np.degrees(np.arctan2(v[1], v[0])))


def up(v):
    return float(np.degrees(np.arctan2(v[2], np.hypot(v[0], v[1]))))


def wrap(x):
    return (x + 180) % 360 - 180


def half(r, k, G, C):
    """Nose and side axis over the blocks k in the tag's own frame, and where the turn C says both are."""
    v, _, r2 = axis(G[k], r["u"][k])
    n = np.concatenate([np.arange(i * r["s"], (i + 1) * r["s"]) for i in k])
    y, _, _, clear = beats(r["swing"][n[r["p"][n] > 20]])
    return dict(nose=v, r2=r2, side=y, clear=clear, says_nose=unit(C[k][:, 0].mean(axis=0)), says_side=unit(C[k][:, 1].mean(axis=0)))


def dive(r, a, b, G, C):
    s = r["s"]
    k = np.arange(-(-a // s), b // s)
    k = k[np.isfinite(G[k]).all(axis=1) & np.isfinite(C[k]).all(axis=(1, 2))]
    if len(k) < 100:
        return None
    v, _, r2 = axis(G[k], r["u"][k])
    odd = ((k - k[0]) * r["dt"] // 120).astype(int) % 2 == 1
    halves = between(axis(G[k[odd]], r["u"][k[odd]])[0], axis(G[k[~odd]], r["u"][k[~odd]])[0])
    late = np.arange(len(k)) >= len(k) / 2
    return dict(tag=r["tag"], start=a / r["fs"], end=b / r["fs"], nose=v, r2=r2, halves=halves, readable=r2 >= 0.8 and halves <= 10,
                C=C[k[len(k) // 2]], first=half(r, k[~late], G, C), second=half(r, k[late], G, C))


def shift(one, two, C):
    """From one half to another, in the published frame C: what is seen and what the turn says, in degrees to the side and up."""
    flat = lambda y: float(np.degrees(np.arctan2(-y[0], y[1])) if y[1] > 0 else np.degrees(np.arctan2(y[0], -y[1])))
    return dict(seen=wrap(side(C @ two["nose"]) - side(C @ one["nose"])), says=wrap(side(C @ two["says_nose"]) - side(C @ one["says_nose"])),
                seen_up=up(C @ two["nose"]) - up(C @ one["nose"]), says_up=up(C @ two["says_nose"]) - up(C @ one["says_nose"]),
                beats=wrap(flat(C @ two["side"]) - flat(C @ one["side"])), says_beats=wrap(flat(C @ two["says_side"]) - flat(C @ one["says_side"])),
                clear=min(one["clear"], two["clear"]))


def turn(axis_, angle):
    a, K = unit(np.asarray(axis_, float)), np.zeros((3, 3))
    K[[2, 0, 1], [1, 2, 0]], K[[1, 2, 0], [2, 0, 1]] = a, -a
    angle = np.atleast_1d(angle)[:, None, None]
    return np.eye(3) + np.sin(angle) * K + (1 - np.cos(angle)) * (K @ K)


def planted(path):
    """A slide of -30 to 30 degrees, even from the start to the end of each dive, about the whale's upright or its side axis.
    Real: the readings turn and the turn C follows. False: only C turns."""
    r = record(path)
    if not fixed(r):
        return []
    rng, out = np.random.default_rng([20261224, int(r["tag"][2:4] + r["tag"][5:8]), ord(r["tag"][8])]), []
    C0 = r["C"][np.isfinite(r["C"]).all(axis=(1, 2))][0]
    for a, b in parts(r["p"], r["fs"], r["tag"]):
        x = np.clip((np.arange(len(r["t"])) * r["s"] - a) / (b - a), 0, 1) - 0.5
        for about, real in ((q, w) for q in (2, 1) for w in (True, False)):
            size = rng.uniform(-30, 30)
            S = turn(C0.T @ np.eye(3)[about], np.radians(size) * x)       # the tag's frame at each block against the still one
            C = np.einsum("nij,njk->nik", r["C"], S)
            G, now = r["G"], r
            if real:
                G, now = np.einsum("nji,nj->ni", S, G), dict(r, swing=r["swing"].copy())
                n = np.arange(a, b)
                n = n[n // r["s"] < len(S)]
                now["swing"][n] = np.einsum("nji,nj->ni", S[n // r["s"]], r["swing"][n])
            d = dive(now, a, b, G, C)
            if d and d["readable"]:
                out.append(dict(tag=r["tag"], about=about, real=real, **shift(d["first"], d["second"], d["C"])))
    return out


def study(path):
    r = record(path)
    found = [d for a, b in parts(r["p"], r["fs"], r["tag"]) if (d := dive(r, a, b, r["G"], r["C"]))]
    good, out = [d for d in found if d["readable"]], []
    if not fixed(r):
        for i, d in enumerate(good):
            out.append(dict(tag=r["tag"], where="dive", start_s=round(d["start"]), end_s=round(d["end"]), **shift(d["first"], d["second"], d["C"])))
            if i + 1 < len(good):
                e = good[i + 1]
                out.append(dict(tag=r["tag"], where="between", start_s=round(d["end"]), end_s=round(e["start"]), **shift(d["second"], e["first"], d["C"])))
    # rule 11: how far the published nose is off, block by block
    t, C, off = r["t"], r["C"], np.full(len(r["t"]), np.nan)
    if good:
        far = np.array([np.maximum(0, np.maximum(d["start"] - t, t - d["end"])) for d in good])
        near = far.argmin(axis=0)
        W = np.array([d["nose"] for d in good])
        off = np.degrees(np.arccos(np.clip(np.einsum("nij,nj->ni", C, W[near]) @ TYPICAL, -1, 1)))
        before = np.array([max([i for i, d in enumerate(good) if d["start"] <= x], default=0) for x in t])
        after = np.array([min([i for i, d in enumerate(good) if d["end"] >= x], default=len(good) - 1) for x in t])
        apart = np.degrees(np.arccos(np.clip((W[before] * W[after]).sum(axis=1), -1, 1)))
        off[(far.min(axis=0) > 0) & (apart >= 10)] = np.nan
        off[(t < good[0]["start"]) | (t > good[-1]["end"])] = np.nan
    on = next(x for x in table("deployments.csv") if x["tag"] == r["tag"])
    wear = (t >= float(on["on_whale_s"])) & (t <= float(on["off_whale_s"]))
    moved = np.zeros(len(t), bool)
    for x in table("bouts.csv"):
        if x["tag"] == r["tag"] and x["tag_position"] == "moved":
            moved |= (t >= float(x["start_s"])) & (t < float(x["end_s"]))
    hours = lambda m: float(m.sum() * r["dt"] / 3600)
    line = dict(tag=r["tag"], fixed=fixed(r), dives=len(found), readable=len(good), wear=hours(wear), known=hours(wear & np.isfinite(off)),
                **{f"off{q}": hours(wear & (off >= q)) for q in (15, 30, 90)}, new15=hours(wear & (off >= 15) & ~moved), new30=hours(wear & (off >= 30) & ~moved), worst=float(np.nanmax(off)) if good else np.nan)
    each = []
    for d in found:
        x = off[(t >= d["start"]) & (t < d["end"])]
        x = [f"{q:.0f}" for q in np.nanpercentile(x, [0, 50, 100])] if np.isfinite(x).any() else [""] * 3
        each.append((r["tag"], round(d["start"]), round(d["end"]), int(d["readable"]), *(np.round(d["nose"], 4) if d["readable"] else [""] * 3),
                     round(between(d["first"]["nose"], d["second"]["nose"])), *x))
    return out, line, each


def slope(rows, x, y, label, seed=1):
    """What is seen against what the turn says: the middle of the slopes of all pairs, each weighted by its distance in x.
    A few wild cases do not move it. 1: seen as published. 0: the tag sat still. The interval draws whole tags."""
    X, Y, g = (np.array([r[k] for r in rows]) for k in (x, y, "tag"))
    tags, rng = np.unique(g), np.random.default_rng(seed)
    i, j = np.triu_indices(len(X), 1)
    far = np.abs(X[i] - X[j]) > 1e-9
    i, j = i[far], j[far]
    each = (Y[i] - Y[j]) / (X[i] - X[j])
    order = each.argsort()
    i, j, each, wide = i[order], j[order], each[order], np.abs(X[i] - X[j])[order]

    def fit(many):
        c = np.cumsum(many[i] * many[j] * wide)
        return each[np.searchsorted(c, c[-1] / 2)]

    of = np.searchsorted(tags, g)
    draws = [fit(np.bincount(rng.integers(len(tags), size=len(tags)), minlength=len(tags))[of]) for _ in range(5000)]
    out = [fit((g != q).astype(int)) for q in tags]
    says = np.abs(X) >= 10
    print(f"  {label}: {len(X)} cases, {len(tags)} tags, slope {fit(np.ones(len(X), int)):.2f} (95% {np.percentile(draws, 2.5):.2f} to {np.percentile(draws, 97.5):.2f}), "
          f"without any one tag {min(out):.2f} to {max(out):.2f}; says 10 degrees or more: {says.sum()}, nearer to a still tag {(np.abs(Y) < np.abs(Y - X))[says].sum()}")


if __name__ == "__main__":
    files = sorted(Path(sys.argv[1]).glob("sw*prh*.mat"))
    plant = "--planted" in sys.argv
    with ProcessPoolExecutor(3) as pool:
        done = list(pool.map(planted if plant else study, files))
    if plant:
        rows = [r for part in done for r in part]
        for real, name in ((True, "real slide, the turn follows it"), (False, "no slide, only the turn moves")):
            mine = [r for r in rows if r["real"] == real and r["about"] == 2]
            print(name)
            slope(mine, "says", "seen", "nose, to the side")
            slope([r for r in rows if r["real"] == real and r["about"] == 1], "says_up", "seen_up", "nose, up or down")
            slope([r for r in mine if r["clear"] >= 1.3 and r["tag"] not in SIGN], "says_beats", "beats", "tail beats, to the side")
        sys.exit()
    rows = [r for part in done for r in part[0]]
    use = [r for r in rows if r["tag"] not in SIGN and abs(r["says"]) <= 45]
    for where in ("dive", "between"):
        mine = [r for r in use if r["where"] == where]
        print("inside dives, first half to second half" if where == "dive" else "\nacross the surface, second half to first half of the next dive")
        slope(mine, "says", "seen", "nose, to the side")
        slope(mine, "says_up", "seen_up", "nose, up or down")
        slope([r for r in mine if r["clear"] >= 1.3 and r["tag"] not in UNSTEADY], "says_beats", "beats", "tail beats, to the side")
        slope([r for r in mine if r["tag"] not in UNSTEADY], "says", "seen", "nose, to the side, without sw16_133b")
    print("\nleft out: the turn says more than 45 degrees, or one sensor axis has the wrong sign")
    for r in rows:
        if r not in use and max(abs(r["says"]), abs(r["seen"])) >= 10:
            print(f"  {r['tag']} {r['where']:7s} {r['start_s']}-{r['end_s']}: says {r['says']:+.0f}, seen {r['seen']:+.0f}, tail beats {r['beats']:+.0f}")
    print("\nhours the published nose is off, against the typical one\ntag        turn     dives readable  worn known  >=15  >=30  >=90  worst  not marked in T-1632: >=15  >=30")
    lines = [part[1] for part in done]
    for x in lines:
        print(f"{x['tag']}  {'fixed  ' if x['fixed'] else 'changes'} {x['dives']:5d} {x['readable']:8d} {x['wear']:5.1f} {x['known']:5.1f} {x['off15']:5.1f} {x['off30']:5.1f} {x['off90']:5.1f} {x['worst']:6.0f} {x['new15']:29.1f} {x['new30']:5.1f}")
    for name, m in (("fixed", [x for x in lines if x["fixed"]]), ("changes", [x for x in lines if not x["fixed"]]), ("all", lines)):
        print(f"{name}: {len(m)} files, " + ", ".join(f"{k} {sum(x[k] for x in m):.1f} h" for k in ("wear", "known", "off15", "off30", "off90", "new15", "new30")))
    each = [x for part in done for x in part[2] if x[3]]
    print(f"\nthe nose in the tag's own frame moves between the halves of a dive by 10 degrees or more in {sum(x[7] >= 10 for x in each)} of {len(each)} readable dives, by 15 or more in {sum(x[7] >= 15 for x in each)}")
    with open(HERE / "slides.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{v:.1f}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)
    with open(HERE / "nose.csv", "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(["tag start_s end_s readable forward right up halves_apart off_least off_middle off_most".split()] + [x for part in done for x in part[2]])
