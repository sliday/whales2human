"""T-736. Forecast one train's next interval from another's change."""
from collections import Counter
from pathlib import Path
import hashlib
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import close_lead as lead
from spread_fetch import FILES
from spread_location import geometry, support

MS, RATE = lead.MS, lead.RATE
END = 120 * RATE


REPLAY = "--replay" in sys.argv
if REPLAY:
    FILES = FILES[1:2]


def load(root, day):
    manifest = Path(__file__).with_name("spread-replay.sha256" if REPLAY else "spread.sha256")
    hashes = {k: h for h, k in map(str.split, manifest.read_text().splitlines())}

    def read(key):
        path = root / (day + key + ".npy")
        data = np.load(path, allow_pickle=False)
        if hashlib.sha256(data.tobytes()).hexdigest() != hashes[path.name]:
            raise ValueError(path.name)
        if not np.isfinite(data).all():
            raise ValueError("coverage " + path.name)
        return data

    pos = read("-relative")
    bounds = [int(np.ceil((np.linalg.norm(pos[i]-pos[j], axis=0).max()+25)/1.4))*MS
              for i, j in [(0, 1), (0, 2), (1, 2), (0, 3)]]
    return pos, bounds, [lead.detect(read(k))[0] for k in "BCDA"]


def witness(a, b, pulse, channel, limit):
    w = lead.fourth(a, channel, limit)
    v = lead.fourth(b, channel, limit)
    if w is None or v is None:
        return False
    def marks(seq, shift):
        return [lead.window(channel, p.t+shift, lead.TOL)[0] for p in seq]
    u, z = marks(a, w), marks(b, v)
    tail = lead.window(channel, pulse.t+v, lead.TOL)
    return u[-1] < z[-1] and len(tail) == 1 and len(set(u+z+tail)) == 8


def analyze(day, pos, bounds, channels):
    table = lead.triples(channels[:3], bounds)
    ref, _, _, check = channels
    decoy = sorted((t+30*RATE) % END for t in check)
    n = Counter()
    short = lead.histories(table, 3, n)
    long = lead.histories(table, 4, n)
    print(day, "peaks", *map(len, channels), "histories", len(short), len(long))
    support(day, long, check, bounds[-1])
    rows, used = [], set()
    for t, b in long.items():
        if t > END-2500*MS:
            n["edge"] += 1
            continue
        recent = lead.window(list(short), t-655*MS, 645*MS)
        a = next((short[s] for s in reversed(recent)
                  if lead.distinct(short[s], b)
                  and all(i < j for i, j in zip(short[s][-1].times(), b[-1].times()))), None)
        if not a:
            n["no_partner"] += 1
            continue
        x, y = [p.t for p in a], [p.t for p in b]
        last = t-y[-2]
        m = sorted(np.diff(y).tolist())[1]
        base = (last+m)/2
        delta = (x[2]-2*x[1]+x[0])/4

        follow = lead.first(table, ref, b[-1], False)
        gap = follow[0].t-t if follow else 0
        status = ("missing" if not follow else "ambiguous" if len(follow)>1
                  else "early" if gap <= 300*MS else "double" if 5*abs(gap-2*m) <= m
                  else "score")
        n[status] += 1
        if status != "score":
            print(status, day, *x, *y, gap)
            continue
        p = follow[0]
        good, fake = [witness(a, b, p, c, bounds[-1]) for c in (check, decoy)]
        ids = {(j, u) for q in a+b+[p] for j, u in enumerate(q.times())}
        fresh = not used.intersection(ids)
        if fresh:
            used.update(ids)
        prior = (last-(y[-2]-y[-3]))*delta > 0
        n.update(four=int(good), fake=int(fake), disjoint=int(fresh), prior=int(prior))
        rows.append((gap-base, delta, good, fresh, prior))
        print("trial", day, *x, *y, p.t, abs(gap-base)/MS, abs(gap-base-delta)/MS,
              int(good), int(fake), int(fresh), int(prior))
        if good:
            geometry(day, pos, a, b, p, check, bounds[-1])
            print("paths", day, a, b, p)
    print(day, dict(n))
    if not rows:
        return
    residual, update, four, fresh, prior = np.array(rows).T
    losses = np.abs([residual, residual-update, residual+update])/MS
    shifts = [np.mean(abs(residual-np.roll(update, k)))/MS for k in range(1, len(rows))]
    for label, mask in [('all', fresh>=0), ('four', four>0), ('disjoint', fresh>0),
                        ('prior', prior>0), ('other', prior==0)]:
        if mask.any():
            print(day, label, sum(mask), losses[:, mask].mean(axis=1))
    print("shift", np.mean(shifts) if shifts else "none")
    if len(rows) >= 5:
        return [*losses.mean(axis=1), np.mean(shifts)]


if __name__ == "__main__":
    scores = {}
    for name in FILES:
        day = name[:10]
        result = analyze(day, *load(Path(sys.argv[1]), day))
        if result:
            scores[day] = result
    if len(scores) >= 2:
        print("date mean", np.mean(list(scores.values()), axis=0))
        for day in scores:
            print("omit", day, np.mean([v for d, v in scores.items() if d != day], axis=0))
    else:
        print("insufficient dates")
