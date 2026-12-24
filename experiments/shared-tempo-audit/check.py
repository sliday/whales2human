"""Second construction from S01 and direct fits with T-269. Same analyst."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
from hashlib import sha256
import math
from pathlib import Path
import runpy
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "tempo_following.py"
if sha256(OLD.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != (
        "14c67b76b932236cb66c05711c74a822c4cc28f0e4758d4a2ab43e21dc50efd5"):
    raise ValueError("Check tempo_following.py against 7dccee4c6")
t269 = runpy.run_path(str(OLD))
fast = runpy.run_path(str(HERE / "run.py"))


def reconstruct(path, i, common, a, b):
    rng = [np.random.default_rng([20261224, i, j]) for j in range(4)]
    recs = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as file:
        for row, item in enumerate(csv.DictReader(file), 2):
            rec = item["REC"]
            if rec[:6] in t269["DEV"]:
                recs[rec].append(dict(rec=rec, row=row, role=item["Whale"],
                                      start=float(item["TsTo"]), tag=rec[:6], n=5))
    keys = set()
    for rec in sorted(recs):
        seq = recs[rec]
        seq.sort(key=lambda c: (c["start"], c["row"]))
        offset = rng[0].uniform(0, 30)
        for c in seq:
            block = math.floor((c["start"] - seq[0]["start"] + offset)/30)
            c["key"] = (rec, block) if common else (rec, block, c["role"])
            keys.add(c["key"])
    signs = {k: 2*rng[1 if common else 2].integers(2)-1 for k in sorted(keys)}
    width = math.sqrt(3) * .22
    for rec in sorted(recs):
        for j, c in enumerate(recs[rec]):
            t = c["start"]
            older = [x for x in recs[rec][:j] if x["role"] != c["role"]
                     and t-10 <= x["end"] < t]
            c["noise"] = rng[3].uniform(-width, width)
            c["sign"] = signs[c["key"]]
            gap = .16 * math.exp(a*c["sign"] + c["noise"] +
                                b*(older[-1]["noise"] if older else 0))
            c.update(gaps=[gap]*4, dur=4*gap, end=t+4*gap)
    return recs


def check(path, schedule, i, design, complete, pairs_only=False):
    name, common, a, b, variants = design
    recs = reconstruct(path, i, common, a, b)
    by_row = {c["row"]: c for calls in recs.values() for c in calls}
    counts = Counter()
    cases = t269["collect"](recs, t269["DEV"], lambda tag: None, counts)
    u, shared, separate = schedule.random_inputs(i)
    state = shared if common else separate
    z, end = schedule.simulate(u, state, a, b)
    data = schedule.pairs(z, end, state)

    for variant in variants:
        use = []
        for original in cases:
            if variant == "omit061b" and original["tag"] == "sw061b":
                continue
            c = dict(original, base=original["base"][:])
            t = by_row[c["row"]]["start"]
            if variant == "oracle":
                c["base"].append(by_row[c["reply_row"]]["sign"])
            if variant == "history":
                pool = [t269["tempo"](x) for x in recs[c["rec"]]
                        if t-30 <= x["start"] < t and x["end"] <= t]
                c["base"].append(np.mean(pool) if pool else math.log(.16))
            use.append(c)
        table, day, groups, base, cue, y = fast["matrices"](schedule, data, variant)
        np.testing.assert_array_equal(schedule.ids[table[:, :2].astype(int)],
                                      [[r["row"], r["reply_row"]] for r in use])
        np.testing.assert_allclose(np.column_stack([base, cue, y]),
                                   [r["base"] + [r["f"], r["y"]] for r in use],
                                   rtol=0, atol=1e-8)
        folds = t269["folds"](dict.fromkeys(t269["DEV"], use))
        fit = fast["Fits"](base, cue, y, day)
        coefficient = t269["coefficient"](use)
        assert fit.positive == (coefficient > 0)

        def direct(order):
            return np.array([b0 - b1 for b0, b1, _, _ in
                             t269["lodo"](folds, order).values()])

        obs = direct(None)
        gains = fit.gains(cue)[0]
        np.testing.assert_allclose(obs, gains, rtol=0, atol=1e-8)
        if pairs_only:
            assert variant == "published"
            return len(use), float(np.max(np.abs(obs-gains)))
        if name == "shared" and variant == "published":
            print(i, "shared", dict(sorted(counts.items())),
                  f"coefficient {coefficient:.6f} gain {obs.mean():.9f}")
        count = 1000 if complete and variant == "published" else 3
        ranks = []
        for turn, keys in [(False, day), (True, groups)]:
            indices = fast["orders"](i, keys, turn)[:count]
            for group in dict.fromkeys(keys):
                ix = np.array([k for k, label in enumerate(keys) if label == group])
                np.testing.assert_array_equal(np.sort(indices[:, ix], axis=1),
                                              np.broadcast_to(ix, (count, len(ix))))
                if turn and len(ix) > 1:
                    pos = np.searchsorted(ix, indices[:, ix])
                    assert np.all(np.diff(pos, axis=1) % len(ix) == 1)
            slow = np.array([direct(v) for v in indices])
            quick = fit.gains(cue[indices])
            np.testing.assert_allclose(slow, quick, rtol=0, atol=1e-8)
            ranks.append(int((slow.mean(1) >= obs.mean()).sum()))
        if count == 1000:
            res = fast["score"](schedule, data, i, variant, full=True)
            assert ranks == [res["shuffle"], res["rotate"]]
        print(i, name, variant, "pairs", len(use), "checked draws per control",
              count, "exceedances", *ranks, flush=True)


def primary(item):
    path, i = item
    schedule = fast["Schedule"](path)
    return [check(path, schedule, i, design, False, pairs_only=True)
            for design in fast["DESIGNS"][:2]]


if __name__ == "__main__":
    path = Path(sys.argv[1])
    schedule = fast["Schedule"](path)
    if sys.argv[2:] == ["--all-pairs"]:
        # Additional post-score verification of the two primary designs.
        with ProcessPoolExecutor(max_workers=3) as pool:
            results = list(pool.map(primary, ((path, i) for i in range(1000)), chunksize=4))
        for name, rows in zip(("private", "shared"), zip(*results)):
            sizes, errors = zip(*rows)
            print(name, len(rows), "studies", sum(sizes), "pairs checked",
                  "largest absolute date gain difference", f"{max(errors):.3g}")
        sys.exit(0)
    for design in fast["DESIGNS"]:
        check(path, schedule, 0, design, design[0] == "both")
    if len(sys.argv) > 2:
        check(path, schedule, int(sys.argv[2]), fast["DESIGNS"][1], True)
