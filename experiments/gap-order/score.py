"""Reproduce the two gap-order tests. Inputs and row numbers stay local."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
from itertools import product
from math import log
from pathlib import Path
from statistics import mean
import csv
import json

US = 1_000_000
H = 2 * US
FILES = {
    "S19A": ("retagged.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856", 41),
    "S01": ("sperm-whale-dialogues.csv", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2", 29),
}
TAGS = "106a 114b 119b 061b 078a 085a 090b 091b 097a 100b 103a 115b 133a 134a".split()
BLOCK = {x: x for x in TAGS}
BLOCK.update({"091b": "090b", "100b": "097a", "134a": "133a"})
RELEASE = {"106a": 30655, "114b": 23390, "119b": 31620, "061b": 26830,
           "078a": 35600, "085a": 34260, "090b": 32485}
KEYS = ("Bfirst", "Afirst", "blank", "Bany", "Aany", "Bwait", "Await")


def micro(x):
    return int((Decimal(x or "0") * US).quantize(1, rounding=ROUND_HALF_UP))


@dataclass(frozen=True)
class Mark:
    line: int
    rec: str
    role: int
    s: int
    t: int
    gaps: tuple

    @property
    def tag(self):
        return self.rec[2:6]


@dataclass(frozen=True)
class Cue:
    mark: Mark
    sig: tuple
    prior: tuple

    @property
    def last(self):
        return self.mark.gaps[-1] > self.mark.gaps[-2]


def read(folder, source, common=False):
    name, digest, limit = FILES[source]
    path = folder / name
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected input version: {name}")
    groups = defaultdict(list)
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            counts["input"] += 1
            rec = row["REC"]
            tag = rec[2:6]
            if tag not in BLOCK or (common and tag == "103a"):
                counts["other_view"] += 1
                continue
            s, d, role = micro(row["TsTo"]), micro(row["Duration"]), int(row["Whale"])
            assert d >= 0 and role > 0
            n = int(row["nClicks"])
            gaps = tuple(micro(row["ICI" + str(k)]) for k in range(1, n)) if 4 <= n <= limit else ()
            groups[rec].append(Mark(i, rec, role, s, s+d, gaps))
    for group in groups.values():
        group.sort(key=lambda x: (x.s, x.line))
    return groups, counts


def eligible(group, counts):
    for x in group:
        g = x.gaps
        if not g or min(g) <= 0 or abs(sum(g) - (x.t-x.s)) > 2000:
            counts["size_or_integrity"] += 1
        elif x.tag in RELEASE and x.t+H > (RELEASE[x.tag]-30)*US:
            counts["late"] += 1
        elif group[0].s > x.s-3*US or group[-1].s < x.t+H:
            counts["edge"] += 1
        elif any(y.line != x.line and y.s <= x.t and y.t >= x.s for y in group):
            counts["intersection"] += 1
        elif abs(g[-1]-g[-2]) < 2000:
            counts["near_tie"] += 1
        else:
            c = Counter(y.role == x.role for y in group if x.s-3*US <= y.s < x.s)
            sig = g[:-2] + tuple(sorted(g[-2:]))
            cue = Cue(x, sig, (min(3,c[True]), min(3,c[False])))
            counts["L" if cue.last else "P"] += 1
            yield cue


def exceeds(a, b, percent):
    return 100*max(a,b) > percent*min(a,b)


def edges(cues, variant):
    cells = defaultdict(lambda: ([], []))
    for u in cues:
        x = u.mark
        if variant == "strict" and u.sig[-1] <= max(u.sig[:-2]):
            continue
        if variant == "strong" and 100*u.sig[-1] < 120*u.sig[-2]:
            continue
        cells[x.rec,x.role,len(x.gaps)][0 if u.last else 1].append(u)
    for left,right in cells.values():
        for l,p in product(left,right):
            x,y = l.mark,p.mark
            if abs(x.s-y.s) > 120*US or exceeds(x.t-x.s,y.t-y.s,125):
                continue
            k = 0 if variant == "prefix" else -2
            if any(exceeds(a,b,135) for a,b in zip(l.sig[k:],p.sig[k:])):
                continue
            prior = sum(abs(a-b) for a,b in zip(l.prior,p.prior))
            if variant == "history" and prior:
                continue
            d = mean(abs(log(a/b)) for a,b in zip(l.sig,p.sig))
            cost = d + abs(x.s-y.s)/(120*US) + 0.25*prior
            yield round(cost,10), x.line,y.line,x,y


def match(cues,variant):
    used = set()
    ends = defaultdict(list)
    for _,i,j,x,y in sorted(edges(cues,variant)):
        if i in used or j in used:
            continue
        if variant == "disjoint":
            if abs(x.t-y.t)<H or any(abs(z-w)<H for z in ends[x.rec] for w in (x.t,y.t)):
                continue
        used.update((i,j))
        ends[x.rec].extend((x.t,y.t))
        yield x,y


def outcome(x,group,reverse=False):
    first = {True:H+1, False:H+1}
    for y in group:
        gap = x.s-y.s if reverse else y.s-x.t
        which = y.role == x.role
        if 0 < gap <= H:
            first[which] = min(first[which],gap)
    a,b = first[True],first[False]
    blank = int(min(a,b)>H)
    bf = float(b<a) + 0.5*(b==a and not blank)
    return (bf,1-bf-blank,blank,int(b<=H),int(a<=H),min(b,H)/US,min(a,H)/US)


def average(rows):
    return [mean(col) for col in zip(*rows)]


def flip(values):
    observed = sum(values)
    count = sum(sum(a*b for a,b in zip(signs,values)) >= observed-1e-12*len(values)
                for signs in product((1,-1),repeat=len(values)))
    return count/(2**len(values))


def summarize(pairs,groups,reverse=False,detail=False):
    bydate = defaultdict(list)
    pooled = [[],[]]
    debug = []
    for x,y in pairs:
        assert x.tag == y.tag
        row = [outcome(u,groups[u.rec],reverse) for u in (x,y)]
        for pool,entry in zip(pooled,row):
            pool.append(entry)
        delta = [(b-a if j>=5 else a-b) for j,(a,b) in enumerate(zip(*row))]
        bydate[x.tag].append(delta)
        if detail:
            debug.append([x.tag,x.line,y.line,x.gaps[-2:],y.gaps[-2:],row])
    ids = ''.join(f'{i},{j}\n' for i,j in sorted((x.line,y.line) for x,y in pairs))
    result = {"pairs":len(pairs), "sha256":sha256(ids.encode()).hexdigest(),
              "excerpts":len(set(x.rec for x,y in pairs)), "dates":len(bydate)}
    if not pairs:
        result.update(blocks=0,verdict="insufficient")
        return result
    blocks = defaultdict(list)
    days = {}
    for d in TAGS:
        if d in bydate:
            vec = average(bydate[d])
            days[d] = [len(bydate[d]),vec]
            blocks[BLOCK[d]].append(vec)
    block = {d:average(v) for d,v in blocks.items()}
    est = average(block.values())
    loo = {d:average([v for t,v in block.items() if t!=d]) for d in block} if len(block)>1 else {}
    p = [flip([v[j] for v in block.values()]) for j in (0,5)]
    passed = (est[0]>=.05 and est[5]>=.10 and max(p)<=.05 and
              all(min(v[0],v[5])>0 for v in loo.values()))
    verdict = "insufficient" if len(pairs)<40 or len(block)<6 else ("candidate" if passed else "failed")
    result.update(blocks=len(block), pooled=[[sum(col) for col in zip(*side)] for side in pooled],
                  dates_detail=days,block_detail=block,estimate=est,leave_out=loo,
                  sign_flip=p,verdict=verdict)
    if detail:
        result["local_examples"]=debug
    return result


def run(folder,detail=False):
    result = {"columns":KEYS}
    for source,common in (("S19A",False),("S19A",True),("S01",False)):
        groups,c = read(folder,source,common)
        cues = [u for group in groups.values() for u in eligible(group,c)]
        assert sum(c.values())==2*c["input"]
        name = "common" if common else source
        result[name] = dict(c)
        variants = ("primary","strict","disjoint","strong","prefix","history") if name=="S19A" else ("primary","strict")
        for v in variants:
            pairs = list(match(cues,v))
            result[name][v] = summarize(pairs,groups,detail=detail)
            if name=="S19A" and v=="primary":
                result[name]["backwards"] = summarize(pairs,groups,True)
    return result


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("folder",type=Path)
    cli.add_argument("--local-examples",action="store_true",help="private row indices, do not redistribute")
    args=cli.parse_args()
    print(json.dumps(run(args.folder,args.local_examples),indent=2,allow_nan=False))
