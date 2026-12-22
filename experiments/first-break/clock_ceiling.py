"""Exact in-sample ceilings for forced choices on a fixed set of recorded windows."""
from collections import Counter, defaultdict, deque
from fractions import Fraction
from math import lcm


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


def cover(weights, edges):
    """Minimum lost weight by a capacitated bipartite cut, checked against its flow."""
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
        graph[i][j] = limit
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
    lost = {i for i, w in enumerate(weights) if (w > 0) != (i in parent)}
    if sum(abs(weights[i]) for i in lost) != flow or any(i not in lost and j not in lost for i, j in edges):
        raise ValueError("cut and flow disagree")
    return flow


def bounded(t, d, weights, ppm):
    edges = [(i, j) for i, a in enumerate(weights) if a > 0 for j, b in enumerate(weights)
             if b < 0 and (d[j]-d[i])*1_000_000 >= ppm*abs(t[i]-t[j])]
    return sum(map(abs, weights))-cover(weights, edges), edges[:1]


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
