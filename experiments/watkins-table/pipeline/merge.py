"""Join candidates that are copies of one moment: same cue (channels), overlapping cues of a tape, or equal gaps within 5 ms. Writes groups.json. Used only for the first finder, which was dropped. Its factor .75 on tape positions is wrong: positions are true seconds, see recuts.py."""
import csv,json,re,sys,collections,numpy as np
def sec(s):
    v=0.
    for p in s.split(':'): v=v*60+float(p)
    return v
def cue(c):
    """(buffer key, seconds inside it) or None. '455  B23.75  1.628' -> ('455 B23.75',1.628); 'a-b' -> ('',a)"""
    p=c.replace('B',' B').split()
    try:
        if len(p)>=3: return ' '.join(p[:-1]).replace('  ',' '),sec(p[-1])
        if len(p)==1 and '-' in p[0]: return '',sec(p[0].split('-')[0])
        if len(p)==1: return 'x',sec(p[0].lstrip('B'))
    except ValueError: pass
    return None
if __name__=='__main__':
    T={r['id']:r for r in csv.DictReader(open('tech.csv'))}; D=[json.loads(l) for l in open('scan.jsonl')]; I=[]
    for d in D:
        r=T[d['id']]; q=cue(r['cue']); z=float(r['cut_size'] or 0)
        if q and z and abs(int(r['frames'])/z/int(r['rate_flac'])-.75)<.03: q=(q[0],q[1]*.75)   # catalogue seconds of these rows are 4/3 too long
        for i,c in enumerate(d['fw']): I.append(dict(id=d['id'],i=i,tape=d['id'][:5],cue=T[d['id']]['cue'],buf=q,**c))
    par=list(range(len(I)))
    def root(a):
        while par[a]!=a: a=par[a]
        return a
    by=collections.defaultdict(list)
    for a,c in enumerate(I): by[c['tape']].append(a)
    why=collections.Counter()
    for t,L in by.items():
        for x,a in enumerate(L):
            for b in L[x+1:]:
                A,B=I[a],I[b]; ta,tb=np.array(A['t']),np.array(B['t'])
                if A['id']==B['id']: continue
                w=None
                if A['cue']==B['cue'] and A['cue']:
                    if ta[0]<=tb[-1] and tb[0]<=ta[-1]: w='channel'
                elif A['buf'] and B['buf'] and A['buf'][0]==B['buf'][0] and A['buf'][0]!='x':
                    u,v=A['buf'][1],B['buf'][1]
                    if ta[0]+u<=tb[-1]+v and tb[0]+v<=ta[-1]+u: w='cue'
                    elif A['buf'][0]: continue   # same buffer, other time: two moments however alike the gaps
                if not w and len(ta)==len(tb) and len(ta)>=4 and np.abs(np.diff(ta)-np.diff(tb)).max()<=.005: w='gaps'
                if not w and len(ta)==len(tb)==3 and np.abs(np.diff(ta)-np.diff(tb)).max()<=.002: w='gaps3'
                if w: why[w]+=1; par[root(a)]=root(b)
    G=collections.defaultdict(list)
    for a in range(len(I)): G[root(a)].append(I[a])
    O=[]
    for g in G.values():
        g.sort(key=lambda c:(-c['closed'],-len(c['t']),-max(c['lv']))); O.append(dict(best=g[0],copies=[[c['id'],c['i']] for c in g]))
    O.sort(key=lambda o:(o['best']['id'],o['best']['i'])); json.dump(O,open('groups.json','w'))
    print('candidates',len(I),'links',dict(why),'moments',len(O),'closed',sum(o['best']['closed'] for o in O),'tapes',len(by))
