"""Offline replay of prefix-tracks-plan.md. Python 3.11+, standard library.

Pass the directory of the pinned #1539 amended Hawaii tables, or no
arguments for synthetic checks only. The integer keys are CSV line numbers.
The rows are retrospective detector candidates. No animal IDs are inferred.
"""
from collections import Counter, defaultdict
from csv import DictReader
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal
from fractions import Fraction
from functools import cache
from hashlib import sha256
from io import StringIO
from itertools import accumulate, combinations, product
from pathlib import Path
from random import Random
from sys import argv

T = 20             # ticks per ms, half a digit of the time and gap columns
SEC = 1000*T
S = 400_000        # slack units per ms, one time tick x .05 ms/s
PRIMARY = 44, 250, 5, 3  # slope in .05 ms/s, b in microseconds, e in ms, rank

@dataclass(frozen=True)
class Run:
    times: tuple
    end: int
    delay: int     # microseconds
    spread: int = 0


def bounds(row, e, rank, union):
    """Start upper and prefix lower bounds, then possible summary time span."""
    r = rank or len(row.times)
    a, z = row.times[0], row.end
    if union:
        z = max(z, row.times[-1] + len(row.times) - 1)
    return a+e*T+1, row.times[r-1]-e*T-r, a-e*T-1, z+e*T+1


def analyze(rows, slope=44, b=250, e=5, rank=3, inflate=False, union=False):
    """One file. Erase or pack across all times, never add per-window costs."""
    times = {i: bounds(r, e, rank, union) for i, r in rows.items()}
    def slack(i, j):
        x, y = rows[i], rows[j]
        radius = 2*b + (2*(x.spread+y.spread) if inflate else 0)
        # |mid_i-mid_j| + radius_i + radius_j for the two full time spans.
        dt = max(times[i][3]-times[j][2], times[j][3]-times[i][2])
        return (abs(x.delay-y.delay)-radius)*(S//1000) - slope*dt

    events = sorted((t, kind, i) for i, (a, z, *_) in times.items()
                    if a < z for t, kind in ((a, 1), (z, 0)))
    # State is the subset of active rows kept (erasure) or used (packing).
    # All valid new q-chains contain the new row. Enumerate these once.
    erase = {q: {frozenset(): ()} for q in (2, 3)}
    pack = {q: {frozenset(): ()} for q in (2, 3, 4)}
    edges, span, active, periods = {}, Counter(), set(), []
    height = width = last = 0
    for t, start, i in events:
        if t > last and height:
            span[height] += t-last
            periods.append((last, t, height))
        last = t
        if start:
            active.add(i)
            for q in pack:
                new = []
                for other in combinations(sorted(active-{i}), q-1):
                    edge = tuple(sorted((*other, i)))
                    margin = min(slack(a, b) for a, b in combinations(edge, 2))
                    if margin > 0:
                        new.append(edge)
                        dt = min(times[a][1] for a in edge) - t
                        assert dt > 0
                        edges[edge] = (dt, margin)
                if q in erase:
                    fresh = {}
                    for kept, gone in erase[q].items():
                        fresh[kept] = gone+(i,)
                        trial = kept | {i}
                        if not any(trial.issuperset(edge) for edge in new):
                            fresh[trial] = gone
                    erase[q] = fresh
                fresh = pack[q].copy()
                for used, chosen in pack[q].items():
                    for edge in new:
                        if used.isdisjoint(edge):
                            key = used.union(edge)
                            fresh[key] = max(fresh.get(key, ()), chosen+(edge,), key=len)
                pack[q] = fresh
        else:
            active.remove(i)
            for states, choose in ((erase, min), (pack, max)):
                for q, old in states.items():
                    fresh = {}
                    for key, path in old.items():
                        k = key-{i}
                        fresh[k] = choose(fresh.get(k, path), path, key=len)
                    states[q] = fresh

        # A chain's predecessors have lower reported delays.
        level = {}
        for j in sorted(active, key=lambda a: (rows[a].delay, a)):
            level[j] = 1+max((v for a, v in level.items() if slack(a,j)>0), default=0)
        height = max(level.values(), default=0)
        width = max(width, len(active))
    gone, chosen = ({q: v[frozenset()] for q, v in d.items()} for d in (erase, pack))
    for q, path in chosen.items():
        assert len(set().union(*path)) == q*len(path)
        if q in gone:
            assert len(path) <= len(gone[q])
            assert all(set(gone[q]).intersection(x) for x in edges if len(x)==q)
    assert len(gone[2]) == cover(tuple(x for x in edges if len(x)==2))
    return edges, span, gone, chosen, width, periods


def cover(edges):
    """Independent vertex cover by include/exclude on a highest-degree row."""
    @cache
    def cost(pairs):
        if not pairs:
            return 0
        v = Counter(i for x in pairs for i in x).most_common(1)[0][0]
        neighbors = {i for x in pairs if v in x for i in x if i != v}
        return min(1+cost(tuple(x for x in pairs if v not in x)),
                   len(neighbors)+cost(tuple(x for x in pairs if neighbors.isdisjoint(x))))
    return cost(edges)


def synthetic():
    # 1-D, emitter at 2000 m, B at 100 m moving right, receiver moving left.
    # B hears at 1900/(1450+5), then moves for t. With no wait, arrivals tie.
    c, receive = 1450, Fraction(1900, 1455)
    for t in (0, Fraction(1,10), 1):
        arrival = (c*(receive+t)+100+5*(receive+t))/(c+10)
        direct = Fraction(2000, c+10)
        assert arrival-direct == Fraction(1455,1460)*t
        assert direct <= arrival < direct+2  # 2 s late path would reverse the order
    def run(start, delay):
        marks = tuple((start+k)*T for k in (0, 40, 100, 150))
        return Run(marks, marks[-1], delay)
    a, b = run(0, 0), run(60, 3000)
    assert analyze({1:a, 2:b})[0] == {(1,2):(30*T-4, (3000-500)*400-44*(220*T+2))}
    assert not analyze({1:a, 2:b},rank=2)[0]
    assert not analyze({1:a, 2:a})[0]  # repeat or bearings on the same cone
    assert not analyze({1:a, 2:replace(b, delay=0)})[0]
    # A direct path missed by 60 ms can manufacture overlap.
    assert not analyze({1:run(-60, 0), 2:b})[0]
    assert analyze({1:a, 2:run(20, 2000)})[0]  # echo, invalid direct candidate
    assert not analyze({k:run(k, 2*k) for k in range(0,150,20)}, b=0)[0]
    rng = Random(1977)
    for _ in range(100):
        rows = {k:run(rng.randrange(230), rng.randrange(-8,9)*500) for k in range(8)}
        edges, span, gone, chosen, *_ = analyze(rows)
        shifted = {k:replace(r,delay=r.delay-12345) for k,r in rows.items()}
        assert edges == analyze(shifted)[0]
        # Independent brute force. Midpoint form for incompatibility.
        witnesses = defaultdict(list)
        for q in range(2,9):
            for x in combinations(rows,q):
                r = [rows[k] for k in x]
                if max(i.times[0] for i in r)+10*T+4 >= min(i.times[2] for i in r):
                    continue
                if all(400*(abs(i.delay-j.delay)-500) > 44*(
                        abs(i.times[0]-j.times[0])+160*T+2) for i,j in combinations(r,2)):
                    witnesses[q].append(x)
        assert max(witnesses,default=1) == max(span,default=1)
        for q in (2,3,4):
            w = witnesses[q]
            assert set(w) == {x for x in edges if len(x)==q}
            possible = {frozenset()}
            for x in w:
                possible |= {y.union(x) for y in possible if y.isdisjoint(x)}
            assert max(map(len,possible)) == q*len(chosen[q])
            if q <= 3:
                size = next(n for n in range(9) if any(
                    all(set(u).intersection(x) for x in w) for u in combinations(rows,n)))
                assert size == len(gone[q])
    print("Synthetic checks passed")


def units(s, scale):
    n = Decimal(s)*scale
    assert n == int(n)
    return int(n)


def read(folder):
    """Refuse other releases. Source #1539, @yesetsissenov, NOAA PIFSC S08."""
    def table(suffix, pin):
        path = Path(folder)/("hawaii-codas"+suffix)
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 2_000_000:
            raise ValueError("unexpected file size")
        data = path.read_bytes()
        if sha256(data).hexdigest() != pin:
            raise ValueError("unexpected source version")
        if suffix.endswith(".csv"):
            return dict(enumerate(DictReader(StringIO(data.decode("utf8"))), 2))
    table("-card.md","b873ab4ff20fa81cc56f55daf767ebfc086bdbfda2fb6d5e84fd819aaf25fb12")
    m = table("-minutes.csv","f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8")
    c = table(".csv","04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0")
    e = table("-encounters.csv","5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66")
    enc = {r["encounter"]:r for r in e.values()}
    assert len(enc) == len(e)
    offsets = {k:date.fromisoformat(k[:10]).toordinal()*86400*SEC for k in enc}
    blocks, files = defaultdict(list), defaultdict(list)
    for j,r in m.items():
        name = r["encounter"]
        a = offsets[name] + units(r["start"], SEC)
        z = a + units(r["seconds"], SEC)
        assert a < z
        blocks[enc[name]["cruise"]].append((a,z,j))
        files[r["file"]].append(j)
    duplicates = {j for v in files.values() if len(v)>1 for j in v}
    bad = duplicates.copy()
    byname = defaultdict(list)
    for parts in blocks.values():
        end, prev = -1, None
        for a,z,j in sorted(parts):
            if a < end:
                bad.update((j,prev))
            if z > end:
                end,prev = z,j
            name = m[j]["encounter"]
            byname[name].append((a-offsets[name], z-offsets[name], j))
    ok, residual, rows, audit, trim = {}, Counter(), {}, Counter(), set()
    for i,r in c.items():
        n = int(r["clicks"])
        a, z = (units(r[f], SEC) for f in ("start","end"))
        gaps = [units(s,T) for s in r["gaps_ms"].split()]
        diff = abs(a + sum(gaps) - z)
        residual[diff] += 1
        if n<4 or r["kind"]!="coda" or len(gaps)!=n-1 or min(gaps)<=0 or diff>n+1 or a>=z:
            audit["malformed"] += 1
            continue
        hits = [(l,h,j) for l,h,j in byname[r["encounter"]] if l <= a and z < h]
        if len(hits)!=1 or hits[0][2] in bad:
            audit["no file" if not hits else "ambiguous"] += 1
            continue
        l,h,j = hits[0]
        if l+SEC <= a and z < h-SEC*3//2:
            trim.add(i)
        rows[i] = Run(tuple(accumulate(gaps,initial=a)), z, units(r["delay_ms"],1000),
                      units(r["delay_sd_ms"],1000))
        ok[i] = j
    print("counts",len(c),len(m),len(e),"duplicate files",len(duplicates),
          "overlap or duplicate",len(bad),"abs residual ticks",sorted(residual.items()))
    print("excluded",dict(audit),"retained",len(rows),"after trim",len(trim))
    for label, fn in [
        ("full ms",lambda r:float(r["delay_full_ms"])),
        ("near ms",lambda r:float(r["delay_full_ms"])/abs(float(r["ratio"]))),
        ("cable span m",lambda r:float(r["cable_rear_m"])-float(r["cable_front_m"])),
        ("apparent near m",(lambda r:(float(r["cable_rear_m"])-float(r["cable_front_m"]))
                                      /abs(float(r["ratio"]))))]:
        vals = [fn(r) for r in e.values()]
        print(label,min(vals),max(vals))
    return rows, c, m, enc, ok, trim


def echoes(x,y):
    """Compare within a file. Count shared distinct marks one to one."""
    f = []
    a, b = x.times, y.times
    if len(a)==len(b) and abs(a[0]-b[0])<=2*SEC:
        gaps = [t-s for s,t in zip(a,a[1:])]
        other = [t-s for s,t in zip(b,b[1:])]
        for key,v in (("twin",other),("mirror",other[::-1])):
            if all(abs(s-t)<=2*T for s,t in zip(gaps,v)):
                f.append(key)
    i = j = matches = 0
    while i<len(a) and j<len(b):
        if abs(a[i]-b[j])<=2*T:
            i,j,matches = i+1,j+1,matches+1
        elif a[i] < b[j]:
            i += 1
        else:
            j += 1
    if matches >= 2:
        f.append("shared")
    return f


def blocks_from_pairs(ids, pairs):
    """Components, retaining unconnected rows as separate blocks."""
    label = {i:i for i in ids}
    for i,j in pairs:
        a,b = label[i],label[j]
        if a!=b:
            for k in label:
                if label[k] == b:
                    label[k] = a
    return label


def inventory(folder):
    rows,c,m,enc,file,trim = read(folder)
    byfile = defaultdict(dict)
    for i,row in rows.items():
        byfile[file[i]][i] = row
    flags = {i:set(c[i]["flags"].split()) for i in rows}
    likely = {i for i in rows if Decimal(c[i]["likely"]) >= Decimal(".5")}
    fire = {i for i in likely if "endfire" in flags[i]}
    base = likely-fire
    twins,mirror,bursts = set(),set(),{}
    stats = Counter()
    for segment in byfile.values():
        pairs = []
        for i,j in combinations(segment,2):
            x,y = rows[i],rows[j]
            f = echoes(x,y)
            stats.update(f)
            if set(f)-{"mirror"}:
                twins.update((i,j))
            if "mirror" in f:
                mirror.update((i,j))
            if f or max(x.times[0],y.times[0])<=min(x.end,y.end)+2*SEC:
                pairs.append((i,j))
        bursts.update(blocks_from_pairs(segment,pairs))
    print("likely",len(likely),"endfire",len(fire),"primary",len(base))
    print("suspects across all retained",dict(stats),"rows",len(twins),"primary",len(twins&base))
    def info(ids):
        print("crowding",sorted(Counter(c[i]["whales"] or "unknown" for i in ids).items()),
              "flags",sorted(Counter(x for i in ids for x in flags[i]).items()),
              "likelihood range",min((c[i]["likely"] for i in ids),default="-"),
              max((c[i]["likely"] for i in ids),default="-"))
    info(base)
    return rows,c,m,enc,file,trim,flags,likely,fire,base,twins,mirror,bursts,info


def run(folder):
    rows,c,m,enc,file,trim,flags,likely,fire,base,twins,mirror,bursts,info = inventory(folder)
    meta = {i:enc[c[i]["encounter"]] for i in rows}
    fields = {i:r["field_encounter"] for i,r in meta.items()}
    wires = {i:(r["cruise"],r["pair"],r["far"]) for i,r in meta.items()}
    suspect = twins|mirror|{i for i in rows if flags[i] & {"double","echo"}}
    marked = {bursts[i] for i in suspect}
    clean = {i for i in base if bursts[i] not in marked}
    strict = {i for i in base if not flags[i]}
    card = base | {i for i in fire if len(c[i]["encounter"])==10}

    @cache
    def score(ids, settings):
        return analyze({i:rows[i] for i in ids}, *settings)
    def report(name, ids, *settings, detail=False):
        groups = defaultdict(list)
        for i in sorted(ids):
            groups[file[i]].append(i)
        edges, span, gone, packed, width, episodes = {},Counter(),Counter(),Counter(),0,Counter()
        chosen = defaultdict(list)
        deletions = defaultdict(list)
        for indices in groups.values():
            links, dist, drop, pick, w, periods = score(tuple(indices),settings)
            edges.update(links)
            span.update(dist)
            width = max(width,w)
            for q in (2,3,4):
                packed[q] += len(pick[q])
                chosen[q].extend(pick[q])
                prev = -1
                for a,z,h in periods:
                    if h>=q:
                        episodes[q] += (a!=prev)
                        prev = z
                if q<4:
                    gone[q] += len(drop[q])
                    deletions[q].extend(drop[q])
        def blocks(q, labels):
            return {labels[x[0]] for x in edges if len(x)==q}
        def count(q):
            persistence = sum(t for h,t in span.items() if h>=q)
            byfield = Counter(fields[x[0]] for x in chosen[q])
            return (gone[q] if q<4 else "-",len(blocks(q,fields)),packed[q],
                    sum(n>=3 for n in byfield.values()),sum(len(x)==q for x in edges),
                    episodes[q],persistence/SEC)
        print(name,len(ids),width,max(span,default=0),*(count(q) for q in (2,3,4)))
        if detail:
            participants = set().union(*edges)
            print("Witness rows",len(participants))
            info(participants)
            for q in (2,3,4):
                print("order",q,"deletions",sorted(deletions[q]),"packing",chosen[q])
                for axis, labels in (("bursts",bursts),("files",file),("wiring",wires),("fields",fields)):
                    # Within a witness all these labels must agree.
                    b = Counter()
                    for x in edges:
                        if len(x)==q:
                            assert len({labels[i] for i in x})==1
                            b[labels[x[0]]] += 1
                    rem = {key:sum(labels[x[0]]!=key for x in chosen[q]) for key in b}
                    print(axis,len(b),"fewest packed remaining after one",min(rem.values(),default=0))
                    if axis in ("fields","wiring"):
                        print(axis,"chains",sorted(b.items()),"remaining",sorted(rem.items()))
            for x,(dt,slack) in sorted(edges.items()):
                i = x[0]
                print("lines",x,"field",fields[i],"minute line",file[i],"ms",dt/T,slack/S,
                      "crowd",c[i]["whales"] or "unknown","directions",m[file[i]]["directions"],
                      "quality",[(c[j]["likely"],c[j]["flags"],c[j]["level_db"]) for j in x])
        return edges

    print("screen N width height (delete,fields,pack,fields_with_3,chains,episodes,s) x orders 2,3,4")
    primary = report("primary",base,*PRIMARY,detail=True)
    for name,ids in (("trim",base&trim),("untwinned",base-twins),("suspects-out",base-suspect),
                     ("bursts-out",clean),("unflagged",strict),("card",card),
                     ("endfire",fire),("all-likely",likely),
                     ("no-borrowed-wiring",{i for i in base if meta[i]["wiring"]!="same array"})):
        report(name,ids,*PRIMARY)
    report("inflate",base,*PRIMARY,True)
    report("union",base,*PRIMARY,False,True)
    for rank in (2,4,0):
        report(f"rank-{rank or 'end'}",base,44,250,5,rank)
    for slope,b,e in product((5,20,44,100,560),(50,250,500,1000),(1,5,10,25)):
        edges = report(f"{slope/20}/{b/1000}/{e}",base,slope,b,e,3)
        if slope>=44 and b>=250 and e>=5:
            assert edges.keys() <= primary.keys()
    report("broad+trim+clean",strict&trim&clean,560,1000,25,3,True,True,detail=True)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    synthetic()
    if len(argv)>1:
        run(argv[1])
