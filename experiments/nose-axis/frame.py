"""One turn from tag to whale for as long as the tag stays where it is, in place of the published one. Rules 12 to 16, 19 and 20 of plan.md.

frame.py S06             works the turns out again: writes stays.csv and prints the checks
In another program:      from frame import put_right;  d = put_right(loadmat(file), "sw16_133a")
                         d then holds a new pitch and head where the published ones are bad: in the 10 files whose turn
                         drifts during dives and in stays off by 20 degrees or more. every=True takes all stays.
                         Between two stays the published values remain. Roll, Aw and Mw stay as published: the repair of
                         the whole turn failed its checks. head of 106b, 114b and 119b is left alone, it needs the
                         compass repair of T-1613 first. There is no repair for 115b, leave it out: it says so on stderr.
                         Never put this pitch or head together with the published roll: the three no longer describe one
                         body, and a turn worked out from them is wrong (mix.py). Take A and M for that, or whole=True.
Needs NumPy and SciPy. About half a minute.
"""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "compass-repair")]
from axis import SIGN, beats, between, parts, table  # noqa: E402
from repair import angles  # noqa: E402  the formulas behind the published angles, T-1613
from slide import TYPICAL, UNSTEADY, dive, record, unit  # noqa: E402

COLUMNS = "tag from_s to_s dives drifts off forward_x forward_y forward_z right_x right_y right_z up_x up_y up_z".split()


def stays(good):
    """Readable dives in order, cut where the nose has moved on the tag by 10 degrees or more."""
    out = []
    for d in good:
        if out and between(unit(sum(x["nose"] for x in out[-1])), d["nose"]) < 10:
            out[-1].append(d)
        else:
            out.append([d])
    return out


def drifts(r, good):
    """Does the published turn move by 5 degrees or more within a dive?"""
    for x in good:
        C = r["C"][(r["t"] >= x["start"]) & (r["t"] < x["end"])]
        C = C[np.isfinite(C).all(axis=(1, 2))]
        if np.degrees(np.arccos(np.clip((np.einsum("nij,ij->n", C, C[0]) - 1) / 2, -1, 1))).max() >= 5:
            return True
    return False


def whale(nose, up):
    """The three axes of the whale in the tag's own frame: the rows of the turn. Axes are forward, right, up."""
    z = unit(up - (up @ nose) * nose)
    x = TYPICAL[0] * nose - TYPICAL[2] * z
    z = unit(z - (z @ x) * x)
    return np.stack([x, np.cross(z, x), z])


def turns(r, good):
    on = next(x for x in table("deployments.csv") if x["tag"] == r["tag"])
    first, last = float(on["on_whale_s"]), float(on["off_whale_s"])
    depth = np.array([r["p"][i * r["s"]:(i + 1) * r["s"]].mean() for i in range(len(r["t"]))])
    calm = (depth < 3) & (np.abs(r["u"]) < 0.15) & np.isfinite(r["G"]).all(axis=1) & (r["t"] >= first) & (r["t"] <= last)
    groups, out = stays(good), []
    for i, g in enumerate(groups):
        a, b = first if i == 0 else g[0]["start"], last if i == len(groups) - 1 else g[-1]["end"]
        k = calm & (r["t"] >= a - 180) & (r["t"] <= b + 180)
        if k.sum() >= 12:
            out.append((a, b, len(g), whale(unit(sum(x["nose"] for x in g)), unit(np.median(r["G"][k], axis=0)))))
    return out


def read(tag, every=True):
    with open(HERE / "stays.csv", newline="") as f:
        return [(float(r["from_s"]), float(r["to_s"]), np.array([float(r[c]) for c in COLUMNS[6:]]).reshape(3, 3)) for r in csv.DictReader(f)
                if r["tag"] == tag and (every or r["drifts"] == "1" or float(r["off"]) >= 20)]


def put_right(d, tag, table_=None, whole=False, every=False):
    """A copy of a loaded S06 record with pitch and head from the turns of stays.csv, not to be used beside the published roll.
    whole=True changes roll, Aw and Mw too. As a repair of the roll it failed its checks, but its fields belong together."""
    d, t = dict(d), np.arange(len(d["A"])) / float(np.asarray(d["fs"]).item())
    for k in ("Aw", "Mw", "pitch", "roll", "head"):
        d[k] = np.array(d[k], float)
    if table_ is None and not read(tag):
        print(f"{tag} has no repair, its angles stay as published: leave it out", file=sys.stderr)
    for a, b, C in read(tag, every) if table_ is None else table_:
        k = (t >= a) & (t < b)
        Aw, Mw = d["A"][k] @ C.T, d["M"][k] @ C.T
        for name, x in zip(("pitch", "roll", "head"), angles(Aw, Mw)):
            if whole or name == "pitch" or name == "head" and tag not in SIGN:
                d[name][k] = x.reshape(d[name][k].shape)
        if whole:
            d["Aw"][k], d["Mw"][k] = Aw, Mw
    return d


def study(path):
    r = record(path)
    good = [x for a, b in parts(r["p"], r["fs"], r["tag"]) if (x := dive(r, a, b, r["G"], r["C"])) and x["readable"]]
    mine, out = turns(r, good), []
    d = loadmat(path, variable_names=["A", "M", "Aw", "Mw", "pitch", "roll", "head", "fs"])
    new = put_right(d, r["tag"], [(a, b, C) for a, b, _, C in mine], whole=True)
    for x in good:
        C = next((C for a, b, _, C in mine if a <= x["start"] and x["end"] <= b), None)
        if C is None:
            continue
        a, b = round(x["start"] * r["fs"]), round(x["end"] * r["fs"])
        deep = np.arange(a, b)[r["p"][a:b] > 20]
        y, _, _, clear = beats(r["swing"][deep])
        miss = lambda T: abs(np.degrees(np.arccos(np.clip(abs(y @ T[1]), 0, 1))))
        lean = lambda D: float(np.degrees(np.arctan2(np.nanmedian(np.sin(D["roll"].ravel()[deep])), np.nanmedian(np.cos(D["roll"].ravel()[deep])))))
        apart = float(np.degrees(np.arccos(np.clip((np.trace(C @ x["C"].T) - 1) / 2, -1, 1))))
        out.append(dict(tag=r["tag"], start=round(x["start"]), apart=apart, nose=between(x["C"] @ x["nose"], TYPICAL), clear=clear, beats_old=miss(x["C"]), beats_new=miss(C), roll_old=lean(d), roll_new=lean(new)))
    # how much of the ascent stays unexplained by the slope of a given nose, and of the published one
    seen = np.einsum("nij,nj->ni", r["C"], r["G"]) @ TYPICAL

    def score(x, nose, late=None):
        k = np.arange(np.ceil(x["start"] / r["dt"]), x["end"] // r["dt"]).astype(int)
        k = k[np.isfinite(seen[k]) & np.isfinite(r["G"][k]).all(axis=1)]
        k = k if late is None else k[(np.arange(len(k)) >= len(k) / 2) == late]
        rest = [1 - np.corrcoef(s, r["u"][k])[0, 1] ** 2 for s in (seen[k], r["G"][k] @ nose)]
        far = np.degrees(np.arccos(np.clip(np.einsum("nij,j->ni", r["C"][k], nose) @ TYPICAL, -1, 1)))
        return dict(tag=r["tag"], start=round(x["start"]), apart=float(np.median(far)), old=rest[0], new=rest[1])

    mean = lambda g: unit(sum(y["nose"] for y in g))
    # rule 16: the nose of the other dives of a stay
    pitch = [dict(score(x, mean([y for y in g if y is not x])), rule=16) for g in stays(good) if len(g) > 1 for x in g]
    # rules 19 and 20, after review: the stays cut without the scored dive
    for i, x in enumerate(good):
        before = [g for g in stays(good[:i] + good[i + 1:]) if g[0]["start"] < x["start"]]
        inside = bool(before) and before[-1][-1]["start"] > x["start"]
        if before:
            pitch.append(dict(score(x, mean(before[-1])), rule=19, inside=inside))
        if not inside:
            pitch += [dict(score(x, x[one]["nose"], late), rule=20) for one, late in (("first", True), ("second", False))]
    # what changes in the angles where the published nose is off by 15 degrees or more
    t = np.arange(len(d["A"])) / r["fs"]
    inside = np.zeros(len(t), bool)
    for a, b, *_ in mine:
        inside |= (t >= a) & (t < b)
    nose = unit(d["Aw"].astype(float))[:, 0]
    k = inside & np.isfinite(nose) & np.isfinite(new["pitch"].ravel())
    away = {n: np.abs((np.degrees(new[n].ravel()[k] - np.asarray(d[n], float).ravel()[k]) + 180) % 360 - 180)[::10] for n in ("pitch", "roll", "head")}
    old = np.einsum("nij,kj->nki", r["C"], np.stack([C[0] for *_, C in mine])) if mine else np.zeros((len(r["t"]), 0, 3))
    block = np.minimum((t[k] * r["fs"] // r["s"]).astype(int), len(r["t"]) - 1)
    which = np.searchsorted([b for _, b, *_ in mine], t[k], side="right").clip(0, max(0, len(mine) - 1))
    off = np.degrees(np.arccos(np.clip(old[block, which, 0], -1, 1)))[::10] if mine else np.zeros(0)
    off_ = [np.median([between(x["C"][0], C[0]) for x in good if a <= x["start"] and x["end"] <= b]) for a, b, _, C in mine]
    return [(r["tag"], round(a), round(b), n, int(drifts(r, good)), round(float(o)), *C.ravel()) for (a, b, n, C), o in zip(mine, off_)], out, away, off, pitch


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    with ProcessPoolExecutor(3) as pool:
        done = list(pool.map(study, sorted(Path(sys.argv[1]).glob("sw*prh*.mat"))))
    lines = [x for part in done for x in part[0]]
    with open(HERE / "stays.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(COLUMNS)
        w.writerows([*x[:6], *(f"{v:.5f}" for v in x[6:])] for x in lines)
    rows = [x for part in done for x in part[1]]
    print(f"{len(lines)} stays of {len({x[0] for x in lines})} tags, {len(rows)} readable dives in them")
    calm = [x["apart"] for x in rows if x["nose"] < 5]
    print(f"where the published nose is within 5 degrees of the typical one ({len(calm)} dives) the whole turn differs by {np.median(calm):.0f} degrees in the middle, 90% below {np.percentile(calm, 90):.0f}")
    wide = [x for x in rows if x["apart"] >= 10]
    use = [x for x in wide if x["clear"] >= 1.3 and x["tag"] not in SIGN + UNSTEADY]
    print(f"dives where the two turns differ by 10 degrees or more: {len(wide)} of {len({x['tag'] for x in wide})} tags")
    for name, some, a, b in (("side axis by the tail beats", use, "beats_old", "beats_new"), ("middle roll of the dive", wide, "roll_old", "roll_new")):
        old, new = (np.array([abs(x[c]) for x in some]) for c in (a, b))
        print(f"  {name}: {len(some)} dives of {len({x['tag'] for x in some})} tags, misses by {np.median(old):.0f} degrees as published and {np.median(new):.0f} with the new turn, new nearer in {(new < old).sum()} ({np.mean(new < old):.0%})")
    held = [x for part in done for x in part[4]]
    of = lambda rule, **k: [x for x in held if x["rule"] == rule and all(x[q] == v for q, v in k.items())]
    print("the speed of ascent left unexplained by the slope of the nose")
    for title, sets, what in (("rule 16, the nose taken from the other dives of the stay", [("", of(16))], "dives"),
                              ("rule 19, the stays cut without the scored dive, the nose of the stay before it",
                               [("inside the stay, ", of(19, inside=True)), ("at its end, ", of(19, inside=False)), ("both, ", of(19))], "dives"),
                              ("rule 20, dives at the end of a stay or first of a tag, the nose of one half in the other half", [("", of(20))], "halves")):
        print("  " + title)
        for name, mine in sets:
            for far, some in (("noses 10 degrees or more apart", [x for x in mine if x["apart"] >= 10]), ("nearer", [x for x in mine if x["apart"] < 10])):
                old, new = (np.array([x[c] for x in some]) for c in ("old", "new"))
                print(f"    {name}{far}: {len(some)} {what} of {len({x['tag'] for x in some})} tags, {np.median(old):.1%} as published and {np.median(new):.1%} with the new nose, new better in {(new < old).sum()} ({np.mean(new < old):.0%})")
    print("  rule 16, worst as published: " + ", ".join(f"{x['tag']} {x['start']} {x['old']:.0%} against {x['new']:.0%}" for x in sorted(of(16), key=lambda x: -x["old"])[:6]))
    off = np.concatenate([part[3] for part in done])
    for q in (0, 15, 30):
        far = off >= q
        print(f"published first axis {q} degrees or more from the new one, {far.mean():.0%} of the time: " + ", ".join(
            f"{n} differs by {np.median(x[far]):.0f} (10% by {np.percentile(x[far], 90):.0f} or more)" for n in ("pitch", "roll", "head") for x in [np.concatenate([part[2][n] for part in done])]))
    print("\ntag        start_s  turns apart  nose off | beats old new (clear) | middle roll old new")
    for x in wide:
        print(f"{x['tag']} {x['start']:8d} {x['apart']:8.0f} {x['nose']:10.0f}  | {x['beats_old']:5.0f} {x['beats_new']:4.0f} ({x['clear']:.1f})     | {x['roll_old']:+5.0f} {x['roll_new']:+5.0f}")
