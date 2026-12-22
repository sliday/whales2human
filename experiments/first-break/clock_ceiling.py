"""Exact in-sample ceilings for forced choices on a fixed set of recorded windows."""
from collections import Counter, defaultdict, deque
from fractions import Fraction
from itertools import pairwise
from math import lcm


def fixed_votes(blocks, votes, history):
    sizes = Counter(blocks)
    return sum(Fraction(abs(int(v)-int(p)), 2*sizes[b]*len(sizes))
               for b, v, p in zip(blocks, votes, history))


def affine(t, d, weights):
    """Sweep cutoffs just below each pivot, one ordering change at a time."""
    best = max(0, sum(weights))
    for ti, di in zip(t, d):
        changes = defaultdict(int)
        score = 0
        for tj, dj, w in zip(t, d, weights):
            if tj > ti or (tj == ti and dj >= di):
                score += w
            if tj != ti:
                changes[Fraction(dj-di, tj-ti)] += -w if tj > ti else w
        best = max(best, score)
        for slope in sorted(changes):
            score += changes[slope]
            best = max(best, score)
    return best-sum(w for w in weights if w < 0)


def cut(weights, edges):
    """Minimum loss with directed implications, checked against its flow."""
    n = len(weights)
    source, sink = n, n+1
    graph = [defaultdict(int) for _ in range(n+2)]
    limit = sum(map(abs, weights))+1
    for i, w in enumerate(weights):
        if w > 0:
            graph[source][i] = w
        else:
            graph[i][sink] = -w
    for i, j in edges:
        graph[i][j] += limit
    flow = 0
    while True:
        parent = {source: None}
        todo = deque([source])
        while todo and sink not in parent:
            u = todo.popleft()
            for v, cap in graph[u].items():
                if cap and v not in parent:
                    parent[v] = u
                    todo.append(v)
        if sink not in parent:
            break
        amount = limit
        v = sink
        while v != source:
            u = parent[v]
            amount = min(amount, graph[u][v])
            v = u
        flow += amount
        v = sink
        while v != source:
            u = parent[v]
            graph[u][v] -= amount
            graph[v][u] += amount
            v = u
    if flow >= limit:
        return flow, None
    lost = {i for i, w in enumerate(weights) if (w > 0) != (i in parent)}
    if sum(abs(weights[i]) for i in lost) != flow or any(i in parent and j not in parent for i, j in edges):
        raise ValueError("cut and flow disagree")
    return flow, set(parent)


def bounded(t, d, weights, ppm):
    edges = [(i, j) for i, a in enumerate(weights) if a > 0 for j, b in enumerate(weights)
             if b < 0 and (d[j]-d[i])*1_000_000 >= ppm*abs(t[i]-t[j])]
    return sum(map(abs, weights))-cut(weights, edges)[0], edges[:1]


def scaled(values):
    ratios = [float(v).as_integer_ratio() for v in values]
    scale = max(q for _, q in ratios)
    return [p*(scale//q) for p, q in ratios]


def compare(cases, detail=False):
    sizes = Counter(b for _, b, *_ in cases)
    unit = lcm(*sizes.values())
    total = unit*len(sizes)
    stamps = scaled([s.time for _, _, s, _, _ in cases]+[s.lag for _, _, s, _, _ in cases])
    t, d = stamps[:len(cases)], stamps[len(cases):]
    w = [y*(unit//sizes[b]) for _, b, _, y, _ in cases]
    earlier = Fraction(total+sum(v*case[-1] for v, case in zip(w, cases)), 2*total)
    results = [earlier, Fraction(affine(t, d, w), total)]
    for ppm in (50, 100):
        correct, first = bounded(t, d, w, ppm)
        results.append(Fraction(correct, total))
        if detail:
            print("drift", ppm, "first conflict", [(cases[i][0], cases[j][0]) for i, j in first],
                  "minimum loss", 1-results[-1])
    return results


def analyze(day, name, rows, seeds):
    cases = [(i, b, s, 1 if c > d else -1, int(a > z)-int(a < z))
             for (i, b, a, z, c, d, complete, *_), s in zip(rows, seeds) if complete and c != d]
    blocks = sorted({case[1] for case in cases})
    if not cases:
        print(day, name, "no decisive targets")
        return
    constrained(day, name, rows, seeds)
    results = compare(cases, True)
    print(day, name, "ceiling", len(cases), len(blocks), "history affine 50 100", *results)
    print("percent", *(round(float(r)*100, 5) for r in results))
    if day == 241 and len(blocks) > 1:
        gains = []
        for b in blocks:
            hist, *best = compare([case for case in cases if case[1] != b])
            gains.append([float(r-hist)*100 for r in best])
        for kind, values in zip(("affine", "50", "100"), zip(*gains)):
            print("drop gain points", kind, min(values), max(values))


def physical(t, d, z, w, ppm, mode, unit):
    """Minimum cut. Source side means A. Check a full rate-limited trajectory in integer units."""
    n = len(t)
    speed = ppm*unit//1_000_000
    radius = [max(0 if mode == "depth" else unit//50,
                  0 if mode == "margin" else (v-30*unit)//1500) for v in z]
    low = [v+r for v, r in zip(d, radius)]  # B needs f >= low
    high = [v-r for v, r in zip(d, radius)]  # A needs f <= high
    anchor = 42000*unit
    bound = [unit+speed*abs(v-anchor)//unit for v in t]
    edges = [(i, n+1) for i in range(n) if high[i] < -bound[i]]
    edges.extend((n, i) for i in range(n) if low[i] > bound[i])
    edges.extend((i, j) for i in range(n) for j in range(n)
                 if i != j and (low[j]-high[i])*unit > speed*abs(t[i]-t[j]))
    loss, side = cut(w, edges)
    if side is None:
        return None
    floors = [(anchor, -unit)]+[(t[j], low[j]) for j in range(n) if j not in side]
    path = sorted((s, max(v-speed*abs(s-u)//unit for u, v in floors)) for s in [*t, anchor])
    f = dict(path)
    if abs(f[anchor]) > unit or any(abs(v-u)*unit > speed*(b-a) for (a, u), (b, v) in pairwise(path)):
        raise ValueError("invalid clock trajectory")
    if any(f[s] > high[i] if i in side else f[s] < low[i] for i, s in enumerate(t)):
        raise ValueError("clock violates assigned sign")
    return 1-Fraction(loss, sum(map(abs, w)))


def constrained(day, name, rows, seeds):
    def frac(x):
        return Fraction(float(x))

    # Multiples of 1500 and one million after scaling every input.
    unit = 3_000_000*lcm(*(frac(v).denominator for s in seeds for v in (s.time, s.lag, s.depth)))
    if day == 248 and name == "main":
        slopes = [abs((frac(a.lag)-frac(b.lag))/(frac(a.time)-frac(b.time)))
                  for a, b in pairwise(seeds)]
        if slopes:
            print("248 max adjacent lag slope ppm", float(max(slopes)*1_000_000))
    answers = [(b, (int(c > d)-int(c < d))*ok) for _, b, _, _, c, d, ok, *_ in rows]
    sizes = Counter(b for b, ans in answers if ans)
    if not sizes:
        return
    scale = lcm(*sizes.values())
    weights = [ans*(scale//sizes[b]) if ans else 0 for b, ans in answers]
    before = [int(a > b)-int(a < b) for _, _, a, b, *_ in rows]
    raw = [[int(frac(v)*unit) for v in (s.time, s.lag, s.depth)]+[w, pre]
           for s, w, pre in zip(seeds, weights, before)]

    def solve(keep, ppm, mode):
        t, d, z, w, pre = zip(*(raw[i] for i in keep))
        best = physical(t, d, z, w, ppm, mode, unit)
        prior = (1+Fraction(sum(a*b for a, b in zip(w, pre)), sum(map(abs, w))))/2
        return best, prior

    for ppm in (50, 100):
        for mode in ("depth", "margin", "joint"):
            best, prior = solve(range(len(rows)), ppm, mode)
            print("physical", day, name, ppm, mode, "maximum", best, "gain points",
                  None if best is None else float((best-prior)*100))
        if day == 241 and len(sizes) > 1:
            gains = []
            for block in sizes:
                fit, ref = solve([i for i, (b, _) in enumerate(answers) if b != block], ppm, "joint")
                if fit is not None:
                    gains.append(float((fit-ref)*100))
            print("joint deletions", ppm, len(gains), (min(gains), max(gains)) if gains else None)
