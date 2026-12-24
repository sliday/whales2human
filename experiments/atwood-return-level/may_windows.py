"""Optional exploratory May 2018 test of the same narrow question: new wearer-marked start during the cue.

Tests all 27 nonduplicate published original worksheets, validates audio for every qualifying file
independently of the following start and compares with nonreused no-marked-external-cue windows.
Does not claim to assign the caller independently on mono audio or define a whale-language word.
Optional requirements: xlrd; ffmpeg and ffprobe on PATH. Cache must be outside the repository.
"""
import argparse
import csv
import json
import math
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import xlrd
from scipy.signal import butter, sosfiltfilt, hilbert

from inputs import BASE, S19, retrieve

FS = 60000
DUP = {'sw140b_Coda_19', 'sw140b_Coda_21', 'sw140b_Coda_26'}
DISPUTED = 'sw140b_Coda_27'


def release_inventory():
    with Path(__file__).with_name('may-access.tsv').open() as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    return {'S04/'+r['file']: (r['sha256'], 'https://drive.usercontent.google.com/download?export=download&id='+r['public_id'])
            for r in rows}


def form_model(table):
    def norm(g):
        a = np.array(g, dtype=float)
        return a / sum(a)
    x = defaultdict(list)
    with table.open(newline='', encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if int(r['nClicks']) != 5 or not r['guy_coda_type'] or r['guy_coda_type'] != r['decision_tree_coda_type']:
                continue
            d, m, y = r['Date'].split('-')
            if int(y) == 2015 and int(d) == 2 and m in ('מרץ', '3', '03'):
                continue  # never train on the exploratory Atwood day
            dt = [float(r['ICI'+str(j)]) for j in range(1, 5)]
            if min(dt) > 0:
                x[r['guy_coda_type']].append((r['Date'], norm(dt)))
    models = {}
    for k, v in x.items():
        if len(v) < 10 or len({d for d,_ in v}) < 2:
            continue
        ps = np.asarray([s for _,s in v])
        center = norm(np.median(ps, axis=0))
        models[k] = (center, np.quantile(np.sum(abs(ps-center), axis=1), .95))
    def match(pulses):
        z = norm(np.diff(pulses))
        ranked = sorted((float(sum(abs(z-center))), k) for k,(center,_) in models.items())
        (dist, winner), (second, _) = ranked[:2]
        return (winner == '1+1+3' and second-dist > .02 and dist <= models[winner][1] and min(z[:2]) > max(z[2:]))
    return match


def sheet(path):
    book = xlrd.open_workbook(str(path), on_demand=True)
    try:
        s = book.sheet_by_index(0)
        if s.row_values(0)[4].strip() != 'ToA [sec]':
            raise ValueError('Unexpected arrival-time column')
        rows = []
        for j in range(1,s.nrows):
            v = s.row_values(j)
            if not v[0]:
                continue
            x = np.array([float(t) for t in v[4:] if t not in ('',None)])
            if len(x) != int(v[0]) or min(np.diff(x),default=1) <= 0:
                raise ValueError('Unexpected timing marks')
            rows.append((j+1, int(v[1]) if v[1] not in ('',None) else None, x))
        return rows
    finally:
        book.release_resources()


def signal(path):
    meta = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
                                               'stream=channels,sample_rate','-of','json',str(path)]))
    if len(meta['streams']) != 1 or int(meta['streams'][0]['channels']) != 1 or int(meta['streams'][0]['sample_rate']) != FS:
        raise ValueError('Expected public 60 kHz mono FLAC')
    v = subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(path),'-f','f32le','-ac','1','pipe:1'])
    return np.frombuffer(v, dtype='<f4')


def qa(w, rows):
    sos = butter(4,[2300,23500],fs=FS,btype='bandpass',output='sos')
    out = {}
    for j,role,tt in rows:
        p, frags, clips = [], [], []
        for t in tt:
            mid=round(t*FS); l=max(0,mid-2400); h=min(len(w),mid+2401); k=mid-l
            if k-120<0 or k+120 >= h-l:
                break
            y=abs(hilbert(sosfiltfilt(sos,w[l:h]),N=8192))[:h-l]
            b=k-120; z=b+int(np.argmax(y[b:k+121]))
            noise=[]
            for d in (-.022,-.012,.012,.022):
                lo,hi = (round((t+d+e)*FS)-l for e in (-.002,.002))
                if lo>=0 and hi<=len(y):
                    noise.extend(y[lo:hi+1])
            if not noise:
                break
            p.append((l+z)/FS)
            frags.append(20*np.log10((y[z]+1e-12)/(np.quantile(noise,.95)+1e-12)))
            clips.append(np.max(abs(w[max(l+z-45,0):l+z+46]))>=.9998)
        same = len(p)==len(tt) and len(p)>=2 and max(abs(np.diff(p)-np.diff(tt))) <= .002
        clash = any(np.min(abs(tt[:,None]-other[None,:]))<.004 for oi,_,other in rows if oi!=j)
        # The original 6-dB sensitivity also permits clipped/colliding marks: distinguish from only changing the cutoff.
        out[j]=(bool(same and min(frags,default=-100)>=10 and not any(clips) and not clash),
                bool(same and min(frags,default=-100)>=6))
    return out


def pair(rows,good,start_keys,seconds,reverse):
    own=[(p[0],p[-1],j) for j,a,p in rows if a==1]
    ext=[(p[0],p[-1],p,j) for j,a,p in rows if a!=1]
    econ=[s for s,e,p,j in ext if next(a for jj,a,pp in rows if j==jj)==0]
    full=[(p[0],p[-1],j) for j,_,p in rows if j in start_keys]
    def intersect(s,e,t,v):
        return max(t-e,s-v)
    def state(t):
        if any(s<t<e for s,e,j in own):
            return None
        completed=[e for s,e,j in own if e<t]
        return (float(t-max(completed)),sum(t-8<=s<t for s in econ)) if completed else None
    def outcome(s,e):
        return any(s+.020<t<e and good[j] for t,_,j in own)
    used=[]; answer=[]
    for (t,e,j) in sorted(full,reverse=reverse):
        if not good[j] or state(t) is None or any(intersect(t,e,*v)<0 for v in used):
            continue
        age,n=state(t); length=e-t; candidates=[]
        for g in range(4,math.floor((seconds-length-.5)*4)+1):
            s=g/4.; z=s+length
            if any(intersect(s,z,t0,t1)<1 for t0,t1,_ in full) or any(intersect(s,z,*v)<0 for v in used):
                continue
            if any(np.any((p>=s-.3)&(p<=z)) for _,_,p,_ in ext):
                continue
            sk=state(s)
            if sk is None:
                continue
            aa,nn=sk
            if abs(aa-age)>max(1.,.25*age) or abs(nn-n)>1:
                continue
            cost=abs(aa-age)/max(1.,.25*age)+abs(nn-n)
            candidates.append((cost,s,z))
        if candidates:
            _,s,z=min(candidates)
            answer.append((outcome(t,e),outcome(s,z)))
            used.extend([(t,e),(s,z)])
    return answer


def run(base,fetch=False):
    inventory=release_inventory()
    sheets={r:k for r,k in inventory.items() if r.endswith('.xls')}
    retrieve(base, {S19:BASE[S19], **sheets}, fetch)
    model=form_model(base/S19)
    print(f'Public worksheets: {len(sheets)}; prespecified duplicate second-tag views: {len(DUP)}.')
    data={}
    for rel in sorted(sheets):
        stem=Path(rel).stem
        if stem in DUP:
            continue
        rows=sheet(base/rel)
        eligible={j for j,a,ts in rows if a==0 and len(ts)==5 and model(ts)}
        if not eligible:
            continue
        source=f'S04/{stem}.flac'
        retrieve(base, {source:inventory[source]}, fetch)
        x=signal(base/source)
        flags=qa(x,rows)
        data[stem]={}
        for quality,col in [('10dB-clean',0),('6dB-broad',1)]:
            good={j:c[col] for j,c in flags.items()}
            for rev in (False,True):
                data[stem][quality,rev]=pair(rows,good,eligible,len(x)/FS,rev)
    print('Files with a broad incoming five-click form before excluding for event quality:',len(data))
    for quality,rev in [('10dB-clean',False),('10dB-clean',True),('6dB-broad',False)]:
        for name,mask in [('all',lambda s:True),('without-uncertain-B27',lambda s:s!=DISPUTED),
                          ('May23',lambda s:s.startswith('sw143')),('May20',lambda s:s.startswith('sw140'))]:
            flat=[a for s,z in data.items() if mask(s) for a in z[quality,rev]]
            counts=Counter(flat)
            table=[counts[q] for q in [(False,False),(False,True),(True,False),(True,True)]]
            print(quality, 'reverse' if rev else 'forward',name,'pairs',len(flat),'cue',sum(a for a,b in flat),
                  'control',sum(b for a,b in flat),'[00 01 10 11]',table)
    return data


if __name__=='__main__':
    pa=argparse.ArgumentParser(description=__doc__)
    pa.add_argument('data',type=Path); pa.add_argument('--fetch',action='store_true')
    args=pa.parse_args()
    run(args.data,args.fetch)
