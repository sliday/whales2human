"""Descriptive consecutive-start audit after inspecting the March 31 lines."""
from pathlib import Path
from runpy import run_path
import json
import sys
import csv

D = run_path(str(Path(__file__).with_name('detail.py')))
R = D['R']
S = R['S']


def triples(tags,indices):
    for k,i in enumerate(tags[:-2]):
        tri = tags[k:k+3]
        if all(r['i'] in indices for r in tri) and R['stable'](tri):
            yield tri


def runs(aa,bb,v,delay):
    ix = {r['i']:k for k,r in enumerate(aa)}
    iy = {r['i']:k for k,r in enumerate(bb)}
    chains = []
    for a,b,dt in D['nearby'](v,bb,delay,0):
        join = False
        if chains:
            x,y = chains[-1][-1]
            join = (ix[a['i']]==ix[x['i']]+1 and iy[b['i']]==iy[y['i']]+1 and
                    1250000<=a['t']-x['t']<=10*S and 1250000<=b['t']-y['t']<=10*S)
        if not join:
            chains.append([])
        chains[-1].append((a,b))
    return [q for q in chains if len(q)>=3]


def main(root,file):
    d = json.loads(file.read_text())
    rows,blocks = D['src']['inputs'](root)
    bounds = D['src']['Motion'](root).bounds
    with (root/'retagged.csv').open(encoding='utf-8-sig') as f:
        types = {k:r['guy_coda_type'] for k,r in enumerate(csv.DictReader(f),2)}

    def sequence(tag):
        a,b = bounds[tag]
        return sorted([r for r in rows.values() if r['tag']==tag and r['own'] and
                       a*S<=r['t']<b*S and R['allowed'](tag,r['t'])],
                      key=lambda q:(q['t'],q['i']))

    for rev in [0,1]:
        shifts = list(range(-9,10))
        totals = {s:[] for s in shifts}
        drift = {True:[],False:[]}
        for a,b,o in R['PAIRS']:
            if a in ('061b','133a'):
                continue
            if rev:
                a,b,o = b,a,-o
            v = [r for r in d['starts'+str(rev)] if r['tag']==a]
            aa,bb = sequence(a),sequence(b)
            for s in shifts:
                chains = runs(aa,bb,v,o+s*S)
                totals[s].extend(chains)
                for q in chains:
                    print('reverse',rev,'shift',s,a,[(x['i'],y['i'],types[x['i']],types[y['i']],
                          (y['t']+o+s*S-x['t'])/1000,x.get('reciprocal') if not s else None)
                          for x,y in q])
            for t in triples(aa,{z['i'] for z in v}):
                for u in triples(bb,{z['i'] for z in bb}):
                    gaps = [y['t']+o-x['t'] for x,y in zip(t,u)]
                    if abs(gaps[0])<=10*S:
                        drift[abs(gaps[0])<=250000].append(
                            (max(abs(y-gaps[0]) for y in gaps)<=250000,
                             a,t[0]['i'],u[0]['i']))
        print('runs and dates',rev,[(s,len(q),len({c[0][0]['day'] for c in q}))
              for s,q in totals.items()])
        for near,opps in drift.items():
            print('realign, reverse, near, hits, total',rev,near,sum(q[0] for q in opps),
                  len(opps),[q[1:] for q in opps if q[0]])


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
