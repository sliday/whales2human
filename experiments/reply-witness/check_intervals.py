"""Adversarial check of probability feasibility on half-open windows.
Python 3.12, NumPy, SciPy. This file has no dependence on the audit programs.
"""
from itertools import product
import numpy as np
from scipy.optimize import linprog

def all_answers(e, h):
    # An interval (left,right] has constant membership between consecutive endpoints,
    # and its atoms include the endpoint on the right.
    atom_masks = {sum(1 << j for j, start in enumerate(e) if start < a <= start+h)
                  for a in np.unique(np.r_[e,e+h])}
    worlds = {0}
    for hit in atom_masks:
        worlds |= {w | hit for w in worlds}
    return np.array([[(w >> i) & 1 for i in range(len(e))] for w in sorted(worlds)], dtype=int)


def supports(q, blocks):
    for i,k in blocks:
        if np.maximum(q[i:k] - q[i+1:k+1], 0).sum() > q[i] + 1.e-10:
            return False
    return True


def circular_descent(n, blocks, worlds, m=3):
    # Integer-scaled probabilities / m.
    q = np.indices((m+1,)*n).reshape(n,-1).T
    mask = np.ones(len(q), bool)
    for i,k in blocks:
        variation = np.maximum(q[:,i:k]-q[:,i+1:k+1],0).sum(axis=1)
        mask &= variation <= q[:,i]
    # Without using the theorem determine which vectors are sums of m possible configurations.
    weights = (m+1) ** np.arange(n-1,-1,-1)
    valid = worlds @ weights
    achievable = np.array([0])
    for _ in range(m):
        table = np.zeros(len(q), bool)
        table[achievable[:,None]+valid] = True
        achievable = np.flatnonzero(table)
    assert np.array_equal(np.flatnonzero(mask),achievable)
    # Direct test of proposed circle sampler at boundaries. U ranges over 1/m,...,1.
    q = q[mask]
    L = np.zeros_like(q)
    L[:,1:] = np.maximum(q[:,:-1]-q[:,1:],0).cumsum(axis=1)
    hits = (np.arange(m)[:,None,None] - L[None,:,:]) % m < q
    # Residue k corresponds to point k+1 on circle with circumference m.
    assert np.array_equal(hits.sum(axis=0),q)
    assert np.isin(hits @ weights, valid).all()
    return len(mask),len(achievable)


def run():
    total_grid = valid_grid = total_worlds = graphs = 0
    for n in range(1,7):
        seen = set()
        h = 5
        for gaps in product(range(1,h+2), repeat=n-1):
            e = np.r_[0, np.cumsum(gaps)].astype(int)
            blocks = tuple((i,k) for i in range(n) for k in range(i+1,n) if e[k]-e[i] <= h)
            if blocks in seen:
                continue
            seen.add(blocks)
            graphs += 1
            w = all_answers(e,h)
            total_worlds += len(w)
            num, valid = circular_descent(n,blocks,w)
            total_grid += num
            valid_grid += valid
        print(n, 'topologies',len(seen),'cumulative',graphs,total_worlds,total_grid,valid_grid,flush=True)
    # LP over all realizable configurations: no assumptions on number of mixtures.
    rng = np.random.default_rng(429)
    feasible = 0
    for i in range(1200):
        n = int(rng.integers(3,10))
        h = int(rng.integers(2,15))
        e = np.r_[0, np.cumsum(rng.integers(1,1+h//2+(i%2)*h,size=n-1))]
        w = all_answers(e,h)
        q = rng.random(n) if i%3 else rng.dirichlet(np.ones(len(w))) @ w
        blocks = [(a,b) for a in range(n) for b in range(a+1,n) if e[b]-e[a]<=h]
        ans = linprog(np.zeros(len(w)),A_eq=np.column_stack((w,np.ones(len(w)))).T,
                      b_eq=np.r_[q,1],method='highs')
        assert ans.status in (0,2), ans
        assert ans.success == supports(q,blocks), (i,e,h,q)
        feasible += int(ans.success)
    print('LP',1200,feasible,1200-feasible)


if __name__=='__main__':
    run()
