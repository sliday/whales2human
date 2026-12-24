"""T-737 pulse-clock audit. Read plan.md before interpreting the counts."""
import argparse
import csv
import hashlib
import importlib.util
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DEPLOY = ROOT / "behaviour-labels" / "deployments.csv"


def verify(path, digest):
    if hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != digest:
        raise ValueError(f"Changed method input: {path.name}")


parent = ROOT / "wearer_join.py"
verify(parent, "072d1df5098d46abe1b48eb6a8aeae44e987b2f42b6b4d8d6c8641ea5e41f804")
spec = importlib.util.spec_from_file_location("wearer_join", parent)
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)
U = w.U
GUARD = U // 50  # 20 ms
DIFFERENT, SIMILAR, UNKNOWN = range(3)


def classify(x, ref):
    if x is None or ref is None:
        return UNKNOWN
    return DIFFERENT if abs(x - ref) > Fraction(1, 10) else SIMILAR


def reference(rows, onset, on):
    # rows are complete, unflagged, measured wearer calls on this tag.
    values = [r["ipi"] for r in rows if r["start"] >= on and r["end"] + GUARD <= onset]
    return w.median(values) if len(values) >= 3 else None


def prefix(r, t, k=3, ref="past"):
    if len(r["clicks"]) < k or r["clicks"][k-1] + GUARD >= t:
        return UNKNOWN
    vals = r["pulses"][:k]
    if len(vals) != k or None in vals:
        return UNKNOWN
    return classify(w.median(vals), r[ref])


def separate(r, t, own):
    for click in r["clicks"][:3]:
        i = bisect_left(own, click - w.SHARED)
        if i < len(own) and own[i] < t and own[i] <= click + w.SHARED:
            return False
    return True


def attached(iv, t, bounds):
    on, off = bounds[iv["tag"]]
    return iv["E"] - w.HORIZON >= on and t < off


def window(c, t, inclusive=False):
    starts, rows = c["starts"], c["others"]
    end = bisect_right(starts, t) if inclusive else bisect_left(starts, t)
    return rows[bisect_right(starts, t - U):end]


def features(c, t, replay):
    rows = window(c, t, replay)
    base = w.covariates(t, c["lists"])[1:]
    if replay:
        kinds = {r["old"] for r in rows}
        return tuple(int(i in kinds) for i in range(3)) + base
    kinds = [prefix(r, t) for r in rows]
    ages = [(t-r["clicks"][2])/U for r, z in zip(rows, kinds) if z != UNKNOWN]
    # First 7 cols also give the descriptive three-class model.
    return (tuple(int(i in kinds) for i in range(3)) + base
            + (int(bool(rows)), int(bool(ages)), max(ages, default=0)))


def load(data):
    verify(DEPLOY, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    with DEPLOY.open(encoding="utf-8", newline="") as f:
        bounds = {"sw"+r["tag"][-4:]: (int(r["on_whale_s"])*U, int(r["off_whale_s"])*U)
                  for r in csv.DictReader(f)}
    rows = w.load(data, w.manifest())
    dates = w.tag_dates(rows)
    if None in dates.values() or any(r["date"] and r["date"] != dates[r["tag"]] for r in rows):
        raise ValueError("Unresolved tag date")
    flags = w.flag_duplicates(rows, dates)
    ivs, why, ctx, censored = w.build(rows, dates, flags)
    print("T-737 exclusions and intervals", dict(why), "censored by flag", censored)
    with (data / w.S19A).open(encoding="utf-8-sig", newline="") as f:
        for row, raw in zip(rows, csv.DictReader(f), strict=True):
            row["pulses"] = [w.row_ipi([raw[f"IPI{k}"]]) for k in (1, 2, 3)]
    for tag, c in ctx.items():
        group = c["group"]
        c["lists"] = w.tag_lists(group, flags)
        full = w.wearer_ipi_ref(group, flags)
        wear = [r for r in group if r["focal"] == 1]
        c["own"] = sorted(x for r in wear for x in r["clicks"])
        history = [r for r in wear if r["complete"] and r["line"] not in flags
                   and r["ipi"] is not None]
        c["others"] = sorted((r for r in group if r["focal"] == 0), key=lambda r: r["start"])
        c["starts"] = [r["start"] for r in c["others"]]
        for r in c["others"]:
            r["old"] = classify(r["ipi"], full)
            r["past"] = reference(history, r["start"], bounds[tag][0])
            r["uncut"] = reference(history, r["start"], 0)
    return ivs, w.risk_sets(ivs), ctx, bounds, len(flags)


def design(ivs, sets, ctx, bounds, replay):
    # Keep the event first in every block, including ties at elapsed e.
    blocks = []
    for i, risk, e in sets:
        case = ivs[i]
        if not replay and not attached(case, case["E"]+e, bounds):
            continue
        c = ctx[case["tag"]]
        members = [i] + [j for j in risk if j != i]
        X = [features(c, ivs[j]["E"]+e, replay) for j in members
             if replay or attached(ivs[j], ivs[j]["E"]+e, bounds)]
        blocks.append((case["date"], np.array(X, dtype=float)))
    return blocks


def fit(blocks, cols, omit=None):
    # Breslow risk sets. Center within sets for stable softmax weights.
    train = [x for day, x in blocks if day != omit]
    x = np.concatenate(train)[:, cols].copy(order="C")
    sizes = np.array([len(a) for a in train])
    first = sizes.cumsum() - sizes
    group = np.repeat(np.arange(len(sizes)), sizes)
    b = np.zeros(x.shape[1])
    for _ in range(100):
        eta = x @ b
        p = np.exp(eta - np.maximum.reduceat(eta, first)[group])
        p /= np.add.reduceat(p, first)[group]
        px = p[:, None] * x
        means = np.add.reduceat(px, first, axis=0)
        g = (x[first] - means).sum(axis=0) - b
        info = x.T @ px - means.T @ means + np.eye(len(b))
        step = np.linalg.solve(info, g)
        b += step
        if np.max(np.abs(step)) < 1.e-9:
            return b
    raise ArithmeticError("No convergence")


def score(x, cols, b):
    eta = x[:, cols] @ b
    return eta[0] - np.logaddexp.reduce(eta)


def summarize(blocks):
    timing = (3, 4, 5, 6, 7, 8, 9)
    pulse = (0,) + timing
    joint = tuple(range(7))
    print("clocked sets", len(blocks), "members", sum(len(x) for _, x in blocks))
    print("timely dissimilar, similar, unresolved, any, usable",
          np.sum([x[0, [0, 1, 2, 7, 8]] for _, x in blocks], axis=0).astype(int))
    print("HR vs base + other classes %.6f, HR beyond timing %.6f" %
          (np.exp(fit(blocks, joint)[0]), np.exp(fit(blocks, pulse)[0])))
    print("date  events  held-out nats/start  training HR")
    total = 0.0
    by_day = {}
    for day in sorted({day for day, _ in blocks}):
        a, b = fit(blocks, timing, day), fit(blocks, pulse, day)
        gains = [score(x, pulse, b)-score(x, timing, a) for d, x in blocks if d == day]
        total += sum(gains)
        by_day[day] = (sum(gains), len(gains), np.exp(b[0]))
        print(day, len(gains), "%+.8f %.6f" % (np.mean(gains), np.exp(b[0])))
    most = max(by_day, key=lambda d: abs(by_day[d][0]))
    s, n, _ = by_day[most]
    print("pooled %+.8f, excluding largest absolute sum %s %+.8f" %
          (total/len(blocks), most, (total-s)/(len(blocks)-n)))


def census(ivs, sets, ctx, bounds):
    # Count starts, not pairs. Every witness must be the same published onset.
    days = defaultdict(Counter)
    examples = {}
    for i, _, e in sets:
        v = ivs[i]
        t, tag = v["E"] + e, v["tag"]
        c = ctx[tag]
        z = days[v["date"]]
        z["events"] += 1
        old = [r for r in window(c, t, True) if r["old"] == DIFFERENT]
        if not old:
            continue
        z["old"] += 1
        z["upper"] += any(len(r["clicks"]) >= 3 and r["clicks"][2] < t for r in old)
        z["uncut"] += any(prefix(r, t, 3, "uncut") == DIFFERENT for r in old)
        if not attached(v, t, bounds):
            continue
        z["attached"] += 1
        prior = [r for r in old if r["start"] < t]
        z["earlier"] += bool(prior)
        past = [r for r in prior if r["past"] is not None]
        z["ref"] += bool(past)
        z["full_past"] += any(classify(r["ipi"], r["past"]) == DIFFERENT for r in past)
        timely = [r for r in past if len(r["clicks"]) >= 3 and r["clicks"][2]+GUARD < t]
        z["early3"] += bool(timely)
        z["valid3"] += any(prefix(r, t) != UNKNOWN for r in timely)
        for k in (1, 2, 3):
            z[f"k{k}"] += any(prefix(r, t, k) == DIFFERENT for r in past)
        kept = [r for r in past if prefix(r, t) == DIFFERENT]
        z["clean"] += any(separate(r, t, c["own"]) for r in kept)
        z["noskip"] += bool(kept) and tag not in ("sw078c", "sw091a")
        label = "retained" if kept else "too early" if past and not timely else "other loss"
        r = (kept or past or prior or old)[0]
        clicks = r["clicks"]
        examples.setdefault(label, (tag, r["line"], v["target"], round((t-r["start"])/U, 6),
                                    round((clicks[2]-r["start"])/U, 6) if len(clicks)>=3 else None))
    keys = "events old upper attached earlier ref full_past early3 valid3 k1 k2 k3 clean noskip uncut".split()
    total = sum(days.values(), Counter())
    print("date", *keys)
    for day, z in sorted(days.items()) + [("ALL", total)]:
        print(day, *(z[k] for k in keys))
    print("leave one date out fractions",
          [(d, total["k3"]-z["k3"], total["old"]-z["old"]) for d, z in sorted(days.items())])
    print("example tag, cue, target, lag and click-three delay in seconds", examples)


def analyze(data):
    ivs, sets, ctx, bounds, flags = load(data)
    old = design(ivs, sets, ctx, bounds, True)
    hr = np.exp(fit(old, tuple(range(7)))[0])
    gate = (flags, len(ivs), len(old), sum(int(any(x[0, :3])) for _, x in old),
            sum(int(x[0, 0]) for _, x in old), round(float(hr), 3))
    print("replay", gate, flush=True)
    if gate != (457, 1002, 959, 262, 159, 2.119):
        raise ValueError("T-737 replay differs, stop before the audit")
    census(ivs, sets, ctx, bounds)
    summarize(design(ivs, sets, ctx, bounds, False))


def test():
    f = Fraction
    r = dict(start=100*U, clicks=[100*U, 100*U+U//10, 100*U+U//5],
             pulses=[f("3.2")]*3, past=f(3), old=DIFFERENT)
    boundary = r["clicks"][2] + GUARD
    assert prefix(r, boundary) == UNKNOWN
    assert prefix(r, boundary+1) == DIFFERENT
    assert classify(f("3.1"), f(3)) == SIMILAR
    assert prefix(dict(r, pulses=[None, f(4), f(4)]), boundary+1) == UNKNOWN
    history = [dict(start=i*U, end=(i+1)*U, ipi=f(3)) for i in range(3)]
    assert reference(history, 3*U+GUARD, 0) == 3
    assert reference(history, 3*U+GUARD-1, 0) is None
    assert reference(history + [dict(start=102*U, end=103*U, ipi=f(1))], 100*U, 0) == 3
    assert not separate(r, boundary+1, [r["clicks"][0]+w.SHARED])
    c = dict(starts=[100*U], others=[r], lists=dict(ons=[100*U], cue=[100*U], ends=[], own=[]))
    assert not window(c, 100*U) and not window(c, 101*U)
    x = features(c, boundary+1, False)
    r["pulses"].append(f(1))
    r["clicks"].append(102*U)
    r["old"] = SIMILAR
    # Start a complete wearer row exactly at t and reconstruct the histories.
    target = w.make_row(42, "a", 3, ["0.1", "0.1"], boundary+1, 1, ipi=f("3.3"))
    r.update(focal=0, complete=True, end=102*U, line=41)
    c["lists"] = w.tag_lists([r, target], set())
    assert reference(history+[target], r["start"], 0) == 3
    assert x == features(c, boundary+1, False)
    ivs = [dict(E=100*U, L=U, tag="a", date="d", event=e) for e in (True, False)]
    sets = w.risk_sets(ivs)
    assert sets == [(0, [0, 1], U)]
    assert attached(ivs[0], 101*U, {"a": (40*U, 101*U+1)})
    assert not attached(ivs[0], 101*U, {"a": (40*U, 101*U)})
    assert not attached(ivs[0], 101*U, {"a": (40*U+1, 102*U)})
    # Dropping one control at its release time must leave the event in the risk set.
    ivs[1]["E"] += U
    blocks = design(ivs, sets, {"a": c}, {"a": (0, 102*U)}, False)
    assert len(blocks) == 1 and len(blocks[0][1]) == 1
    print("boundary tests passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, nargs="?")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    if args.test:
        test()
    elif args.data:
        analyze(args.data)
    else:
        parser.error("provide the input directory or --test")
