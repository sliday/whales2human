"""Independent selector adapted from recount_quiet for audit_tolerance.py."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
from statistics import mean, median

from scipy.io import loadmat

# Jacobs et al. release v2; same order as the tag codes below.
HASHES = dict(zip("119a 119b 078b 078c 090a 090b 091a 091b".split(), [
    "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
    "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
], strict=True))
STOP = {"119a": 33470, "119b": 31620, "090b": 32485}
BREAK = {"078c": 16346, "091a": 6432}


def verify(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Check release of {path.name}")


def select(path, tol):
    verify(path, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    pool = defaultdict(lambda: defaultdict(list))
    with path.open(encoding="utf-8-sig", newline="") as src:
        for i, row in enumerate(csv.DictReader(src), 2):
            n = int(row["nClicks"])
            if not 5 <= n <= 40:
                continue
            gaps = tuple(Decimal(row[f"ICI{k}"]) for k in range(1, n))
            if min(gaps) <= 0:
                continue
            tag = row["Tag"][2:]
            day = row["Date"][-4:] + tag[:3]
            own = int(row["Whale"]) == 1
            assert own == (row["Focal"] == "1.0")
            if own or (int(row["Whale"]) > 1 and row["Focal"] == "0.0"):
                pool[day][tag].append((i, gaps, own, row["REC"], Decimal(row["TsTo"])))

    def matches(a, b):
        return len(a[1]) == len(b[1]) and all(
            abs(x-y) <= tol for x, y in zip(a[1], b[1])
        )

    raw, aligned, selected = 0, 0, []
    for day, by_tag in sorted(pool.items()):
        for left, right in combinations(sorted(by_tag), 2):
            a, b = by_tag[left], by_tag[right]
            focal = [u for u in a + b if u[2]]
            edges = [(x, y) for x in a if not x[2] for y in b if not y[2] and matches(x, y)]
            degree = Counter(u[0] for edge in edges for u in edge)
            clips = defaultdict(list)
            for x, y in edges:
                if max(degree[x[0]], degree[y[0]]) > 1:
                    continue
                if any(matches(u, f) for u in (x, y) for f in focal):
                    continue
                clips[x[3], y[3]].append((x, y))
                raw += 1
            candidates = []
            for group in clips.values():
                for x, y in group:
                    ref = [u[4]-v[4] for u, v in group
                           if sum(u[1]) < x[4]-u[4] <= 120 and sum(v[1]) < y[4]-v[4] <= 120]
                    if ref and abs(x[4]-y[4]-median(ref)) <= Decimal(".1"):
                        candidates.append((x[4], y[4], x[0], y[0]))
            aligned += len(candidates)
            last_a = last_b = -8
            for t, u, i, j in sorted(candidates):
                if min(t-last_a, u-last_b) >= 8:
                    selected.append((day, left, right, t, u, i, j))
                    last_a, last_b = t, u
    print("matched, aligned, disjoint:", raw, aligned, len(selected))
    assert tol != Decimal(".002") or (raw, aligned, len(selected)) == (111, 92, 51)
    return selected


@lru_cache(None)
def pitch(folder, tag):
    year = "14" if tag.startswith("119") else "15"
    path = folder / f"sw{year}_{tag}prh10.mat"
    verify(path, HASHES[tag])
    mat = loadmat(path, variable_names=("fs", "pitch"), squeeze_me=True)
    assert mat["fs"] == 10
    return mat["pitch"]


def flags(folder, tag, sec):
    trace = pitch(folder, tag)
    start = math.ceil(sec * 10)
    lo, hi = start-141, start+161
    if lo < 0 or hi > min(len(trace), STOP.get(tag, 999999)*10)-300:
        return None
    if lo <= BREAK.get(tag, -1)*10 < hi or not all(map(math.isfinite, trace[lo:hi])):
        return None

    def change(i):
        return math.fsum(abs(float(trace[k+1])-float(trace[k])) for k in range(i, i+19))

    return {(d, k): 5*change(start+k+10*d+20) < 4*change(start+k+10*d-20)
            for d in (-12, 0, 12, -4) for k in (-1, 0, 1)}
