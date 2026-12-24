from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clocks import choices, limits, constant_rate, conflicts, required_ppm, savings, selected


def check_choices():
    # The 0.1 s, -0.1 s order permits the original choice and either constant name.
    t, d = np.array([0., 1.]), np.array([.1, -.1])
    bad = conflicts(t, *limits(d))
    assert bad.tolist() == [[False, False], [True, False]]
    assert choices(bad).astype(int).tolist() == [[0, 0], [0, 1], [1, 1]]
    h = 20/(1400-15) + .002
    for v in (-1e-9, 1e-9):
        test = np.array([h+.00005+v, -h])
        assert conflicts(t, *limits(test))[1, 0] == (v > 0)
    try:
        limits(d, depths=np.array([[20, 100], [-6, 100]]))
    except ValueError:
        pass
    else:
        raise AssertionError('Impossible depth silently clipped')
    # Clock rising and falling between three cases, with q>=.1 at both ends and q<=0 inside.
    t = np.array([0., 5000., 10000.])
    lo = np.array([.1, -.4, .1])
    hi = np.array([.2, 0, .2])
    rows = choices(conflicts(t, lo, hi))
    assert [False, True, False] in rows.tolist()
    assert required_ppm(np.array([False, True, False]), t, lo, hi) == 20
    assert [False, True, False] not in constant_rate(rows, t, lo, hi).tolist()
    assert [False, True, False] not in choices(conflicts(t, lo, hi, 19)).tolist()
    # Enumerate each small case from scratch. Check ties and cycles too.
    rng = np.random.default_rng(1573)
    for n in range(1, 9):
        for _ in range(30):
            bad = rng.random((n, n)) < .25
            np.fill_diagonal(bad, False)
            feasible = [x for x in product((0, 1), repeat=n)
                        if all(x[i] or not x[j] for i, j in zip(*np.nonzero(bad)))]
            found = choices(bad)
            assert sorted(map(tuple, found)) == feasible
            errors = rng.random((n, 2, 2))*10
            expected = [a-b for a,b in (selected(row, errors) for row in found)]
            np.testing.assert_allclose(savings(found, errors), expected, atol=1e-10)
    # A known A caller can seem impossible if its own tag marks a late echo.
    # If q=0, a direct arrival 0.03 s earlier at A is consistent with A,
    # but marking it 0.2 s late would put A outside its permitted range.
    lo, hi = limits(np.array([.03, -.17]))
    assert lo[0] < 0 < lo[1] and hi[1] > 0
    # A free abstention on an outside source keeps the full-speed error.
    e = np.array([[[2, 10], [5, 0]], [[6, 0], [3, 10]]])
    rows = choices(np.array([[False, False], [True, False]]))
    assert savings(rows, e).max() == -1
    e[:, :, 1] = e.min(axis=2)
    assert savings(rows, e).max() == 3


def check_history():
    from forecast import followed, minute, comparison, prefix
    # A later high reading, a missing target, old context and floor crossings.
    u = np.arange(12)*60.
    own = (u, np.array([10., 8., 7., 4., 3., 3., 6., 8., 10., 7., 2., 99.]), np.arange(1, 13))
    other = (u-25, np.full(12, 10.), np.arange(13, 25))
    mask = np.ones(24, bool)
    p = minute(other, own, 10, mask)
    assert p and p.depth() == p.depth(10) == 0 and p.depth(-10) == 7
    assert followed(own, 10) and not followed(own, 11)
    before = prefix(own, p.time)
    assert not followed(before, 10) and p == minute(other, before, 10, mask)
    own[1][-1], other[1][-1] = 0, 0
    assert p == minute(other, own, 10, mask)
    assert minute(prefix(other, p.time-60), own, 10, mask) is None
    assert comparison(other, own, mask, p, 590) == 3  # costs .12 vs .21 at indices 3 and 4


def check_travel():
    from travel import difference
    # B on both pulses. In 60 s one receiver comes 300 m closer at
    # constant speed. At each A receipt the separations are 600 then 300 m.
    assert 0 < difference(-.4, -.2, -1, 0, 0, 0) <= 300
    # A reversal can explain the same lag jump at fixed separation.
    assert difference(-.4, .4, 1, 0, 0, 0) <= 0
    # Worst offset endpoint has opposite signs in the two cases.
    for s in (-1, 1):
        worst = difference(-.4, .2*s, s, .03*s, .001, .001)
        for q in (-.03, 0, .03):
            assert difference(-.4, .2*s, s, q, .001, .001) >= worst


def check():
    check_travel()
    check_choices()
    check_history()
    print('Synthetic arithmetic, timing, missing-data and history checks passed')


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Checks must be enabled')
    check()
