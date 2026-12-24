"""Post hoc pair-function bounds for third-contour-plan.md. Acoustic inputs only."""
import os
for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[variable] = "1"

from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import ceil, floor, log
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace
import warnings

import numpy as np
from scipy import sparse
from scipy.optimize import linprog, OptimizeWarning


source = Path(__file__).with_name("third_contour.py")
if (not __debug__ or source.is_symlink() or source.stat().st_size > 100_000 or
        sha256(source.read_bytes()).hexdigest() !=
        "601f469af74fd9d5bbaf4160ce85dcf45ed9f8c33561f1546f8ed93df927f632"):
    raise ValueError("Check third_contour.py and enable assertions")
base = SimpleNamespace(**runpy.run_path(str(source)))
PAIRS = ((0, 1), (0, 2), (1, 2))
EPS = F(1, 10**15)


def enclose(row, calls):
    """Outward bounds for true u and Z computed from the exact decimal slots."""
    u, kernels = [], []
    with localcontext() as context:
        context.prec = 45
        for line in row.lines:
            call = calls[line]
            r = call.g2/call.g1
            u.append((r.next_minus().ln().next_minus(), r.next_plus().ln().next_plus()))
        n, d = D(2).ln(), D("1.25").ln()
        low = (n.next_minus()/d.next_plus()).next_minus()
        high = (n.next_plus()/d.next_minus()).next_plus()
        for i, j in PAIRS:
            left = (u[i][0]-u[j][1]).next_minus()
            right = (u[i][1]-u[j][0]).next_plus()
            near, far = max(left, -right, D(0)), max(abs(left), abs(right))
            p = (-(far*high).next_plus()).exp().next_minus()
            q = (-(near*low).next_minus()).exp().next_plus()
            kernels.append((F(p), min(F(1), F(q))))
    z = []
    for j in (2, 1, 0):  # respective opposite pairs for odd A, B and C
        p, q = kernels[j]
        for k, (a, b) in enumerate(kernels):
            if k != j:
                p *= 1-b
                q *= 1-a
        z.append((p, q))
    return [(F(a), F(b)) for a, b in u], z


def edges(points):
    """Keep record neighbors in each forward quadrant, sufficient for L1."""
    for sign in (-1, 1):
        y = sign*points[:, 1]
        order = np.lexsort((y, points[:, 0]))
        for pos, i in enumerate(order):
            limit = float("inf")
            for j in order[pos+1:]:
                if y[i] <= y[j] < limit:
                    limit = y[j]
                    yield min(i, j), max(i, j)


def optimize(u, z, free):
    """Variables are three heights per triple, optional rival slopes and L."""
    n = len(u)
    points = np.vstack([u[:, pair] for pair in PAIRS])
    links = sorted({(k*n+i, k*n+j) for k in range(3)
                    for i, j in edges(points[k*n:(k+1)*n])})
    a, b = np.array(links).T
    dist = np.abs(points[a]-points[b]).sum(axis=1)
    m = len(links)
    incidence = sparse.csr_matrix((np.tile([1., -1.], m),
                                   (np.repeat(np.arange(m), 2), np.ravel(links))),
                                  shape=(m, 3*n))
    slope = sparse.hstack([sparse.vstack((incidence, -incidence)),
                           sparse.csr_matrix((2*m, 2*free)), -np.tile(dist, 2)[:, None]])
    equal = sparse.hstack([sparse.eye(n)]*3 + [z[:, :2*free], np.zeros((n, 1))])
    objective = np.zeros(equal.shape[1])
    objective[-1] = 1
    with warnings.catch_warnings():
        # SciPy forwards the HiGHS thread and seed options.
        warnings.filterwarnings("ignore", "Unrecognized options detected.*", OptimizeWarning)
        result = linprog(objective, slope, np.zeros(2*m), equal, z[:, 2],
                         bounds=[(None, None)]*(len(objective)-1)+[(0, None)],
                         method="highs-ipm", options={"threads": 1, "random_seed": 3,
                         "parallel": False, "time_limit": 90., "ipm_optimality_tolerance": 1e-10,
                         "primal_feasibility_tolerance": 1e-10, "dual_feasibility_tolerance": 1e-10})
    return result, links


def integers(values, scale):
    for x in values:
        p, q = x.as_integer_ratio()
        assert scale % q == 0
        yield p*(scale//q)


def certify(u, z, result, links, free):
    """All arithmetic after conversion is integer or rational. Never trust LP status alone."""
    n = len(u)
    scale = 2**256
    coords = [list(integers(t, scale)) for t in u.T]
    za, zb, target = [list(integers(t, scale)) for t in z.T]
    heights = list(integers(result.x[:3*n], scale))
    a, b = tuple(integers(result.x[3*n:-1], scale)) if free else (0, 0)

    def distance(k, i, j):
        x, y = PAIRS[k]
        return abs(coords[x][i]-coords[x][j])+abs(coords[y][i]-coords[y][j])

    # The third function absorbs any interpolation residual. First check
    # every slope of the proposed heights on the binary coordinates.
    err = max(abs((target[i]-sum(heights[i::n]))*scale-a*za[i]-b*zb[i]) for i in range(n))
    change = F(err, scale**2)+EPS*(1+F(abs(a)+abs(b), scale))
    top, bot, smallest = 0, 1, 20*scale
    for k in range(3):
        h = heights[k*n:(k+1)*n]
        for i, j in combinations(range(n), 2):
            d = distance(k, i, j)
            smallest = min(smallest, d)
            v = abs(h[i]-h[j])
            if v*bot > d*top:
                top, bot = v, d
    assert F(smallest, scale) > 4*EPS
    upper = (F(top, bot)*smallest+2*scale*change)/(smallest-4*scale*EPS)
    assert upper < 1

    # For L <= 1, bound |a|+|b| by Cramer's rule on two row differences.
    limit = 0
    if free:
        i = min(range(n), key=lambda t: za[t]+zb[t])
        j = max(range(n), key=za.__getitem__)
        k = max(range(n), key=zb.__getitem__)
        det = (za[j]-za[i])*(zb[k]-zb[i])-(za[k]-za[i])*(zb[j]-zb[i])
        assert F(abs(det), scale**2)-8*EPS > F(1, 2)
        limit = 488

    # For any row weights summing to zero, transport their mass on each
    # pair plane. Leftover mass can always travel at most 20.
    w = list(integers(result.eqlin.marginals, scale))
    w[0] -= sum(w)
    dot = lambda col: F(abs(sum(v*t for v, t in zip(w, col))), scale**2)
    noise = EPS*F(sum(map(abs, w)), scale)
    value = dot(target)-noise-limit*(max(dot(za), dot(zb))+noise)
    residual = w*3
    costs = mass = 0
    m = len(links)
    dual = list(integers(result.ineqlin.marginals, scale))
    for t, (i, j) in enumerate(links):
        flow = dual[t+m]-dual[t]
        residual[i] -= flow
        residual[j] += flow
        mass += abs(flow)
        costs += abs(flow)*distance(i//n, i % n, j % n)
    assert all(sum(residual[k*n:(k+1)*n]) == 0 for k in range(3))
    cost = F(costs, scale**2)+4*EPS*F(mass, scale)+10*F(sum(map(abs, residual)), scale)
    lower = value/cost
    assert 0 < lower <= upper
    return lower, upper


def synthetic():
    base.synthetic()
    for levels in (2, 3):
        u = np.array(list(product(np.arange(levels)*log(1.25), repeat=3)))
        cols = [base.columns(row, (0.,)*3) for row in u]
        z = np.array([(*x[-2:], y) for x, y in cols])
        for free in (False, True):
            result, _ = optimize(u, z, free)
            if levels == 2:
                assert result.success and abs(result.fun-.125/log(1.25)) < 1e-9
            else:
                assert result.status == 2
    print("Two-level optimum and three-level impossibility passed")


def main(root):
    calls, _ = base.read(root)
    rows, _ = base.roster(calls)
    assert len(rows) == 664
    by_line = {c.line: c for c in calls}
    # Repeated use of the same two calls is distinct from seeing a new
    # pair of calls with exactly the same two ratios.
    ratios = {k: F(c.g2)/F(c.g1) for k, c in by_line.items() if c.g1 > 0}
    pooled = {}
    for i, j in PAIRS:
        known = set()
        for row in rows:
            a, b = row.lines[i], row.lines[j]
            key = ratios[a], ratios[b]
            assert key not in known
            known.add(key)
            assert pooled.setdefault(key, (a, b)) == (a, b)
    assert len(pooled) == 1511
    print("Distinct ordered pairs pooled", len(pooled), "of", 3*len(rows))
    u = np.array([r.u for r in rows])
    _, _, x, y = base.design(rows)
    z = np.column_stack((x[:, -2:], y))
    for i, row in enumerate(rows):
        ub, zb = enclose(row, by_line)
        assert all(-5 < a <= b < 5 for a, b in ub)
        assert all(0 <= a <= b <= 1 for a, b in zb)
        for v, (a, b) in zip([*u[i], *z[i]], ub+zb, strict=True):
            assert max(abs(F(v)-a), abs(F(v)-b)) < EPS
    print("Rows", len(rows), "reference slope", log(2)/log(1.25))
    for free in (False, True):
        result, links = optimize(u, z, free)
        if not result.success:
            raise RuntimeError(result.message)
        lo, hi = certify(u, z, result, links, free)
        print("Links", len(links), "rivals", free, "coefficients", result.x[3*len(rows):-1])
        print("Bounds in billionths", floor(lo*10**9), ceil(hi*10**9))


if __name__ == "__main__":
    synthetic()
    if len(sys.argv) == 2:
        main(Path(sys.argv[1]))
