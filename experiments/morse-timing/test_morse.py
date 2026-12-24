"""Reproduce the two fixed Morse readings. Only aggregate outputs."""
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
import argparse
import csv
import json
import random
import statistics

FILES = {"S19A": ("retagged.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856", 40),
         "S01": ("sperm-whale-dialogues.csv", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2", 28)}
TAGS = "106a 114b 119b 061b 078a 085a 090b 091b 097a 100b 103a 115b 133a 134a".split()
CODES = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
                 (".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. "
                  "--.- .-. ... - ..- ...- .-- -..- -.-- --.. "
                  "----- .---- ..--- ...-- ....- ..... -.... --... ---.. ----.").split(), strict=True))
MODELS = ("onset", "gap")
DRAW = 1999


def micro(x):
    return int((Decimal(x) * 1000000).quantize(1, rounding=ROUND_HALF_UP))


def load_runs(folder, source):
    name, expected, limit = FILES[source]
    path = folder / name
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"{name}: wrong version or line endings")
    groups, flow = defaultdict(list), Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            flow["input"] += 1
            if row["REC"][2:6] not in TAGS:
                flow["other_view"] += 1
                continue
            n = int(row["nClicks"])
            duration = micro(row["Duration"])
            g = tuple(micro(row[f"ICI{k}"] or "0") for k in range(1, min(n, limit+1)))
            if (n < 1 or n > limit+1 or duration < 0 or any(v <= 0 for v in g)
                    or abs(sum(g)-duration) > 2000):
                g = None
            groups[row["REC"], int(row["Whale"])].append((micro(row["TsTo"]), i, duration, g))
    runs = []
    for (rec, role), rows in sorted(groups.items()):
        rows.sort()
        seq = []
        flow["last_start_only"] += 1
        for (t, _, d, g), other in zip(rows, rows[1:]):
            pause = other[0]-t-d
            if g is not None and 0 < pause <= 10000000:
                seq.append((g, pause))
                continue
            flow["bad_coda" if g is None else "bad_pause"] += 1
            if len(seq) >= 3:
                runs.append((rec, seq))
            else:
                flow["short_run"] += len(seq)
            seq = []
        if len(seq) >= 3:
            runs.append((rec, seq))
        else:
            flow["short_run"] += len(seq)
    flow["in_runs"] = sum(len(seq) for _, seq in runs)
    if sum(flow.values()) != 2 * flow["input"]:
        raise ArithmeticError("row accounting")
    return runs, dict(flow)


@lru_cache(None)
def patterns(model, length, with_pause):
    # Every multiplier divides 840. Work with integers for all comparisons.
    out = []
    for symbol, code in CODES.items():
        marks = tuple(1 if x == "." else 3 for x in code)
        mask = int("." in code) + 2 * int("-" in code)
        if model == "onset":
            inside, last = tuple(x+1 for x in marks[:-1]), marks[-1]
        else:
            inside, last = marks, 0
        if len(inside) != length:
            continue
        for boundary in ((3, 7) if with_pause else (None,)):
            k = inside + ((last + boundary,) if with_pause else ())
            out.append((symbol, mask, tuple(840//x for x in k)))
    return out


@lru_cache(None)
def internal(model, gaps, with_pause, tol):
    # For each observed x and expected multiplier k, u lies between
    # (x/k)/(1+tol) and (x/k)/(1-tol). Common scale 840*(100+tol)*(100-tol)/100.
    options = []
    for symbol, mask, scales in patterns(model, len(gaps), with_pause):
        vals = tuple(x*y for x,y in zip(gaps, scales))
        lo = max(vals, default=0)*(100-tol)
        hi = min(vals, default=10**30)*(100+tol)
        if lo <= hi:
            options.append((lo, hi, mask, symbol, scales[-1] if with_pause else 0))
    return options


@lru_cache(None)
def fits(model, gaps, pause, tol):
    out = []
    for low, high, mask, symbol, scale in internal(model, gaps, pause is not None, tol):
        if pause is not None:
            low = max(low, pause*scale*(100-tol))
            high = min(high, pause*scale*(100+tol))
        if low <= high:
            out.append((low, high, mask, symbol))
    return tuple(out)


def decode(a, b, c, sos=False):
    for x, y, z in product(a,b,c):
        if x[2] | y[2] | z[2] != 3:
            continue
        if sos and (x[3], y[3], z[3]) != ("S","O","S"):
            continue
        if max(x[0], y[0], z[0]) <= min(x[1], y[1], z[1]):
            return True
    return False


def assess(runs, mode, tol=20, with_pause=True):
    counts = Counter(windows=0, lengths=0, individually=0, fits=0, sos=0, disjoint=0, disjoint_hits=0)
    bydate = defaultdict(lambda: [0,0])
    for rec, seq in runs:
        opts = [fits(mode, g, p if with_pause else None, tol) for g,p in seq]
        for j in range(len(seq)-2):
            trio = opts[j:j+3]
            ok = decode(*trio)
            counts["windows"] += 1
            counts["lengths"] += all(bool(patterns(mode, len(x[0]), with_pause)) for x in seq[j:j+3])
            counts["individually"] += all(trio)
            counts["fits"] += ok
            counts["sos"] += ok and decode(*trio, sos=True)
            counts["disjoint"] += (j % 3 == 0)
            counts["disjoint_hits"] += (j % 3 == 0 and ok)
            day = bydate[rec[2:6]]
            day[0] += 1
            day[1] += ok
    counts["dates"] = len(bydate)
    counts["dates_with_hit"] = sum(b>0 for _,b in bydate.values())
    counts["by_tag"] = dict(bydate)
    return dict(counts)


def shuffle(runs, obs):
    rng = random.Random(20261223)
    by_model = {m:[] for m in MODELS}
    bodies = [(list(g), p) for _, seq in runs for g,p in [tuple(zip(*seq))]]
    for _ in range(DRAW):
        total = [0,0]
        for gaps, pauses in bodies:
            mix = gaps.copy()
            rng.shuffle(mix)
            for i, m in enumerate(MODELS):
                a = b = ()
                for g,p in zip(mix, pauses):
                    c = fits(m,g,p,20)
                    if a and b and c and decode(a,b,c):
                        total[i] += 1
                    a,b = b,c
        for m,t in zip(MODELS,total):
            by_model[m].append(t)
    info = {}
    for mode, counts in by_model.items():
        ordered = sorted(counts)
        ge = sum(v >= obs[mode] for v in counts)
        info[mode] = dict(draws=DRAW, at_least=ge, tail=(1+ge)/(DRAW+1),
                          mean=statistics.mean(counts), median=statistics.median(counts),
                          p025=ordered[49], p975=ordered[1949], histogram=dict(Counter(counts)))
    return info


def controls():
    for m in MODELS:
        if m == "onset":
            s, o = ((200000,200000),400000), ((400000,400000),600000)
        else:
            s, o = ((100000,)*3,300000), ((300000,)*3,300000)
        x,y = fits(m,*s,20), fits(m,*o,20)
        assert decode(x,y,x,sos=True)
        assert not decode(x,fits(m,o[0],20000000,20),x)
        assert not decode(x,x,x,sos=True)
        assert not fits(m,(50000,)*6,100000,20)
        assert decode(x,y,x)
    assert len(set(CODES.values())) == 36


def run(folder, source, full=True):
    runs, flow = load_runs(folder,source)
    out = dict(flow=flow, runs=len(runs), excerpts=len({rec for rec,_ in runs}))
    for mode in MODELS:
        out[mode] = {str(t):assess(runs,mode,t) for t in (10,20,30)}
        out[mode]["ignore_pauses"] = assess(runs,mode,20,False)
    if full:
        out["shuffle"] = shuffle(runs,{m:out[m]["20"]["fits"] for m in MODELS})
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("folder", type=Path)
    cli.add_argument("--short", action="store_true", help="skip the shuffle")
    args = cli.parse_args()
    controls()
    print(json.dumps({s:run(args.folder,s,not args.short) for s in FILES}, indent=2))
