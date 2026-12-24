"""Independent review of T-2524, written from the text of plan.md. Shares no code with second_voice.py or check.py.

  python3 -I review_check.py TABLE            planned counts, then attacks on the marks and the dates
  python3 -I review_check.py TABLE CLIPS      also attacks that need the sound (numpy, scipy, soundfile)

Everything after "A." was chosen after the results were known.
"""
import bisect, collections, csv, random, statistics, sys

MED = statistics.median
HEB = {'מרץ': 3, 'אפר': 4, 'מאי': 5}
MAIN = (2015, 3, 2)


class Coda:
    def __init__(s, line, x):
        s.line = line; s.tag = x['Tag']; s.rec = x['REC']
        n = int(float(x['nClicks'])); t = float(x['TsTo']); s.t = [t]
        for k in range(1, min(n, 41)):
            t += float(x[f'ICI{k}'] or 0); s.t.append(t)
        s.ipi = [float(x[f'IPI{k}'] or 0) for k in range(1, min(n, 40) + 1)]
        s.wearer = x['Focal'].strip() in ('1', '1.0')
        s.id = s.tag + '/wearer' if s.wearer else s.rec + '/' + x['Whale']
        d, m, y = x['Date'].split('-'); s.date = (int(y), HEB[m] if m in HEB else int(m), int(d))
        s.x = MED(s.ipi); s.near = set()


def read(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        c = [Coda(i, x) for i, x in enumerate(csv.DictReader(f))]
    by = collections.defaultdict(list)
    for q in c: by[q.rec].append(q)
    pairs = []
    for l in by.values():
        l.sort(key=lambda q: q.t[0])
        for i, a in enumerate(l):
            for b in l[i + 1:]:
                if b.t[0] > a.t[-1]: break
                pairs.append((a, b)); a.near.add(b.line); b.near.add(a.line)
    return c, pairs


ok = lambda v, s: abs(v - s) <= .10


class Known:
    """Each whale's lone codas and own interval."""
    def __init__(s, codas):
        s.lone = collections.defaultdict(list)
        for q in codas:
            if not q.near: s.lone[q.id].append(q)
        s.lone = {k: v for k, v in s.lone.items() if len(v) >= 3}
        s.own = {k: MED(q.x for q in v) for k, v in s.lone.items()}

    def alone(s, me, him):
        """Shares of lone codas like herself / like the partner; share of single clicks like the partner in the former."""
        a = b = c = n = 0; other = s.own[him]; l = s.lone[me]
        for q in l:
            mine = MED(r.x for r in l if r is not q)
            if ok(q.x, mine):
                a += 1; n += len(q.ipi); c += sum(ok(v, other) and not ok(v, mine) for v in q.ipi)
            elif ok(q.x, other): b += 1
        return a / len(l), b / len(l), c / n if n else 0


def usable(pairs, k):
    u = [p for p in pairs if p[0].id in k.own and p[1].id in k.own and abs(k.own[p[0].id] - k.own[p[1].id]) >= .20]
    n = collections.Counter((a.date, a.tag) for a, _ in u); best = {}
    for (d, t), v in n.items():
        if d not in best or v > n[d, best[d]]: best[d] = t
    return [p for p in u if best[p[0].date] == p[0].tag]


def side(q, me, him):
    return 'own' if ok(q.x, me) else 'partner' if ok(q.x, him) else 'neither'


def table(use, k):
    out = []
    for a, b in use:
        A, B = k.own[a.id], k.own[b.id]; sa, sb = side(a, A, B), side(b, B, A)
        ra, rb = k.alone(a.id, b.id), k.alone(b.id, a.id)
        row = dict(a=a, b=b, rec=a.rec, date=a.date, one={sa, sb} == {'own', 'partner'}, both=sa == sb == 'own', say=(sa, sb),
                   two=ra[0] * rb[1] + ra[1] * rb[0], single=(ra[0] ** 2 + ra[1] ** 2 + rb[0] ** 2 + rb[1] ** 2) / 2, bad=0, exp=0, n=0)
        if row['both']:
            row['bad'] = sum(ok(v, B) and not ok(v, A) for v in a.ipi) + sum(ok(v, A) and not ok(v, B) for v in b.ipi)
            row['exp'] = len(a.ipi) * ra[2] + len(b.ipi) * rb[2]; row['n'] = len(a.ipi) + len(b.ipi)
        out.append(row)
    return out


def resample(rows, f, seed, extra=(), n=4000):
    g = collections.defaultdict(list); R = random.Random(seed)
    for r in rows: g[r['rec']].append(r)
    g = list(g.values()); v = sorted(f([r for x in R.choices(g, k=len(g)) for r in x] + list(extra)) for _ in range(n))
    return v[int(n * .025)], v[int(n * .975) - 1]


def share(rows):
    s = sum(r['single'] - r['two'] for r in rows)
    return sum(r['one'] - r['two'] for r in rows) / s if s else float('nan')


def false_line(name, rows):
    t, o = (sum(r[k] for r in rows) / len(rows) for k in ('two', 'single'))
    lo, hi = resample(rows, share, 1, [dict(one=0, two=t, single=o), dict(one=1, two=t, single=o)])
    print(f"  {name}: {len(rows)} pairs, one whale {sum(r['one'] for r in rows)}, if two {sum(r['two'] for r in rows):.1f}, if one {sum(r['single'] for r in rows):.1f}, false share {share(rows):.3f} ({lo:.3f} to {hi:.3f})")
    return lo, hi


def copied(x, y):
    """At one delay, at least 4 clicks and all but one of the shorter coda repeat within 2 ms."""
    m = min(len(x), len(y))
    if m < 4: return None
    for u in x:
        for v in y:
            k = i = 0
            for w in x:                                     # each mark of y is used once
                i = bisect.bisect_left(y, w + v - u - .002 - 1e-9, i)
                if i < len(y) and y[i] <= w + v - u + .002 + 1e-9: k += 1; i += 1
            if k >= max(4, m - 1): return True
    return False


def gaps(x, y):
    """For each mark of y the distance to the nearest mark of x."""
    return [min(abs(u - v) for u in x) for v in y]


def moved(a, b, R, n=60):
    """Shares of shifted copies with a mark pair under 20 ms, 1 to 20 ms, under 1 ms."""
    c = [0, 0, 0]; m = 0
    while m < n:
        s = R.uniform(.03, .3) * R.choice((-1, 1)); y = [t + s for t in b.t]
        if y[0] > a.t[-1] or a.t[0] > y[-1]: continue
        g = gaps(a.t, y); m += 1
        c[0] += any(q < .02 for q in g); c[1] += any(.001 <= q < .02 for q in g); c[2] += any(q < .001 for q in g)
    return [q / n for q in c]


def marks(name, l, R):
    rows = []
    for a, b in l:
        g = gaps(a.t, b.t); e = moved(a, b, R)
        rows.append(dict(rec=a.rec, s=(any(q < .02 for q in g), any(.001 <= q < .02 for q in g), any(q < .001 for q in g)), e=e, k=sum(q < .001 for q in g)))
    txt = []
    for i, w in enumerate(('0 to 20 ms', '1 to 20 ms', 'under 1 ms')):
        f = lambda r: sum(q['s'][i] for q in r) / max(1e-9, sum(q['e'][i] for q in r))
        lo, hi = resample(rows, f, 2)
        txt.append(f"{w} {sum(q['s'][i] for q in rows)} of {sum(q['e'][i] for q in rows):.1f} = {f(rows):.2f} ({lo:.2f} to {hi:.2f})")
    print(f'  {name}, {len(l)} pairs: ' + ' | '.join(txt) + f" | clicks under 1 ms per pair with any: {dict(sorted(collections.Counter(q['k'] for q in rows if q['k']).items()))}")


def main():
    codas, pairs = read(sys.argv[1]); k = Known(codas); use = usable(pairs, k); rows = table(use, k); R = random.Random(11)
    rest = [r for r in rows if r['date'] != MAIN]
    print(len(pairs), 'overlapping pairs,', len(rows), 'usable,', len({r['rec'] for r in rows}), 'recordings,', len({r['date'] for r in rows}), 'dates')
    print('1. Planned: false second voices')
    a = false_line('all', rows); b = false_line('without 2 March 2015', rest)
    print('  verdict:', 'clean' if max(a[1], b[1]) < .25 else 'false' if min(a[0], b[0]) > .25 else 'undecided')
    close = [r for r in rows if abs(r['a'].t[0] - r['b'].t[0]) < .15]; false_line('starts within 0.15 s', close)
    print('2. Planned: misfiled clicks')
    f = lambda l: sum(r['bad'] - r['exp'] for r in l) / max(1, sum(r['n'] for r in l))
    for name, l in (('all', rows), ('without 2 March 2015', rest)):
        w = round(sum(r['n'] for r in l) / len(l)); lo, hi = resample(l, f, 3, [dict(bad=0, exp=0, n=w), dict(bad=1, exp=0, n=w)])
        print(f"  {name}: {sum(r['bad'] for r in l)} of {sum(r['n'] for r in l)}, expected {sum(r['exp'] for r in l):.1f}, excess {f(l):.4f} ({lo:.4f} to {hi:.4f})")
    print('3. Planned: copied rhythm')
    c = [(a, b, copied(a.t, b.t)) for a, b in pairs]; hit = [(a.line, b.line) for a, b, q in c if q]
    print(f'  {len(hit)} of {sum(q is not None for _, _, q in c)}', sorted(hit))

    print('A. Which dates carry the pairs that sound like one whale outside 2 March')
    for d in sorted({r['date'] for r in rest}):
        l = [r for r in rest if r['date'] == d]; print('  ', d, len(l), 'pairs, sound like one', sum(r['one'] for r in l), 'false share', round(share(l), 3))
    false_line('without 2 March 2015 and 12 April 2016', [r for r in rest if r['date'] != (2016, 4, 12)])
    print('B. The mark check, split at 1 ms, with ranges for each part')
    ab = lambda l: [(r['a'], r['b']) for r in l]
    marks('all', pairs, R); marks('sound like one whale', ab([r for r in rows if r['one']]), R)
    marks('sound as credited', ab([r for r in rows if r['both']]), R)
    marks('starts within 0.15 s', [p for p in pairs if abs(p[0].t[0] - p[1].t[0]) < .15], R)
    print('C. Planted single whales put through the same mark check: share with marks within 20 ms / 1 to 20 ms')
    lone = [q for q in codas if not q.near and len(q.t) >= 5]
    for name in ('cut in two', 'cut in two, one click given to both', 'listed twice, marks 0.3 ms off'):
        n = p = p1 = 0
        for q in lone:
            if 'twice' in name: x, y = q.t, [t + R.gauss(0, .0003) for t in q.t]
            else:
                s = [R.random() < .5 for _ in q.t]; x = [t for t, z in zip(q.t, s) if z]; y = [t for t, z in zip(q.t, s) if not z]
                if len(x) < 2 or len(y) < 2: continue
                if 'both' in name: y = sorted(y + [R.choice(x)])
            g = gaps(x, y); n += 1; p += any(v < .02 for v in g); p1 += any(.001 <= v < .02 for v in g)
        print(f'   {name}: {p} / {p1} of {n}')
    print('F. Pairs of marks under 1 ms: do the two rows give the same pulse interval for that click (within 0.01 ms)?')
    d = collections.Counter(); far = collections.Counter()
    for a, b in pairs:
        for i, u in enumerate(a.t[:len(a.ipi)]):
            for j, v in enumerate(b.t[:len(b.ipi)]):
                g = abs(u - v); w = 'under 0.1 ms' if g < .0001 else '0.1 to 1 ms' if g < .001 else '1 to 20 ms' if g < .02 else 'further'
                d[w] += 1; far[w] += abs(a.ipi[i] - b.ipi[j]) <= .01
    for w in ('under 0.1 ms', '0.1 to 1 ms', '1 to 20 ms', 'further'): print(f'   {w}: {far[w]} of {d[w]} = {far[w] / d[w]:.2f}')
    if len(sys.argv) > 2: sound(sys.argv[2], codas, k, rows)


def sound(clips, codas, k, rows):
    import os
    import numpy as np, soundfile as sf
    from scipy.signal import butter, hilbert, sosfiltfilt
    # clips 1204 to 1422 without 1390 follow recording, whale, row for the first 218 rows (T-914)
    first = codas[:218]; order = list(dict.fromkeys(q.rec for q in first)); num = [n for n in range(1204, 1423) if n != 1390]
    who = {}
    with open(sys.argv[1], encoding='utf-8-sig', newline='') as f:
        for i, x in enumerate(csv.DictReader(f)):
            if i < 218: who[i] = int(float(x['Whale'] or 0))
    clip = dict(zip([q.line for q in sorted(first, key=lambda q: (order.index(q.rec), who[q.line], q.line))], num))
    sos = butter(4, [2000, 45000], fs=120000, btype='bandpass', output='sos'); C = {q.line: q for q in codas}
    def heard(q, clean):
        """Pulse interval from the sound; `clean` leaves out clicks with another coda's mark 12 ms before to 12 ms after."""
        x, fs = sf.read(os.path.join(clips, f'{clip[q.line]}.wav'), always_2d=True); assert fs == 120000
        y = sosfiltfilt(sos, x[:, int(np.argmax(np.abs(x).max(0)))]); acc = 0; used = 0
        for t in q.t:
            if clean and any(abs(t - u) < .012 for j in q.near for u in C[j].t): continue
            p = int(round((t - q.t[0] + .5) * fs)); w = y[max(0, p - 240):p + 1200]
            if len(w) < 1440: continue
            e = np.abs(hilbert(w)); e = e - np.convolve(e, np.ones(301) / 301, 'same'); r = np.correlate(e, e, 'full')[len(e) - 1:]
            acc = acc + r / r[0]; used += 1
        if used < 2: return None
        return (240 + int(np.argmax(acc[240:540]))) / 120
    here = [r for r in rows if r['a'].line in clip and r['b'].line in clip]
    print('D. The sound, stereo block of 2 March:', len(here), 'tested pairs,', sum(r['one'] for r in here), 'sound like one whale')
    wear = MED(q.x for q in k.lone['sw061b/wearer']); near = lambda v: v is not None and abs(v - wear) <= .10
    for name, l in (('other voices in tested pairs that sound like one whale', [q for r in here if r['one'] for q in (r['a'], r['b']) if not q.wearer]),
                    ('other voices in all tested pairs', [q for r in here for q in (r['a'], r['b']) if not q.wearer]),
                    ('other voices, lone codas', [q for q in first if not q.near and not q.wearer])):
        for clean in (False, True):
            v = [heard(q, clean) for q in l]; print(f"   {name}{', clicks clear of the wearer only' if clean else ''}: wearer's interval in {sum(map(near, v))} of {sum(z is not None for z in v)}")
    print('   by label: other voice in pairs that sound like one whale, and the same label heard alone (table own interval; sound of its lone codas)')
    n = collections.Counter(q.id for r in here if r['one'] for q in (r['a'], r['b']) if not q.wearer)
    for w, m in sorted(n.items()):
        l = [q for q in k.lone[w] if q.line in clip]; v = [heard(q, False) for q in l]
        print(f"   {w}: {m} pairs; own interval {k.own[w]:.2f}; {len(k.lone[w])} lone codas, {len(l)} with sound: {[round(z, 2) for z in v]}, table {[round(q.x, 2) for q in l]}")
    e = [(a, b) for a in first for j in a.near if j > a.line and j in clip for b in [C[j]] if a.wearer != b.wearer]
    o = [b if a.wearer else a for a, b in e]; print(f"E. All {len(e)} pairs of wearer and other in the block: the other coda's own table reading is the wearer's in {sum(near(q.x) for q in o)}; of these, in the planned test and sounding like one whale: {sum(near(q.x) and any(q in (r['a'], r['b']) and r['one'] for r in here) for q in o)}")
    import importlib.util
    sp = importlib.util.spec_from_file_location('t914', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stereo_caller_label.py'))
    T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
    st = T.load_rows(sys.argv[1]); T.measure(st, clips, collections.Counter()); st = {q['line'] - 2: q for q in st}
    for name, l in (("other coda's table reading is the wearer's", [p for p, q in zip(e, o) if near(q.x)]), ("it is not", [p for p, q in zip(e, o) if not near(q.x)])):
        c = collections.Counter((q.rec if q.wearer else z.rec, T.pair_class(st[q.line], st[z.line])) for q, z in l)
        print(f'   direction, {name}: {dict(collections.Counter(T.pair_class(st[q.line], st[z.line]) for q, z in l))}; by recording {dict(c)}')


main()
