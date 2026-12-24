"""One emitter and two paths. Inputs from prefix_mirror.observe, in microseconds."""
from fractions import Fraction as Q
from itertools import combinations
from math import acos, degrees, sqrt
from operator import index

ROWS = ('abcd', '123456')
C, US = 1450, Q(1, 10**6)


def possible(gap, e):
    """Common positive emission interval, both endpoint speeds at most 10 m/s."""
    return min(gap)+2*e > 0 and 72**2*(max(gap)-2*e) <= 73**2*(min(gap)+2*e)


def differences(t, i, j):
    return [v-u for u, v in zip(t[i], t[j])]


def forced(t, e):
    # A conflict forbids the same route even allowing either temporal order.
    edges = []
    for i, j in combinations(t, 2):
        if not any(possible(differences(t, a, b), e) for a, b in [(i,j),(j,i)]):
            assert i.isdigit() != j.isdigit()
            edges.append((i, j))
    seen = {'a'}
    for _ in t:
        for i, j in edges:
            if i in seen or j in seen:
                seen.update((i,j))
    assert seen == set(t)  # connected bipartite graph forces the rows up to a swap
    return len(edges)


def best(t, e):
    # The within-row orders survive the timestamp errors.
    for row in ROWS:
        for i, j in zip(row, row[1:]):
            assert min(differences(t, i, j)) > 2*e
    for m in range(4, 0, -1):
        pool = []
        for direct, echo in (ROWS, ROWS[::-1]):
            for x in combinations(direct, m):
                for y in combinations(echo, m):
                    links = list(zip(x, y))
                    if any(min(differences(t, a, b)) < -2*e for a, b in links):
                        continue
                    if all(possible(differences(t, a, c)+differences(t, b, d), e)
                           for (a,b), (c,d) in combinations(links, 2)):
                        pool.append(' '.join(a+b for a,b in links))
        if pool:
            return sorted(pool)
    return []


def vec(s):
    return tuple(map(Q, s.split()))


def move(x, v, t):
    return tuple(a+b*t for a,b in zip(x,v))


def dot(x, y):
    return sum(a*b for a,b in zip(x,y))


def array():
    # Same illustrative bend and tow as prefix_mirror. Axis 2 points down.
    lengths = vec('.98 1 36.56 .96 1')
    tilt = vec('-.082492626365 -.073390625942 0 .071438929229 .080405038026')
    phones = [(0,0,0)]
    for length, h in zip(lengths, tilt):
        u = ((1-h*h)/(1+h*h), 2*h/(1+h*h), 0)
        assert dot(u,u) == 1
        phones.append(move(phones[-1], u, length))
    return phones


# Tolerance (us), source and its image at t=0 (m), source velocity (m/s),
# and emission groups with emission times (s). Alphabetic marks are direct.
# Time zero is the observed first 420 arrival on phone 6.
SCENES = [
    (180, '201.780118 124.898839 375.789784', '-821.172355 104.98247 697.318195',
     '-1.765071 -.583438 -3.541768', 'a4 1 2 b 3 c6 5 d',
     '-.29584629 -.66303765 -.54454135 -.05221901 -.41767849 .14746782 -.06812564 .34186268'),
    (4700, '176.205151 50 -336.49365', '-766.947902 50 657.488901',
     '0 0 0', 'a4 1 2 b5 3 c6 d',
     '-.24960253 -.61311798 -.49479476 -.01441512 -.36811808 .19279411 .38324474'),
    (510, '85.152531 82.469312 117.055591', '-201.081261 91.306117 161.53554',
     '1.692259 -1.291577 -3.386456', 'a1 2 b3 4 c 5 d 6',
     '-.10384086 .01404106 .1402088 .26217572 .33912816 .48969308 .53337671 .70502375')]


def witness(t, e, source, image, speed, groups, emission):
    a, b, v = map(vec, (source, image, speed))
    n = move(a,b,-1)
    mid = move(b,n,Q(1,2))
    w = move(v,n,-2*dot(n,v)/dot(n,n))
    phones, u = array(), vec('-5.36 0 0')
    assert dot(w,w) == dot(v,v) <= 4**2 and dot(u,u) < 100

    def side(x):
        return dot(move(x,mid,-1),n)

    # Linear trajectories on the same side of one fixed reflecting plane.
    for z in (-1, 2):
        assert side(move(a,v,z)) > 0 and move(a,v,z)[1] > 0 and move(b,w,z)[1] > 0
        assert all(side(move(p,u,z)) > 0 and p[1] > -1 for p in phones)
    s = vec(emission)
    assert len(set(s)) == len(s) == len(groups.split())
    assert sorted(''.join(groups.split())) == sorted(t)
    for group, r in zip(groups.split(), s):
        assert -1 < r < 1
        for key in group:
            y = move(a,v,r) if key.isalpha() else move(b,w,r)
            for p, stamp in zip(phones,t[key]):
                # Subsonic receiver ensures a unique arrival.
                def reached(z):
                    d = move(move(p,u,z),y,-1)
                    return z >= r and dot(d,d) <= (C*(z-r))**2
                lo, hi = (stamp-e)*US, (stamp+e)*US
                assert -1 < lo < hi < 2 and not reached(lo) and reached(hi)
    length = sqrt(dot(n,n))
    print('fit us', e, 'speed', sqrt(dot(v,v)), 'plane normal', [x/length for x in n],
          'inclination deg', degrees(acos(abs(n[1])/length)),
          'normal distances m', [side(p)/length for p in [phones[0],phones[-1]]])


def parallel(t):
    """Exclude any sequence of direct rays or images in parallel planes.

    Pick a common receiver epoch halfway between A3's observed arrivals.
    r is the mean distance to the two endpoints frozen at this epoch.
    See prefix-geometry.md for the signed projection inequality.
    """
    a1,a6,b1,b6 = [t[i][j]*US for i in ('c','4') for j in (0,5)]
    T = (a1+a6)/2
    P, v = Q('40.50'), 10
    for us,h in ((250,'15.92'), (1000,'13.76'), (5000,'2.24')):
        e,H = us*US,Q(h)
        # Even with error, T lies between A's two arrivals.
        assert a6+e<T<a1-e and b1<b6-2*e
        A = (C-v)*(a1-a6-2*e)
        M = abs(b1-T)+abs(b6-T)+2*e
        B = C*(b6-b1-2*e)-v*M
        # Absolute error in the sum of the two frozen mean ranges.
        err = v*(a1-a6+2*e+M)/2
        fixed = v*(abs((b1+b6)/2-T)+2*e+err/C)
        # Required tangential separation exceeds what the source can cover.
        assert A>H+P*v/C and B>H+P*v/C
        assert (B-H-P*v/C)*B/2>P*fixed
        print('per pick us',us,'excluded normal span m up to',h,
              'opposite projections m',float(A),float(B),'constant m',float(fixed))


def verify(times):
    if not __debug__:
        raise ValueError('Run without optimization')
    assert [len(row) for row in times] == [4,6]
    origin = index(times[0][0][5])
    t = {i: tuple(index(x)-origin for x in p)
         for row, run in zip(ROWS,times) for i,p in zip(row,run)}
    assert all(len(p) == 6 for p in t.values())
    parallel(t)
    for e in (250,1000,5000):
        pool = best(t,e)
        assert pool == (['a1 b3','a2 b4','a4 c6'] if e < 5000 else ['a4 b5 c6'])
        for j in range(6):
            assert best({i:(p[j],) for i,p in t.items()},e) == pool
        print('us', e, 'edges', forced(t,e), 'candidates', pool,
              'missing at least', 10-2*len(pool[0].split()))
    for scene in SCENES:
        witness(t,*scene)


if __name__=='__main__':
    from hashlib import sha256
    from pathlib import Path
    from runpy import run_path
    import sys
    if not __debug__:
        raise ValueError('Run without optimization')
    assert possible([518,506,526],5)
    assert not possible([518,506,526],0)
    if len(sys.argv)>1:
        name = Path(__file__).with_name('prefix_mirror.py')
        pin = '605627b1b2a3eb2d1e1b0c2a9243eb8632cb57ae88d4d3fa630102c852827672'
        if (name.is_symlink() or not name.is_file() or name.stat().st_size>40000
                or sha256(name.read_bytes()).hexdigest()!=pin):
            raise ValueError('Check companion source')
        m = run_path(str(name))
        assert m['array']()==array()
        verify(m['observe'](Path(sys.argv[1])))
