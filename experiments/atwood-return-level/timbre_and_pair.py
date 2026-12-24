"""Guard the simple movement comparison against confusing equal rhythm with equal released spectral class.

Reads reported categories, not a new measurement of formants or original recordings on other dates.
"""
import argparse,csv
from pathlib import Path
import numpy as np
from decimal import Decimal as D
from inputs import BASE, S01, S19, ROOT, retrieve
from other_wearers import times
from movement import pressure


VERSION='https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/'
SPECTRA={ 'S58B/codamd.csv':('e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899',VERSION+'codamd.csv'),
          'S58B/codasp.csv':('770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b',VERSION+'codasp.csv') }


def file_rows(p):
    with p.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))


def run(data,fetch=False,pair=False):
    retrieve(data,{**SPECTRA,S01:BASE[S01],S19:BASE[S19]},fetch)
    ann=file_rows(data/S19);orig=file_rows(data/S01)
    catalog={r['codaNUM2018']:r for r in ann};assert len(catalog)==len(ann)
    labels=[]
    for f in SPECTRA:
        src=file_rows(data/f);d={r['codanum']:r for r in src};assert len(d)==len(src);labels.append(d)
    md,sp=labels
    for i in ('5119','5120','5121','5122','5123','5453','5646',
              '6234','6289','6501','6720','6874','6940','6969'):
        r=catalog[i]; m=md[i]; a=sp[i]
        if (r['Focal']!='1.0' or m['focal']!='True' or a['focal']!='True' or
                m['whale']!=r['Name'] or a['whale']!=r['Name'] or
                m['codatype']!=a['codatype'] or m['codatype']!='1+1+3' or
                abs(D(r['Duration'])-D(m['Duration']))>D('.001')):
            raise ValueError('Ambiguous cross-source key '+i)
        print('wearer only',i,r['Name'],'reported hand, auto and per-click:',m['handv'],
              a['autovbycoda'],a['autovpkcodastr'])
    if not pair:return
    # Same 31 March encounter on two recorders. Both sources are identified
    # only according to the available *local* roles, not by the existence of two tags.
    inc,own,other_inc,other_own=[catalog[i] for i in ('6978','6969','7255','7268')]
    for row in (inc,own,other_inc,other_own):
        if sum(1 for v in orig if v['REC']==row['REC'] and v['Whale']==row['Whale'] and
               times(v)==times(row))!=1:raise ValueError('Not a unique original field row')
    def matches(x,y):
        g=tuple(np.diff(times(x)))
        z=[r for r in ann if r['Tag']==y['Tag'] and r['nClicks']==x['nClicks'] and
           max(abs(a-b) for a,b in zip(g,np.diff(times(r))))<=D('.001')]
        return [r['codaNUM2018'] for r in z]
    if matches(own,other_own)!=['7268'] or matches(other_own,own)!=['6969']:
        raise ValueError('Return did not have a reciprocal interval match')
    for a,b in [(own,other_own),(inc,other_inc)]:
        diff=1000*np.array(np.diff(times(a))-np.diff(times(b)),dtype=float)
        print('absolute component ICI differences, ms:',a['codaNUM2018'],b['codaNUM2018'],
              abs(diff).round(4).tolist())
    for first,second in ((inc,own),(other_inc,other_own)):
        lead=float(1000*(times(first)[-1]-times(second)[0]))
        print('local catalogue',first['Tag'],'second leads fifth by',round(lead,3),'ms; wearer flags:',
              first['Focal'],second['Focal'])
    with (ROOT/'experiments/frame-qc/files.tsv').open() as f:manifest={r[0]:r for r in csv.reader(f,delimiter='\t')}
    for row in (own,other_own):
        name='sw15_'+row['Tag'][2:]+'prh10.mat'; rel='S06/'+name
        r=manifest[name]; pin,url=r[1],r[-1]
        try:retrieve(data,{rel:(pin,url.replace('data.mendeley.com','elsevier.digitalcommonsdata.com'))},fetch)
        except OSError:
            if not fetch:raise
            retrieve(data,{rel:(pin,url)},fetch)
        z=pressure(data/rel);t=float(row['TsTo'])
        for e in (-2.,0.,2.):
            vals=z[np.rint((t+e+np.array([-30.,-10.,-5.,0.,5.,10.,30.]))*10).astype(int)]
            print('tagged animal, not necessarily caller:',row['Name'],e,'s sensor offset, m',np.round(vals,2).tolist())


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('data',type=Path)
    p.add_argument('--fetch',action='store_true');p.add_argument('--second-recorder',action='store_true')
    a=p.parse_args();run(a.data,a.fetch,a.second_recorder)
