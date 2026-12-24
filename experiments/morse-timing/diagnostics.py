"""Exploratory checks after scoring. Closed spelling, word boundaries and local controls."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import random
import sys
import json

sys.path.insert(0,str(Path(__file__).resolve().parent))
import test_morse as core


def read_options(g, p):
    out = []
    for lo, hi, mask, letter in core.fits("onset", g, p, 20):
        last = 1 if core.CODES[letter][-1] == "." else 3
        for space in (3,7):
            z = 840//(last+space)*p
            a, b = max(lo, z*80), min(hi, z*120)
            if a <= b:
                out.append((a,b,mask,letter,space))
    return out


def words(options):
    hits = set()
    for x,y,z in product(*options):
        if (x[2] | y[2] | z[2]) != 3 or max(x[0],y[0],z[0]) > min(x[1],y[1],z[1]):
            continue
        hits.add(x[3]+(" " if x[4]==7 else "")+y[3]+(" " if y[4]==7 else "")+z[3])
    return hits


def diagnostic(folder, src):
    sequences, _ = core.load_runs(folder, src)
    observed = Counter()
    freq = Counter()
    vs = Counter()
    prepared = []
    for rec, seq in sequences:
        options = [read_options(g,p) for g,p in seq]
        for j in range(len(seq)-2):
            spelling = words(options[j:j+3])
            if spelling:
                observed[" / ".join(sorted(spelling))] += 1
        groups = defaultdict(list)
        for i,(g,p) in enumerate(seq):
            groups[len(g)].append(i)
        fit = [{j:read_options(seq[j][0],p) for j in groups[len(g)]} for g,p in seq]
        # Drop runs where even three separately valid tokens are impossible
        # under any count-preserving reassignment.
        ok = [any(row.values()) for row in fit]
        if any(all(ok[j:j+3]) for j in range(len(ok)-2)):
            prepared.append((fit,list(groups.values())))
    rng = random.Random(23122026)
    for _ in range(core.DRAW):
        score = 0
        vscore = 0
        for fit,groups in prepared:
            arr = [None]*len(fit)
            for slots in groups:
                order = slots.copy()
                rng.shuffle(order)
                for i,j in zip(slots,order):
                    arr[i] = fit[i][j]
            for j in range(len(arr)-2):
                spelling = words(arr[j:j+3])
                score += bool(spelling)
                vscore += "V V V" in spelling
        freq[score] += 1
        vs[vscore] += 1
    n = sum(observed.values())
    return dict(observed=observed, hist=dict(freq), vvv_hist=dict(vs),
                mean=sum(k*v for k,v in freq.items())/core.DRAW,
                at_least=sum(v for k,v in freq.items() if k>=n))


if __name__ == "__main__":
    print(json.dumps({s:diagnostic(Path(sys.argv[1]),s) for s in core.FILES},indent=2))
