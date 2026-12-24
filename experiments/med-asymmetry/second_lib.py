# Second, independent program: shared pieces. Standard library only. Written from plan.md alone.
# Called as: script.py INPUT.csv OUTPUT_FOLDER [step ...]
import csv, hashlib, io, re, math, os, sys
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction as F
from itertools import combinations

SRC = sys.argv[1]
SHA = '67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71'
OUT = os.path.join(sys.argv[2], '')
MERGED = {'Zak', 'Zante', 'Zakpylos', 'Pylos'}
NAMES = set('Antikythira Bestend Casper Chromo Falasa Ippolyti Keri Kythira Lakon Palaio Pylos '
            'Veneti Zak Zakpylos Zante'.split())
WEST_TYPES, EAST_TYPES = {33, 41, 43}, {47, 49, 82}

def stop(msg):
    raise SystemExit('STOP: ' + msg)

def load():
    raw = open(SRC, 'rb').read()
    got = hashlib.sha256(raw).hexdigest()
    if got != SHA: stop('SHA-256 is ' + got)
    rows = list(csv.DictReader(io.StringIO(raw.decode('utf-8'))))
    if len(rows) != 5291: stop(f'{len(rows)} rows')
    by = defaultdict(list)
    for r in rows: by[int(r['grpvar'])].append(r)
    reps = {}
    for g, rs in sorted(by.items()):
        if len(rs) < 25: continue
        one = lambda c: next(iter({r[c] for r in rs})) if len({r[c] for r in rs}) == 1 else stop(f'{c} varies in {g}')
        days = [date(int(r['year']), int(r['month']), int(r['day'])) for r in rs]
        reps[g] = dict(n=len(rs), loc=one('loc'), unit=one('socunit'), dialect=one('dialectname'),
                       first=min(days), last=max(days), types=[int(r['codatype']) for r in rs])
    return got, len(rows), reps

def unit_names(s):
    # UNK has to go first: cutting at capitals would break it into U, N, K
    found = re.findall(r'[A-Z][^A-Z]*', s.replace('UNK', ''))
    if not found or ''.join(found) != s.replace('UNK', ''): stop('unit string ' + repr(s))
    if not set(found) <= NAMES: stop('unknown unit in ' + repr(s))
    return found

def east_clusters(reps, rule_b):
    comp = {}                                   # name -> set of linked names (shared object)
    def join(a, b):
        A, B = comp.setdefault(a, {a}), comp.setdefault(b, {b})
        if A is not B:
            A |= B
            for x in B: comp[x] = A
    east = {g: unit_names(r['unit']) for g, r in reps.items() if r['loc'] == 'HEL'}
    for names in east.values():
        for x in names: join(names[0], x)
    if set(comp) != NAMES: stop('unit names differ from the 15 listed')
    if rule_b:
        for x in MERGED: join('Zak', x)
    out = defaultdict(list)
    for g, names in east.items(): out[id(comp[names[0]])].append(g)
    return sorted(sorted(v) for v in out.values())

def west_clusters(reps):
    order = sorted((r['first'], r['last'], g) for g, r in reps.items() if r['loc'] == 'BAL')
    out, prev = [], None
    for a, b, g in order:
        if prev is None or (a - prev).days > 30: out.append([])
        out[-1].append(g); prev = b
    return out                                  # in date order

def presence(reps, west_types=WEST_TYPES, east_types=EAST_TYPES):
    return {g: int(any(t in (west_types if r['loc'] == 'HEL' else east_types) for t in r['types']))
            for g, r in reps.items()}

def list_all(e, w):
    """Lists every way to call len(e) of the clusters east. Whole numbers only.
    Returns D, count with exact ties, count with the 1e-9 tolerance, total."""
    a, b = len(e), len(w)
    vals = [F(x) for x in e + w]
    L = math.lcm(*(v.denominator for v in vals))
    v = [int(x * L) for x in vals]
    T, k = sum(v), a + b
    # a*b*L*D* = (a+b)*S - a*T, with S the scaled sum of the shares called east
    obs = abs(k * sum(v[:a]) - a * T)
    D = F(k * sum(v[:a]) - a * T, a * b * L)
    slack = F(a * b * L, 10**9)
    lim = obs - slack                            # |.| >= lim in the tolerance version
    exact = tol = total = 0
    sums = map(sum, combinations(v, a))
    if L < 10**6:                                # few different sums: tally them first
        for S, m in Counter(sums).items():
            x = abs(k * S - a * T); total += m
            exact += m * (x >= obs); tol += m * (x >= lim)
    else:
        limi = math.ceil(lim)
        aT = a * T
        for S in sums:
            x = abs(k * S - aT); total += 1
            if x >= limi:
                tol += 1
                if x >= obs: exact += 1
    if total != math.comb(k, a): stop('listing incomplete')
    return D, exact, tol, total

def shares(clusters, y):
    return [F(sum(y[g] for g in c)) / len(c) for c in clusters]

def dec(x, places=12):                           # exact rounding of a fraction
    q = round(F(x) * 10**places)
    s = '-' if q < 0 else ''
    q = abs(q)
    return f'{s}{q // 10**places}.{q % 10**places:0{places}d}'
