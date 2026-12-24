"""Independently recount the paired-tag cases from pinned archives and check their losses."""
import argparse
import csv
import json
import math
import os
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
from statistics import median
from zipfile import ZipFile

for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np
import rdata

TAG_GROUPS = ("199a 199b 199c", "182a 182b", "186a 186b")
TAGS = " ".join(TAG_GROUPS).split()
STEP = 60_000


def starts_and_bins(directory):
    table = rdata.read_rda(directory/"mtab.Rd", constructor_dict={
        **rdata.conversion.DEFAULT_CLASS_MAP, "POSIXct": lambda values, attrs: values
    })["mtab"]
    bins, origins = defaultdict(dict), {}
    for r in table.to_dict("records"):
        tag = str(r["Tag_ID"])[-4:]
        if tag not in TAGS:
            continue
        start = round(r["Start_UTC"]*1000)
        origin = start-round(r["sfromtot"]*1000)
        origins.setdefault(tag, origin)
        assert origins[tag] == origin
        depth, stroke = float(r["depth_first"]), float(r["fl_rate"])
        bins[tag][start] = (str(r["Session"]) == "Baseline", depth, stroke, float(r["nBUZZ"]))
    starts = defaultdict(list)
    with ZipFile(directory/"buzz.zip") as file:
        records = csv.DictReader(file.read("IsojunnoMiller_2018_btab.csv").decode("utf-8").splitlines())
        for i, row in enumerate(records, 1):
            tag = row["ind"][-4:]
            if tag in TAGS:
                starts[tag].append((origins[tag]+round(float(row["sfromtot"])*1000), i))
    observed = {}
    for tag in TAGS:
        starts[tag].sort()
        first = min(bins[tag])
        counts = Counter(first + (s-first)//STEP * STEP for s, _ in starts[tag])
        observed[tag] = {}
        for stamp, (baseline, depth, stroke, count) in sorted(bins[tag].items()):
            ok = baseline and math.isfinite(depth) and depth >= 20 and math.isfinite(stroke)
            if ok and stroke >= 0 and count == counts[stamp]:
                observed[tag][stamp] = (depth, stroke)
    return starts, bins, observed


def parameters(past, valid, tag, issue, anchor):
    prefix = [(s, i) for s,i in past[tag] if s < issue]
    if len(prefix) < 5:
        return None
    marks, keys = zip(*prefix[-5:])
    gaps = np.diff(marks)/1000
    if min(gaps) <= 0 or max(gaps) > 600:
        return None
    edge = anchor+(issue-anchor)//STEP*STEP
    needed = min(anchor+(marks[0]-anchor)//STEP*STEP, edge-3*STEP)
    available = valid[tag]
    if any(b not in available for b in range(needed, edge, STEP)):
        return None
    last = edge-STEP
    run = last
    while run-STEP in available:
        run -= STEP
    age = (issue-marks[-1])/1000
    typical = float(median(gaps[:3]))
    feature = [math.log(typical), math.log1p(age), sum(s >= issue-180_000 for s, _ in prefix),
               available[last][0], available[last][0]-available[last-STEP][0],
               sum(available[last-k*STEP][1] for k in (0,1,2))/3,
               math.log1p((edge-run)//STEP)]
    return age, list(keys), float(gaps[3]), typical, feature, (run-anchor)//STEP


def enumerate_cases(starts, bins, valid, shift):
    found = {}
    for tags in TAG_GROUPS:
        for a,b in permutations(tags.split(), 2):
            visited = set()
            a0, b0 = min(bins[a]), min(bins[b])
            for end in sorted(s+STEP for s in bins[a]):
                target = end+shift*1000
                left = parameters(starts, valid, a, end, a0)
                right = parameters(starts, valid, b, target, b0)
                if left is None or right is None:
                    continue
                age_a, keys_a, gap_a, median_a, feats_a, run_a = left
                age_b, keys_b, gap_b, _, feats_b, run_b = right
                if not (30 <= age_a < 90 and 0 < age_b <= 600) or keys_b[-1] in visited:
                    continue
                visited.add(keys_b[-1])
                start = b0+(target-b0)//STEP*STEP
                if any(t not in valid[b] for t in range(start, target+90_000, STEP)):
                    continue
                keys = [i for s,i in starts[b] if target <= s < target+90_000]
                found[(a,b,keys_b[-1])] = (target, keys_a, keys_b, run_a, run_b,
                                          keys[0] if keys else None, int(bool(keys)),
                                          math.log(gap_a/median_a), feats_a+feats_b+[math.log(gap_b)])
    return found


def check_rows(rows, expected, fits):
    key = lambda r: (r["a"], r["b"], r["b_ids"][-1])
    assert len(rows) == len(expected) and {key(r) for r in rows} == expected.keys()
    buckets = defaultdict(list)
    for r in rows:
        names = ("t", "a_ids", "b_ids", "run_a", "run_b", "next_b", "y")
        candidate = expected[key(r)]
        assert tuple(r[n] for n in names) == candidate[:7]
        assert math.isclose(r["x"], candidate[7], abs_tol=1e-12)
        np.testing.assert_allclose(r["features"], candidate[8], rtol=0, atol=1e-12)
        buckets[(r["a"],r["b"],r["run_a"],r["run_b"],r["t"]//1_800_000)].append(r)
    checked = 0
    for bucket in buckets.values():
        bucket.sort(key=lambda r: [r["t"], r["a_ids"][-1], r["b_ids"][-1]])
        for i,r in enumerate(bucket):
            d = bucket[(i+len(bucket)//2) % len(bucket)] if len(bucket) >= 4 else None
            assert r["decoy_key"] == (list(key(d)) if d is not None else None)
            fit = fits[r["a"][:-1]]
            assert "error" not in fit
            normalized = [(x-m)/s for x,m,s in zip(r["features"], fit["mean"], fit["scale"])]
            C = math.fsum(w*v for w,v in zip(fit["coeff"], [1,*normalized]))
            assert math.isclose(C, r["logit"], abs_tol=1e-11)
            multiplier = lambda x: -math.log(1.5)*max(-1,min(1,x/math.log(2)))
            logits = {"c": C, "f": C+multiplier(r["x"])}
            if d is not None:
                logits["d"] = C+multiplier(d["x"])
                checked += 1
            else:
                assert r["loss_d"] is None
            for model,value in logits.items():
                z = -value if r["y"] else value
                assert math.isclose(math.log1p(math.exp(-abs(z)))+max(0,z),
                                    r["loss_"+model], abs_tol=1e-11)
    return checked


def verify(directory, out):
    starts, bins, valid = starts_and_bins(directory)
    rows = json.loads((out/"rows.json").read_text())
    common = json.loads((out/"common.json").read_text())
    fits = json.loads((out/"fits.json").read_text())
    summary = json.loads((out/"summary.json").read_text())
    all_expected = {s: enumerate_cases(starts,bins,valid,int(s)) for s in rows}
    intersection = set.intersection(*(set(e) for e in all_expected.values()))
    for name, sample in rows.items():
        params = fits[name]
        d = check_rows(sample, all_expected[name], params)
        shared = {k: all_expected[name][k] for k in intersection}
        common_d = check_rows(common[name], shared, params)
        for group, p in params.items():
            train = [v for k,v in all_expected[name].items() if k[0][:-1] != group]
            data = np.array([r[8] for r in train])
            design = np.column_stack((np.ones(len(data)),
                                      (data-np.array(p["mean"]))/np.array(p["scale"])))
            y = np.array([r[6] for r in train])
            beta = np.array(p["coeff"])
            z = design@beta
            probs = np.exp(-np.logaddexp(0,-z))
            gradient = design.T@(probs-y)+np.array([0,*beta[1:]])
            assert np.linalg.norm(gradient, np.inf) < 1e-8
        equal_group = {}
        for model in ("c","f"):
            sums = []
            for tags in TAG_GROUPS:
                losses = [r["loss_"+model] for r in sample if r["a"] in tags.split()]
                if losses:
                    sums.append(math.fsum(losses)/len(losses))
            equal_group[model] = math.fsum(sums)/len(sums)
            assert math.isclose(equal_group[model], summary["shifts"][name]["mean"][model])
        print(name, len(sample), sum(r["y"] for r in sample), d, len(shared), common_d, equal_group)
    missed = json.loads((out/"misses.json").read_text())
    assert len(missed) == sum(r["loss_f"] > r["loss_c"] for panel in rows.values() for r in panel)
    print("Verified source cases, labels, features, control assignments, model stationarity, losses and miss count.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    verify(args.input,args.output)
