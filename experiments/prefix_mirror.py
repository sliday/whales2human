"""Verify one post hoc moving-array witness. SI units except where indicated."""
from fractions import Fraction as Q
from math import sqrt
from operator import index
from itertools import zip_longest
import sys

C, US = 1450, Q(1, 10**6)
U = (Q('-5.36'), 0, 0)
LENGTHS = tuple(map(Q, '.98 1 36.56 .96 1'.split()))
# Half-angle tangents give exactly unit segment directions.
TILT = tuple(map(Q, '-.082492626365 -.073390625942 0 .071438929229 .080405038026'.split()))
POS = ('123.17379555 88.90109956 206.7898727', '-56.35614953 52.72129682 34.79453371')
REL = ('2.22220931 -1.85967308 1.83845487', '2.91356638 -1.44400919 -3.22959586')


def move(x, v, t):
    return tuple(a+b*t for a, b in zip(x, v))


def d2(a, b=(0, 0, 0)):
    return sum((x-y)**2 for x, y in zip(a, b))


def array():
    p = [(0, 0, 0)]
    for length, t in zip(LENGTHS, TILT):
        u = ((1-t*t)/(1+t*t), 2*t/(1+t*t), 0)
        p.append(move(p[-1], u, length))
        assert d2(p[-1], p[-2]) == length**2
    return p


def state(i, mirror):
    # Position relative to phone 1 at this run's first emission, water velocity.
    def vec(s):
        x, y, z = map(Q, s.split())
        return x, y, -z if i and mirror else z
    p, v = vec(POS[i]), move(U, vec(REL[i]), 1)
    assert d2(v) < Q('4.4')**2
    return p, v


def bracket(predicate):
    lo, hi = Q(-1), Q(2)
    assert not predicate(lo) and predicate(hi)
    for _ in range(50):
        mid = (lo+hi)/2
        if predicate(mid):
            hi = mid
        else:
            lo = mid
    return lo, hi


def replay(i, rows, phones, mirror):
    p, v = state(i, mirror)

    def reached(e, j, t):
        return t >= e and d2(move(p, v, e), move(phones[j], U, t)) <= (C*(t-e))**2

    first = bracket(lambda t: reached(0, 5, t))
    emissions, errors = [], []
    for row in rows:
        t0, t1 = (f+(row[5]-rows[0][5])*US for f in first)
        # Match phone 6 exactly. Subsonic motion orders both inverse endpoints.
        e0 = bracket(lambda e: not reached(e, 5, t0))[0]
        e1 = bracket(lambda e: not reached(e, 5, t1))[1]
        assert e0 < e1 < 1 and (not emissions or emissions[-1][1] < e0)
        emissions.append((e0, e1))
        residual = [(Q(0), Q(0))]
        for j in range(5):
            lag = row[j]-row[5]
            lo = (bracket(lambda t: reached(e0, j, t))[0]-t1)/US-lag
            hi = (bracket(lambda t: reached(e1, j, t))[1]-t0)/US-lag
            if not -Q('8.4') < lo <= hi < Q('8.4'):
                raise ValueError('Lag outside witness tolerance')
            residual.append((lo, hi))
        errors.append((min(l for l, _ in residual), max(h for _, h in residual)))
    return first, emissions, errors


def lead(T, eA, eB, mirror, offset):
    """Time before B's selected emission, with T the first-emission difference."""
    a, va = state(0, False)
    b, vb = state(1, mirror)

    def too_early(g, s):
        t, x, y = T[s], eA[1-s], eB[s]
        # At time t+y-g, follow B back at its water velocity. Charge the
        # farthest possible ear for early hearing and nearest for late hearing.
        r = C*(t+y-g-x) + (offset if mirror else -offset)
        return r < 0 or d2(move(a, va, x), move(move(b, U, t), vb, y-g)) > r*r

    # Wave speed exceeds all velocities. Larger T, later B and earlier A
    # increase the hearing lead, giving rigorous corners despite dependence.
    lo = bracket(lambda g: too_early(g, 0))[0]
    hi = bracket(lambda g: too_early(g, 1))[1]
    assert lo <= hi and (hi < 0 if mirror else lo > 0)
    return 1000*lo, 1000*hi


def verify(times):
    """Rows in A then B order. Six channel times in integer µs from the same origin."""
    if not __debug__ or tuple(map(len, times)) != (4, 6):
        raise ValueError('Enable assertions and supply four A then six B marks')
    groups = [[tuple(map(index, row)) for row in run] for run in times]
    assert all(len(row) == 6 for run in groups for row in run)
    phones = array()
    result = {}
    for mirror in (False, True):
        pair = [replay(i, groups[i], phones, mirror) for i in (0, 1)]
        if not mirror:
            original = pair
            errors = pair[0][2]+pair[1][2]
            print('end-to-end chord m', sqrt(d2(phones[0], phones[-1])))
            print('water speeds m/s', *(sqrt(d2(state(i, False)[1])) for i in (0, 1)))
            print('max errors us relative to 6 and pairwise',
                  float(max(max(-lo, hi) for lo, hi in errors)), float(max(hi-lo for lo, hi in errors)))
        else:
            assert pair == original
        delta = (groups[1][0][5]-groups[0][0][5])*US
        T = tuple(delta+pair[0][0][s]-pair[1][0][1-s] for s in (0, 1))
        for i, j in ((1, 1), (2, 3)):
            for offset in (0, 15):
                bounds = lead(T, pair[0][1][i-1], pair[1][1][j-1], mirror, offset)
                result[i, j, mirror, offset] = bounds
                print('A B', i, j, 'mirror', mirror, 'ear m', offset, 'lead ms', *map(float, bounds))
    return result


def synthetic():
    # Simultaneous arrival at all phones is incompatible with the fixed witness.
    try:
        verify([[(100000*k,)*6 for k in range(n)] for n in (4, 6)])
    except ValueError as exc:
        assert str(exc) == 'Lag outside witness tolerance'
    else:
        raise AssertionError('Accepted incompatible synthetic times')


class P:
    """Polynomial with exact coefficients in ascending order."""
    def __init__(self, a):
        self.v = (a,) if isinstance(a, (int, Q)) else tuple(a)
        assert self.v and all(isinstance(x, (int, Q)) for x in self.v)

    def __add__(self, q):
        if not isinstance(q, P):
            q = P(q)
        return P(a+b for a, b in zip_longest(self.v, q.v, fillvalue=0))

    __radd__ = __add__

    def __neg__(self):
        return P(-x for x in self.v)

    def __sub__(self, q):
        return self + (-q)

    def __rsub__(self, q):
        return (-self) + q

    def __mul__(self, q):
        if not isinstance(q, P):
            return P(x*q for x in self.v)
        out = [0]*(len(self.v)+len(q.v)-1)
        for i, a in enumerate(self.v):
            for j, b in enumerate(q.v):
                out[i+j] += a*b
        return P(out)

    __rmul__ = __mul__

    def at(self, x):
        p = 0
        for a in reversed(self.v):
            p = p*x+a
        return p

    def positive(self, depth=8):
        """Prove strict positivity on [-1,1] or fail. Every split covers both halves."""
        if self.v[0] > sum(abs(x) for x in self.v[1:]):
            return
        if depth <= 0 or self.v[0] <= 0:
            raise ValueError("could not certify positivity")
        for a in (-1, 1):
            self.at(P([Q(a, 2), Q(1, 2)])).positive(depth-1)


def add(x, v, t):
    return tuple(a+b*t for a, b in zip(x, v, strict=True))


def sq(x):
    return sum(a*a for a in x)


def flight(delta, u, speed):
    """Approximate flight to a moving receiver, only to propose brackets."""
    w = speed*speed-sq(u)
    dot = sum(x*y for x, y in zip(delta, u))
    return (sqrt(dot*dot+w*sq(delta))-dot)/w


def family(times, phones, U):
    """times holds absolute integer microseconds for 4 A and 6 B clicks at phones 1..6."""
    if not __debug__:
        raise ValueError("enable checks")
    times = [[[index(x) for x in row] for row in rows] for rows in times]
    phones = [tuple(map(Q, x)) for x in phones]
    U = tuple(map(Q, U))
    assert tuple(map(len, times)) == (4, 6)
    assert all(len(row) == 6 for rows in times for row in rows)
    assert len(phones) == 6 and all(len(x) == 3 and not x[2] for x in phones)
    assert len(U) == 3 and not U[2] and sq(U) < 1450**2

    z = P([0, 1])
    c = 1490+40*z
    # Position and array-relative velocity at each source's first emission.
    base = ("158.42653498 82.60213639 280.6804821 2.90427589 -3.03873539 1.95260982 "
            "-58.41606781 48.79200555 35.97654551 3.33967014 -1.28337114 -3.62912033")
    delta = ("3.35828977 -1.96690655 -2.19125899 0.06077641 -0.09945306 -0.07833692 "
             "-0.13874537 -4.23929672 -1.28510526 -0.08318701 0.42421753 -0.10370552")
    p = [Q(x)+z*Q(y) for x, y in zip(base.split(), delta.split(), strict=True)]
    X = [p[:3], p[6:9]]
    vel = [p[3:6], p[9:12]]

    def interp(fn):
        # Rational proposals only. No interpolation error assumption.
        nodes = [Q(k, 4) for k in range(-4, 5)]
        out = P(0)
        for a in nodes:
            term = P(Q(round(fn(a)*1e12), 10**12))
            for b in nodes:
                if a != b:
                    term = term*(z-b)*(1/(a-b))
            out += term
        return out

    err = Q('0.00000826')
    f = Q('0.0000000001')
    h = Q('0.000000001')
    F, E = [], []
    for idx, rows in enumerate(times):
        x, v = X[idx], vel[idx]
        water = add(v, U, 1)
        (Q('4.4')**2-sq(water)).positive()
        d = add(x, phones[5], -1)

        def approx(u, dt):
            diff = [r.at(u) for r in d]
            span = flight(diff, U, c.at(u))+dt
            vm = [r.at(u) for r in v]
            return span-flight(add(diff, vm, span), add(vm, U, 1), c.at(u))

        def sign(j, e, t, direction):
            # Positive if the wave emitted at e has passed receiver j by t.
            length = c*(t-e)
            length.positive()
            gap = add(add(x, phones[j], -1), water, e)
            (direction*(length*length-sq(add(gap, U, -t)))).positive()

        first = interp(lambda u: flight([r.at(u) for r in d], U, c.at(u)))
        F.append(first)
        for k in (-1, 1):
            sign(5, 0, first+k*f, k)
        emissions = []
        for i, row in enumerate(rows):
            dt = Q(row[5]-rows[0][5], 1000000)
            e = interp(lambda u: approx(u, dt)) if i else P(0)
            if i:
                (e-emissions[-1]-2*h).positive()
            emissions.append(e)
            t = first+dt
            for k in (-1, 1):
                # Bracket emission using the exact phone 6 anchor, then all five lags.
                sign(5, e-k*h, t-k*f, k)
                for j in range(5):
                    obs = Q(row[j]-row[5], 1000000)
                    sign(j, e+k*h, t+obs+k*(err-f), k)
        E.append(emissions)

    T = Q(times[1][0][5]-times[0][0][5], 1000000)+F[0]-F[1]
    for i, j in [(0, 0), (1, 2)]:
        for k in (-1, 1):
            # k=+1 heard >2 ms early. k=-1 reflected, heard >2 ms late.
            t = T-k*(2*f)
            ea = E[0][i]+k*h
            eb = E[1][j]-k*h
            g = k*Q('0.002')
            a = add(X[0], add(vel[0], U, 1), ea)
            b = add(add(X[1], U, t), add(vel[1], U, 1), eb-g)
            length = c*(t+eb-ea-g)-15*k
            length.positive()
            (k*(length*length-sq(add(b[:2]+(k*b[2],), a, -1)))).positive()
    print("All speeds 1450 through 1530 verified")


def polynomial_checks():
    z = P([0, 1])
    u = z-Q(1, 3)
    (u*u+Q(1, 1000)).positive()
    for poly in (u*u, u*u-Q(1, 1000), 1-z):
        try:
            poly.positive()
        except ValueError:
            continue
        raise AssertionError("incorrect strict sign")


def observe(root):
    """Repeat the frozen search and add the other three phones after scoring."""
    from hashlib import sha256
    from pathlib import Path
    from runpy import run_path
    from types import SimpleNamespace
    import numpy as np

    name = Path(__file__).with_name('prefix_phones.py')
    pin = 'e106b737700fd3ae729658c8a1f630a43dffe7fbcaaf36a1b058686380659256'
    if (name.is_symlink() or not name.is_file() or name.stat().st_size>20000
            or sha256(name.read_bytes()).hexdigest()!=pin):
        raise ValueError('Check companion source')
    w = SimpleNamespace(**run_path(str(name)))
    w.check(root)
    times,directions = w.catalog(root)
    n = (60-w.OFFSET)*w.FS*12
    raw = sys.stdin.buffer.read(n+1)
    if len(raw)!=n or sha256(raw).hexdigest()!=(
            'bfa6871aa4d353ff81fb86652ae425bdcaa0e99f6bb156c5628d6a1500df1d55'):
        raise ValueError('Decode final 23 s as six-channel little-endian 16-bit PCM')
    signal = np.frombuffer(raw,'<i2').reshape(-1,6)
    audio = [w.filter_audio(signal[:,j]) for j in range(6)]
    held = [audio[j] for j in (0,1,5)]
    runs = []
    for k in (420,421):
        run = []
        d = directions[k]
        for j,t in enumerate(times[k]):
            ok,u,long,short,*_ = w.test_mark(held,t,d)
            assert ok
            picks = []
            for ch,pos in enumerate((0,.98,1.98,38.54,39.50)):
                # Match 1,4,5 to 6. Match 2,3 to 1. No threshold on extra phones.
                i = 0 if ch in (1,2) else 5
                ref = picks[0] if i==0 else u
                center = ref+round(d*(pos if i==0 else pos-40.50)/-36.56)
                a = audio[i][ref-w.FRAME:ref+w.FRAME]
                pick,r,gap = w.match(a,audio[ch],center,750 if ch==0 else 160)
                picks.append(pick)
                print('match',k,j+1,ch+1,i+1,'us',2*(pick-ref),'r',round(r,4),
                      'margin',round(gap,4))
            assert picks[0]==u+w.projection(d)[1]+long
            assert picks[1]==picks[0]+w.projection(d)[2]+short
            run.append(tuple(2*v for v in picks+[u]))
        runs.append(run)
    a,b = runs
    print('2 minus 1 us', [x[1]-x[0] for x in b[:3]])
    for i,j in [(1,0),(1,1),(2,2),(2,3)]:
        print('A minus B at phone 1 us',i+1,j+1,a[i][0]-b[j][0])
    print('B2 minus A1 at phone 6 us',b[1][5]-a[0][5])
    return runs


if __name__=='__main__':
    from pathlib import Path
    if not __debug__:
        raise ValueError('Run without optimization')
    synthetic()
    polynomial_checks()
    if len(sys.argv)>1:
        times = observe(Path(sys.argv[1]))
        verify(times)
        family(times,array(),U)
