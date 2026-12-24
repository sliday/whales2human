"""Independent second program, written from plan.md alone. Usage: python -I second.py DATA_DIR"""
import sys, os, re, json
from math import comb
import numpy as np, soundfile as sf, xlrd
from scipy.signal import butter, sosfiltfilt, hilbert

D = sys.argv[1]
OPENED = ['CETI23-157','CETI23-164','CETI23-203','CETI23-203b','CETI23-203c','CETI22-027']
TEST = ['CETI23-'+x for x in ('037 038 070 086 093 093b 104 109 116 131 181 184 190 192 205 213 213b '
                             '221 222 223 224 225 232 239').split()]
SECOND = ['CETI23-163','CETI23-163b','CETI23-163c']
DAY = {'037':'26 Feb','038':'26 Feb','070':'28 Feb/1 Mar','086':'2 Mar','093':'2/3 Mar','104':'3/4 Mar','109':'4 Mar',
       '116':'4 Mar','131':'5 Mar','163':'7-9 Mar','181':'9-10 Mar','184':'9-10 Mar','190':'9-10 Mar','192':'9-10 Mar',
       '205':'13 Mar','213':'13 Mar','221':'13 Mar','222':'13 Mar','223':'13 Mar','224':'13 Mar','225':'13 Mar',
       '232':'15 Mar','239':'15 Mar'}
EPS = 1e-9
# options: the first value of each is the main reading
MAIN = dict(binning='median_then_max', stretch='real', lo=60, shrink=True, gap='start', filt='order4', minclick='marks')

def take(n): return int(re.match(r'\d+', n.split('-')[1]).group())
def ceil_ms(ms, fs): return int(np.ceil(ms*fs/1000 - 1e-6))   # smallest sample offset >= ms

def calls_of(name):
    s = xlrd.open_workbook(os.path.join(D, name+'.xls')).sheet_by_index(0)
    out = []
    for r in range(s.nrows):
        v = []
        for c in range(s.ncols):
            x = s.cell_value(r, c)
            try: x = float(x)
            except (TypeError, ValueError): continue
            if np.isfinite(x): v.append(x)
        if len(v) >= 3: out.append(v)
    bad = [v for v in out if any(b <= a for a, b in zip(v, v[1:]))]
    if bad: print('  not increasing in', name, bad)
    out.sort(key=lambda v: (v[0], len(v)))
    return out

def rows_of(name, order='order4'):
    x, fs = sf.read(os.path.join(D, name+'.WAV'), dtype='float64', always_2d=True)
    x = x[:, 0]
    n = 4 if order == 'order4' else 2
    x = sosfiltfilt(butter(n, [2000, 24000], btype='bandpass', fs=fs, output='sos'), x)
    w = ceil_ms(6, fs); a = int(np.floor(.4*fs/1000 + 1e-6)); b = ceil_ms(.8, fs)
    L = int(np.floor(22.5*fs/1000 + 1e-6))
    lag = np.arange(L+1)*1000/fs
    bins = np.floor(lag*10 + 1e-7).astype(int)
    res = []
    for v in calls_of(name):
        cs = []
        for t in v:
            m = int(round(t*fs))
            if m-w < 0 or m+w > len(x): continue
            p = m-w + int(np.argmax(np.abs(x[m-w:m+w])))
            if p-a < 0 or p+b+L > len(x): continue
            k = x[p-a:p+b]
            e = float(k@k)
            if e <= 0: continue
            cs.append(np.correlate(x[p-a:p+b+L], k, 'valid')/e)
        d = dict(t=v[0], n=len(v), used=len(cs), fast=len(v) >= 5 and v[4]-v[0] < .5-EPS,
                 five=v[4]-v[0] if len(v) >= 5 else None, end=v[-1], ipi=None, ipih=None)
        if len(cs) >= 3:
            cs = np.array(cs)
            signed = np.median(cs, 0)
            env = np.abs(hilbert(cs, axis=1))
            med = np.median(env, 0)
            d['A'] = np.array([med[bins == q].max() for q in range(220)])
            d['B'] = np.median(np.array([env[:, bins == q].max(1) for q in range(220)]), 1)
            ok = np.where((lag >= 1.9-1e-9) & (lag < 6.5-1e-9))[0]
            j = ok[int(np.argmax(signed[ok]))]
            d['ipih'] = float(signed[j])
            if signed[j] >= .10: d['ipi'] = float(lag[j])
        res.append(d)
    return res, fs, len(x)/fs

def where(c, ipi, o):
    row = c['A'] if o['binning'] == 'median_then_max' else c['B']
    best = None
    for b in range(o['lo'], 200):
        pt = b - 10*ipi
        if o['stretch'] == 'round': pt = round(pt)
        ks = [k for k in range(max(0, int(np.floor(pt-4))), int(np.ceil(pt+4))+1) if abs(k-pt) <= 3+EPS]
        if ks and row[b] < row[ks].max(): continue
        if best is None or row[b] > row[best]: best = b
    med = float(np.median(row[o['lo']:200]))
    if best is not None and row[best] >= .10 and row[best] >= 2*med: return 'under', best, float(row[best]), med
    return ('not' if med <= .05 else 'unclear'), None, None, med

def judge(cs, i, o):
    c = cs[i]
    nclick = c['n'] if o['minclick'] == 'marks' else c['used']
    if nclick < 5: return None, 'fewer than 5 clicks'
    if c['ipi'] is None: return None, 'no pulse interval'
    t0 = c['t'] if o['gap'] == 'start' else c['end']
    lat = [q for q in cs if 10-EPS <= q['t']-t0 <= 60+EPS]
    if not lat: return None, 'no call 10-60 s later'
    same = [q for q in lat if q['ipi'] is not None and abs(q['ipi']-c['ipi']) <= .15+EPS]
    if not same: return None, 'no later call with the same pulse interval'
    st = [(q, where(q, c['ipi'], o)) for q in same]
    st = [z for z in st if z[1][0] != 'unclear']
    if not st: return None, 'later calls all unclear'
    q, s = st[-1]; own = where(c, c['ipi'], o)
    below = s[0] == 'under'
    if below and o['shrink'] and own[0] == 'under' and s[1] < own[1]-10: below = False
    return dict(i=i, t=c['t'], five=c['five'], fast=bool(c['fast']), ipi=c['ipi'], own=own, last=s, dt=q['t']-c['t'],
                lastn=len(same), below=below), None

def fisher(x, n, y, m):
    k = x+y
    return sum(comb(n, a)*comb(m, k-a) for a in range(x, min(n, k)+1) if 0 <= k-a <= m)/comb(n+m, k)

def trips_of(names, cases):
    out, prev = [], None
    for nm in names:
        c = cases.get(nm)
        if c is None: continue
        if prev and take(nm)-take(prev[0]) <= 1 and (c['fast'], c['below']) == (prev[1]['fast'], prev[1]['below']):
            out[-1]['names'].append(nm)
        else: out.append(dict(names=[nm], fast=c['fast'], below=c['below']))
        prev = (nm, c)
    return out

def count(tr):
    f = [t['below'] for t in tr if t['fast']]; s = [t['below'] for t in tr if not t['fast']]
    return sum(f), len(f), sum(s), len(s)

def verdict(tr):
    x, n, y, m = count(tr)
    if n == 0 or m == 0 or 1/comb(n+m, n) > .05: return 'NOT TESTABLE'
    bd = [t for t in tr if DAY[t['names'][0].split('-')[1][:3]] in ('9-10 Mar', '13 Mar')]
    a, b, c, d = count(bd)
    days = bool(b and d and a/b > c/d)
    parts = dict(fast23=3*x >= 2*n, slow13=3*y <= m, p05=fisher(x, n, y, m) <= .05, days=days)
    return ('HELD ' if all(parts.values()) else 'FAILED ')+json.dumps(parts)

def cases_for(names, DATA, o):
    cases, why = {}, {}
    for nm in names:
        got = None; r = []
        for i in range(len(DATA[nm])):
            got, w = judge(DATA[nm], i, o)
            if got: break
            r.append(w)
        if got: cases[nm] = got
        else: why[nm] = {k: r.count(k) for k in dict.fromkeys(r)}
    return cases, why

def desc(s): return s[0] + (f" {(s[1]+.5)/10:.2f}ms h{s[2]:.2f}" if s[1] is not None else '') + f" med{s[3]:.3f}"

def states(cs, o):
    st = [where(c, c['ipi'], o)[0] for c in cs if c['ipi'] is not None]
    return [st.count(k) for k in ('under', 'not', 'unclear')], len(cs)-len(st)

def show_case(nm, c):
    print(f"{nm[4:]:>7} call#{c['i']+1} t={c['t']:.3f} 5th={c['five']:.3f} {'FAST' if c['fast'] else 'slower'} ipi={c['ipi']:.3f} "
          f"own[{desc(c['own'])}] last(+{c['dt']:.1f}s of {c['lastn']})[{desc(c['last'])}] -> {'BELOW' if c['below'] else 'not below'}")

if __name__ == '__main__':
    which = sys.argv[2] if len(sys.argv) > 2 else 'opened'
    names = OPENED if which == 'opened' else TEST+SECOND
    DATA = {}
    for nm in names:
        DATA[nm], fs, dur = rows_of(nm)
        if fs != 96000: print(nm, 'fs', fs)
    if which == 'opened':
        cases, why = cases_for(names, DATA, MAIN)
        for nm in names:
            print(nm, 'under/not/unclear', *states(DATA[nm], MAIN), 'rows', len(DATA[nm]))
            if nm in cases: show_case(nm, cases[nm])
            else: print('   no judged call', why[nm])
        for k, v in [('binning','max_then_median'), ('stretch','round')]:
            o = dict(MAIN, **{k: v}); cc, _ = cases_for(names, DATA, o)
            print('alt', k, v, {nm[4:]: (states(DATA[nm], o)[0], cc[nm]['fast'], cc[nm]['below']) for nm in names if nm in cc})
        sys.exit()
    def report(names, o, title, full=False):
        cases, why = cases_for(names, DATA, o); tr = trips_of(names, cases)
        x, n, y, m = count(tr)
        print(f"{title}: trips fast {x}/{n}, slower {y}/{m}, p={fisher(x,n,y,m):.4f}, {verdict(tr)}")
        if full:
            for nm in names:
                if nm in cases: show_case(nm, cases[nm])
            print('without a judged call:', why)
            for t in tr: print('  trip', '+'.join(z[4:] for z in t['names']), DAY[t['names'][0].split('-')[1][:3]],
                               'fast' if t['fast'] else 'slower', 'BELOW' if t['below'] else 'not below')
            r = [dict(names=[k], **{q: c[q] for q in ('fast','below')}) for k, c in cases.items()]
            x, n, y, m = count(r); print(f"  recordings: fast {x}/{n}, slower {y}/{m}, p={fisher(x,n,y,m):.4f}")
            for lab, days in [('9-10 Mar',['9-10 Mar']), ('13 Mar',['13 Mar']), ('both',['9-10 Mar','13 Mar'])]:
                x, n, y, m = count([t for t in tr if DAY[t['names'][0].split('-')[1][:3]] in days])
                print(f"  days {lab}: fast {x}/{n}, slower {y}/{m}")
        return cases, tr
    report(TEST, MAIN, 'MAIN', True)
    print()
    allnames = sorted(TEST+SECOND)
    report(allnames, MAIN, 'WITH 163', True)
    print('\nall calls with a pulse interval, own interval: under/not/unclear; judged calls: (state at call) ; judged outcomes fast/slower')
    for nm in allnames:
        s, no = states(DATA[nm], MAIN)
        J = [z for z in (judge(DATA[nm], i, MAIN)[0] for i in range(len(DATA[nm]))) if z]
        js = [sum(z['own'][0] == k for z in J) for k in ('under','not','unclear')]
        F = [z['below'] for z in J if z['fast']]; S = [z['below'] for z in J if not z['fast']]
        print(f"{nm[4:]:>7} rows {len(DATA[nm]):3d} no-ipi {no:3d} all {s}  judged {len(J)} {js}  below: fast {sum(F)}/{len(F)} slower {sum(S)}/{len(S)}")
    print()
    for k, v in [('binning','max_then_median'), ('stretch','round'), ('gap','end'), ('minclick','used'), ('shrink',False), ('lo',50), ('lo',80)]:
        report(TEST, dict(MAIN, **{k: v}), f'alt {k}={v}')
    c, _ = report(TEST, MAIN, 'main again')
    st = {k: dict(z, below=z['own'][0] == 'under') for k, z in c.items()}
    x, n, y, m = count(trips_of(TEST, st)); print(f'state at the call itself: fast {x}/{n} slower {y}/{m} p={fisher(x,n,y,m):.4f}')
