"""Find eligible eighth marks before evaluating any partitions."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np
import soundfile as sf
import xlrd

here = Path(__file__).resolve().parent


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def mono(root, anchors, support, details=False):
    rows = read(anchors, '5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
    cnt = Counter(r['window'] for r in rows)
    comp = defaultdict(list)
    for r in rows:
        comp[r['component']].append((int(r['local'])+int(r['offset']), r))
    for ref in read(support,'af0f5a75687033bbe81b794e35ab164e4caa845094f31188aced256eb4e00863'):
        if int(ref['clipped']):
            continue
        marks = comp[ref['component']]
        clean = sorted((t,r) for t,r in marks if cnt[r['window']]==1 and
                       all(abs(t-u)>441 for u,s in marks if r!=s))
        ts = list(map(int,ref['times'].split()))
        i = [t for t,r in clean].index(ts[0])
        trial = clean[i:i+8]
        assert [t for t,r in trial[:7]]==ts
        status = 'end'
        if len(trial)==8:
            status = 'span'
            if trial[-1][0]-ts[0]<=88200:
                r = trial[-1][1]
                x,fs = sf.read(root/'S07'/(r['clip']+'.wav'),dtype='int16')
                j = int(r['local'])
                cut = x[j-88:j+353]
                assert fs==44100 and len(cut)==441
                status = 'clip' if np.max(abs(cut.astype(float)))>=.999*32768 else 'ok'
        if details:
            if status == "ok":
                yield ref, trial
        else:
            yield status,int(ref["rows"]),ref["day"]


def pairs(root, risk, panel):
    remote = panel=='Remote'
    files = runpy.run_path(str(here/'id_bootstrap.py'))['paths'](root, remote)
    data = read(risk,'b0d8bbde39c0e98d58d412550f45586ab0ccf979ae8b1d7b567ab6b4db7aaf53')
    for stem, file in sorted(files.items()):
        x, fs = sf.read(file['.wav' if remote else '.flac'],always_2d=True,dtype='int16')
        x = x[:,0]
        sheet = xlrd.open_workbook(str(file['.xls'])).sheet_by_index(0)
        rows = {}
        for j in range(0 if remote else 1,sheet.nrows):
            t = tuple(round(v*fs) for v in sheet.row_values(j)[0 if remote else 4:]
                      if isinstance(v,(int,float)))
            if t:
                rows.setdefault(t,j+1)
        raw = sorted((v,j) for row,j in rows.items() for v in row)
        marks = [(v,j) for k,(v,j) in enumerate(raw)
                 if (k==0 or v-raw[k-1][0]>fs//100)
                 and (k==len(raw)-1 or raw[k+1][0]-v>fs//100)]
        for ref in data:
            if ref['panel']!=panel or ref['stem']!=stem:
                continue
            start = int(ref['start'])
            t,labels = map(np.array,zip(*marks[start:start+8]))
            assert t[6]-t[0]==int(ref['span_samples']) and len(set(labels[:7]))==int(ref['tracks'])
            status = 'ok'
            if len(t)<8:
                status = 'end'
            elif t[7]-t[0]>2*fs:
                status = 'span'
            elif t[7]+fs//125>len(x):
                status = 'edge'
            else:
                cuts = x[t[:,None]+np.arange(-fs//500,fs//125)]
                if np.max(abs(cuts.astype(float)))>=.999*32768:
                    status = 'clip'
                elif len({sha256(c).digest() for c in cuts})<8:
                    status = 'repeat'
            yield status,ref,t,labels,cuts if status=='ok' else None


def show(panel,records):
    print(panel,len(records),sorted(Counter((s,n) for s,n,b in records).items()))
    print('eligible',sum(s=='ok' for s,n,b in records),
          sorted(Counter(b for s,n,b in records if s=='ok').items()))


if __name__=='__main__':
    root,anchors,support,risk = map(Path,sys.argv[1:])
    show('S07',list(mono(root,anchors,support)))
    for panel in ['Remote','S04']:
        show(panel,[(s,int(r['tracks']),r['block']) for s,r,*_ in pairs(root,risk,panel)])
