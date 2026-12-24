"""Exact synthetic checks for three contour positions. Standard library only."""
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product

LEVELS = range(3)
GRID = tuple(product(LEVELS, repeat=3))
EDGES = tuple(combinations(LEVELS, 2))
GAPS = ((369, 369), (328, 410), (288, 450))  # ms


def odd(x, y, z):
    """Inputs are K_BC, K_AC, K_AB in order."""
    return x*(1-y)*(1-z), y*(1-x)*(1-z), z*(1-x)*(1-y)


def kernel(a, b):
    return F(1, 2**abs(a-b))


Z = {(a, b, c): odd(kernel(b, c), kernel(a, c), kernel(a, b))
     for a, b, c in GRID}


def cube(a, b, c):
    return {p: (-1)**i.bit_count() for i, p in enumerate(product(a, b, c))}


def sharp(turn):
    pos = "002 220 010 100 212 122".split()
    neg = "000 222 012 102 210 120".split()
    return {tuple(map(int, s[turn:]+s[:turn])): 1 if s in pos else -1
            for s in pos + neg}


def flip(w):
    return {p: -v for p, v in w.items()}


lo, wide, hi = combinations(LEVELS, 2)
EIGHT = cube(lo, hi, hi), flip(cube(lo, wide, lo)), flip(cube(lo, lo, hi))
TWELVE = tuple(sharp(i) for i in [2, 1, 0])


def support(trades):
    return sorted(set().union(*trades))


def effect(w):
    """Each oriented pair has identical signed margins in both arms."""
    assert all(sum(v for p, v in w.items() if (p[i], p[j]) == key) == 0
               for i, j in EDGES for key in product(LEVELS, repeat=2))
    return tuple(sum(v*Z[p][k] for p, v in w.items()) for k in LEVELS)


def geometry():
    for i, (a, b) in enumerate(GAPS):
        assert a+b == 738 and F(b, a) == F(5, 4)**i
    # B is the middle. Both sides are bivariate polynomials of
    # individual degree at most two, so this grid proves the identity.
    for x, y in product([F(0), F(1, 2), F(1)], repeat=2):
        a, b, c = odd(y, x*y, x)
        assert a+c-b == x+y-3*x*y+(x*y)**2
    signs = {}
    for p in GRID:
        a, b, c = p
        d = abs(a-b)
        k = kernel(a, b)
        h = (1, -5, -7)[d]
        assert h == (16*k*k+12*k-25)/3
        residual = 32*Z[p][2] - h - 4*abs(a-c) - 4*abs(b-c)
        assert abs(residual) == 1
        exceptional = d == 2 and c == 1
        assert 16*sum(Z[p][:2]) == (0, 4, 9)[d] - 3*exceptional
        if exceptional:
            assert residual == 1
        else:
            signs[p] = residual
        if p in TWELVE[2]:
            assert residual == TWELVE[2][p]
    # The rival-sum identity eliminates 021 and 201 for a maximizer.
    # A sign-compatible zero margin cannot contain one sign alone.
    while True:
        before = len(signs)
        for i, j in EDGES:
            for key in product(LEVELS, repeat=2):
                block = [p for p in signs if (p[i], p[j]) == key]
                if len({signs[p] for p in block}) == 1:
                    for p in block:
                        del signs[p]
        if len(signs) == before:
            break
    assert signs == TWELVE[2]
    for trades, value in [(EIGHT, F(3, 16)), (TWELVE, F(3, 8))]:
        for j, w in enumerate(trades):
            assert effect(w) == tuple(value*(i == j) for i in LEVELS)
    assert support(EIGHT) == [p for p in GRID if p[0] != 2 and p[1:] != (1, 0)]
    assert support(TWELVE) == [p for p in GRID if p.count(1) <= 1]
    viable = []
    for ranges in product([lo, wide, hi], repeat=3):
        a, b, c = effect(cube(*ranges))
        if a == b == 0 and c:
            assert abs(c) == F(3, 16)
            viable.append(ranges)
    assert len(viable) == 4
    print("C-isolating cubes", viable)


def minimum_sizes():
    # A nonzero slice needs at least four occupied cells. With fewer
    # than eight edges only one connected component can contain cycles.
    def max_dimension(e):
        if e >= 8:
            return e  # conservative, the largest slice can be omitted
        return max(n-a-b+1 for n in range(4, e+1)
                   for a, b in product(range(2, n), repeat=2)
                   if a+b <= n <= a*b)

    # Deleting any one slice preserves dimension since the sum is zero.
    for count in range(2, 4):
        for sizes in combinations_with_replacement(range(4, 12), count):
            if sum(sizes) < 16:
                assert sum(sizes) >= 8
                assert sum(max_dimension(s) for s in sizes[:-1]) <= 2


def projection(rows):
    """Exact orthogonalization of pair indicators and both rivals."""
    basis = []

    def dot(u, v):
        return sum(x*y for x, y in zip(u, v))

    def remove(v):
        for u in basis:
            alpha = dot(u, v)/dot(u, u)
            v = [x-alpha*y for x, y in zip(v, u)]
        return v

    def add(v):
        r = remove(v)
        if any(r):
            basis.append(r)

    for i, j in EDGES:
        for key in product(LEVELS, repeat=2):
            add([F((p[i], p[j]) == key) for p in rows])
    rank = len(basis)
    for k in [0, 1]:
        add([Z[p][k] for p in rows])
    r = remove([Z[p][2] for p in rows])
    mse = dot(r, r)/len(rows)
    print("cells", len(rows), "pair rank", rank, "with rivals", len(basis),
          "mean square", mse)
    return rank, len(basis), mse


def bounds(trades, q):
    """Exact rational lower bounds on worst-cell error for per-mark radius q ms."""
    beta = F(25, 8)
    assert F(5, 4)**25 > 2**8
    delta = 2*F(q)
    assert 0 <= delta < min(min(p) for p in GAPS)
    dev = [delta/(a-delta)+delta/(b-delta) for a, b in GAPS]
    tempo = delta/(738-delta)

    def k(i, j):
        r = beta*(dev[i]+dev[j])
        assert r < 1
        return kernel(i, j)*(1-r), min(F(1), kernel(i, j)/(1-r))

    def interval(p, j):
        x, y, z = p[j], p[(j+1) % 3], p[(j+2) % 3]
        a, b = k(y, z)
        c, d = k(x, z)
        e, f = k(x, y)
        return a*(1-d)*(1-f), b*(1-c)*(1-e)

    margins, costs = [], []
    for i, w in enumerate(trades):
        assert all(abs(v) == 1 for v in w.values())
        lo, hi = [], []
        for j in LEVELS:
            lo.append(sum(v*interval(p, j)[int(v < 0)] for p, v in w.items())/len(w))
            hi.append(sum(v*interval(p, j)[int(v > 0)] for p, v in w.items())/len(w))
        margins.append(lo[i]-sum(max(abs(lo[j]), abs(hi[j])) for j in LEVELS if j != i))
        costs.append(sum(2*(dev[p[a]]+dev[p[b]]+2*tempo)
                         for p in w if w[p] > 0 for a, b in EDGES)/len(w))
    return tuple(max(F(0), min(margins)-L*max(costs)) for L in (beta/2, beta))


def balance():
    """Exhaust disjoint arms equally representing all levels in each slot."""
    def matrices(k):
        span = range(-k//2, k//2+1)
        for a, b, c, d in product(span, repeat=4):
            t = (a, b, -a-b, c, d, -c-d, -a-c, -b-d, a+b+c+d)
            if sum(map(abs, t)) == k:
                yield t

    for k, expected in [(4, 0), (6, 24), (8, 0), (10, 0), (12, 264)]:
        choices = set(matrices(k))
        count, best = 0, F(0)
        for a, b in product(choices, repeat=2):
            c = tuple(-x-y for x, y in zip(a, b))
            if c not in choices:
                continue
            w = {(i, j, h): v[3*i+j] for i, j in product(LEVELS, repeat=2)
                 for h, v in enumerate([a, b, c]) if v[3*i+j]}
            if any(sum(abs(v) for p, v in w.items() if p[m] == t) != k
                   for m in [0, 1] for t in LEVELS):
                continue
            count += 1
            x, y, z = effect(w)
            if not x and not y:
                best = max(best, abs(z)/(3*k))
        assert count == expected and best == (F(1, 64) if k == 12 else 0)
        print("per arm", 3*k//2, "balanced trades", count, "best C margin", best)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so checks are active.")
    geometry()
    minimum_sizes()
    assert projection(sorted(EIGHT[2])) == (7, 7, F(3, 128)**2)
    assert projection(sorted(TWELVE[2])) == (11, 11, F(1, 32)**2)
    assert projection(support(EIGHT)) == (13, 15, F(9, 32768))
    assert projection(support(TWELVE)) == (16, 18, F(3, 5120))
    assert projection(GRID) == (19, 21, F(1, 1920))
    balance()
    for trades in (EIGHT, TWELVE):
        print(len(support(trades)), "cells, radius ms, error at L=25/16 and 25/8")
        for q in ["0", "1/60", ".05", ".1", ".15", ".25", ".50"]:
            result = bounds(trades, q)
            if q == "0":
                assert result == (F(3, 128) if trades == EIGHT else F(1, 32),)*2
            print(q, *(f"0.{v*100000 // 1:05d}" for v in result))
