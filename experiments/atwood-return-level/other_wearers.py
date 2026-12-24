"""Does the same fifth-relative entrance time recur, and what were those wearers doing?
Descriptive transfer, not a test of what triggers an entrance. See README for selection.
"""
import argparse
import csv
from collections import defaultdict, Counter
from datetime import date
from decimal import Decimal as D
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from inputs import BASE, S01, S19, ROOT, retrieve


def field_day(row):
    dd, mm, yy = row['Date'].split('-')
    # Numeric and Hebrew spellings sometimes designate one and the same field day.
    m = int(mm) if mm.isdigit() else {'מרץ':3,'מאי':5}[mm]
    ds = date(int(yy), m, int(dd))
    if int(row['Tag'][2:5]) != ds.timetuple().tm_yday:
        raise ValueError('Tag day-of-year disagrees with annotated date')
    return ds.isoformat()


def times(row):
    ts = [D(row['TsTo'])]
    for i in range(1, int(row['nClicks'])):
        gap = D(row[f'ICI{i}'])
        if not gap.is_finite() or gap <= 0: return (ts[0],)
        ts.append(ts[-1]+gap)
    return tuple(ts)


def original_labels(data):
    tables = []
    for rel in (S01, S19):
        with (data/rel).open(encoding='utf-8',newline='') as f: tables.append(list(csv.DictReader(f)))
    original, annotated = tables
    stamp = {}
    lookup, sections = defaultdict(list), defaultdict(list)
    for i,row in enumerate(original):
        t=times(row); stamp[i]=t
        sections[row['REC']].append(i)
        if len(t)>1: lookup[row['Whale'],t].append(i)
    broad = defaultdict(list); failed=0
    for a in annotated:
        ds=field_day(a)
        if a['guy_coda_type'] != '1+1+3' or a['decision_tree_coda_type'] != '1+1+3' or a['nClicks']!='5':continue
        hits=[i for i in lookup[a['Whale'],times(a)] if original[i]['REC'].startswith(a['Tag'])]
        if len(hits)==1:broad[hits[0]].append((a,ds))
        else:failed+=1
    singles={i:v[0] for i,v in broad.items() if len(v)==1}
    print('Broad fives mapping once in original + retag:',len(singles),'unmapped/ambiguous labels:',failed)
    return original, sections, stamp, singles


def trials(data):
    orig, sections, stamp, broad = original_labels(data)
    all_cues=[]; width=D('.3')
    for i,(a,ds) in broad.items():
        if ds=='2015-03-02' or a['Focal']!='0.0' or a['Whale']=='1': continue
        sec=sections[orig[i]['REC']]; end=stamp[i][-1]; start=end-width
        if stamp[i][0]>start:continue
        # Exclude if a preceding wearer train still covers the start, or another
        # non-wearer row overlaps it. With no usable end, count only its start.
        if any((orig[j]['Whale']=='1' and stamp[j][0]<start<=stamp[j][-1]) or
               (j!=i and orig[j]['Whale']!='1' and stamp[j][0]<=end and stamp[j][-1]>=start)
               for j in sec):continue
        marks=[j for j in sec if orig[j]['Whale']=='1' and start<=stamp[j][0]<end
               and j in broad and broad[j][1]==ds and broad[j][0]['Focal']=='1.0']
        if len(marks)<=1:all_cues.append((ds,a['Tag'],i,end,marks))
    tags={d:min(t for day,t,*_ in all_cues if day==d) for d in {v[0] for v in all_cues}}
    kept=[v for v in all_cues if v[1]==tags[v[0]]]
    bins=Counter(); cases=[]
    for ds,tag,i,e,q in kept:
        if not q:continue
        j=q[0]; dt=e-stamp[j][0]
        bins[min(2,int(dt/D('.1')))]+=1
        w=broad[j][0];cases.append((ds,tag,broad[i][0]['codaNUM2018'],w['codaNUM2018'],
                                     w['Name'],float(dt),float(stamp[j][0])))
    print('Selected incoming fives:',len(kept),'field dates:',len(tags),
          'wearer starts closest/middle/farthest fifth-relative bin:',[bins[i] for i in range(3)])
    return sorted(cases)


def run(data, fetch=False):
    retrieve(data,{p:BASE[p] for p in (S01,S19)},fetch)
    rows = trials(data)
    # The existing manifest from lead-runs records source owner DOI, source file ID
    # and SHA-256. There are three pressure files, one per observed date with a mark.
    with (ROOT/'experiments/lead-runs/motion.tsv').open() as f:
        urls={r[0]:(r[1],r[-1]) for r in csv.reader(f,delimiter='\t')}
    curves={}
    for day,tag,inc,w,name,dt,t in rows:
        fn='sw'+day[2:4]+'_'+tag[2:]+'prh10.mat'; rel='S06/'+fn
        if fn not in curves:
            sha,url=urls[fn]
            # Direct steward endpoint; alternative host serves the same file+checksum.
            try: retrieve(data,{rel:(sha,url.replace('data.mendeley.com','elsevier.digitalcommonsdata.com'))},fetch)
            except OSError:
                if not fetch:raise
                retrieve(data,{rel:(sha,url)},fetch)
            m=loadmat(data/rel,squeeze_me=True,variable_names=['fs','p'])
            if m['fs']!=10 or np.ndim(m['p'])!=1:raise ValueError('Expected 10-Hz pressure series')
            curves[fn]=m['p']
        z=curves[fn][np.rint((t+np.array([-30.,-5.,0.,5.,30.]))*10).astype(int)]
        if not np.isfinite(z).all():raise ValueError('Pressure missing')
        print(day,tag,'incoming',inc,'wearer',w,name,'lead_ms',round(dt*1000,3),
              'depth_m(-30,-5,0,+5,+30 s)',np.round(z,2).tolist())


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('data',type=Path);ap.add_argument('--fetch',action='store_true')
    args=ap.parse_args();run(args.data,args.fetch)
