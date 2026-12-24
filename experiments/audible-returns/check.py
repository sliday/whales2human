"""Independent #1851 reconstruction. Default prints only support, no scoring."""
from collections import Counter, defaultdict
from decimal import Decimal as D, ROUND_HALF_UP, ROUND_HALF_EVEN
from hashlib import file_digest, sha256
from pathlib import Path
from subprocess import check_output
import sys
import numpy as np
from scipy.stats import binom
import xlrd

if len(sys.argv) not in (2,3) or sys.argv[2:] not in ([],['--score']):
    raise SystemExit('check.py DATA [--score]')
score = len(sys.argv)==3
root = Path(sys.argv[1])
exp = Path(__file__).resolve().parents[1]
files = [line.split('\t')[0] for line in (exp/'remote-shortage-files.tsv').read_text().splitlines()[1:]]
pins = {}
for src in ['missed-codas/inputs.sha256','paired-opening.sha256']:
    for line in (exp/src).read_text().splitlines():
        digest,name = line.split()
        if name in files and name.startswith('S04/' if src.startswith('missed') else 'Remote/'):
            pins[name] = digest
if len(files)!=104 or len(pins)!=104:
    raise ValueError('manifest')
for name in files:
    with (root/name).open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=pins[name]:
            raise ValueError(name)

dates = {'CETI22-027': '2022-07-09'}
for n,d in zip([70,86,104,109,116,157,184,192,205,221,225,232],[1,2,3,4,4,7,10,10,13,13,13,15]):
    dates[f'CETI23-{n:03d}'] = f'2023-03-{d:02d}'


def worksheet(path,may):
    sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
    for i in range(int(may),sh.nrows):
        x = [D(str(v)) for v in sh.row_values(i)[4 if may else 0:] if v!='']
        if not x or not may and len(x)<2:
            continue
        if may:
            x.sort()
            if sh.cell_value(i,0)!=len(x):
                raise ValueError((path,i+1))
        yield x[0],i+1,x


def label(x):
    if not 3<=len(x)<=41 or any(l>=r for l,r in zip(x,x[1:])):
        return None
    ratio = ((x[-1]-x[-2])*(len(x)-2)/(x[-2]-x[0])).quantize(D('1e-9'),rounding=ROUND_HALF_EVEN)
    return 0 if ratio<D('.8') else 2 if ratio>D('1.25') else 1


def samples(path):
    fs = int(check_output(['ffprobe','-v','error','-select_streams','a:0','-show_entries',
                           'stream=sample_rate','-of','csv=p=0',str(path)]))
    if fs not in (60000,96000):
        raise ValueError(fs)
    raw = check_output(['ffmpeg','-v','error','-i',str(path),'-af','pan=mono|c0=c0','-f','f64le','-'])
    return fs,np.frombuffer(raw,dtype='<f8')


def center(time,fs):
    return int((time*fs).to_integral_value(rounding=ROUND_HALF_UP))


def shape(time,fs,wave):
    start = center(time,fs)-fs//1000
    size = fs//250
    if start<0 or start+size>len(wave):
        return None
    x = wave[start:start+size]
    # 250 Hz spacing, so bands comprise four consecutive bins.
    z = np.fft.rfft(np.hanning(size)*(x-x.mean()))[12:96]
    amps = np.linalg.norm(z.reshape(21,4),axis=1)
    norm = np.linalg.norm(amps)
    return amps/norm if norm else None


def power(n):
    threshold = int(binom.isf(.05,n,.5))
    return binom.sf(threshold,n,.65)


counts = defaultdict(Counter)
keys = []
for name in sorted(x for x in files if x.endswith('.xls')):
    path = root/name
    stem = path.stem
    if stem in ('sw140b_Coda_27','sw143a_Coda_8'):
        continue
    may = name.startswith('S04/')
    day = ('2018-05-23' if stem.startswith('sw143') else '2018-05-20') if may else dates.get(stem,'unknown')
    panel = 'May' if may else 'Remote' if day!='unknown' else 'undated'
    n = Counter(files=1)
    rows = sorted(worksheet(path,may))
    fs,wave = samples(path.with_suffix('.flac' if may else '.WAV'))
    next_free = 0
    for j in range(len(rows)-3):
        a,b,c,d = rows[j:j+4]
        if any(not 0<r[0]-l[0]<=10 for l,r in [(a,b),(b,c),(c,d)]):
            continue
        if any(x[2][-1]>d[0]-D('.1') for x in (a,b,c)):
            continue
        ca,cb,cc = [label(x[2]) for x in (a,b,c)]
        if None in (ca,cb,cc) or ca==cc:
            continue
        n['eligible'] += 1
        va,vc,vd = [shape(x[0],fs,wave) for x in (a,c,d)]
        if any(v is None for v in (va,vc,vd)):
            continue
        take = int(float((va-vc)@vd)>1e-12)
        n['choices'] += 1
        n['A'] += take
        if take and j>=next_free:
            n['disjoint'] += 1
            next_free = j+4
        if not score:
            continue
        truth = label(d[2])
        if truth is None or d[2][1]*fs<=center(d[0],fs)+3*fs//1000:
            continue
        keys.append(f'{stem}:{d[1]}:{take}:{truth}\n')
        n['scored'] += 1
        n['scored_A'] += take
        n['correct'] += int(truth==(ca if take else cc))
        n['copy_C'] += int(truth==cc)
        n['copy_A'] += int(truth==ca)
    counts[panel].update(n)
    counts[day].update(n)
    if stem.startswith('sw140b'):
        counts['May20-b'].update(n)
print('minimum n',next(i for i in range(1,1000) if power(i)>=.8))
for k,n in sorted(counts.items()):
    print(k,dict(n), 'power',power(n['disjoint']))
if score:
    print('sha256',sha256(''.join(sorted(keys)).encode()).hexdigest())
