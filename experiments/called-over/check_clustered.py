"""Reviewer: can the planned test see a reaction of 1 coda in 20 that is bunched on some days? Uses the functions of score.py.
python -I experiments/called-over/check_clustered.py experiments/called-over DIR"""
import importlib.util,random,sys,os,collections,multiprocessing as mp
spec=importlib.util.spec_from_file_location('s',sys.argv[1]+'/score.py');S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)
CTX=[]
def w(a):
    seed,kind,q,share=a
    rng=random.Random(str(a)); rows=[]
    for g in CTX:
        new=S.swap(rng,g,kind,q if rng.random()<share else 0)
        G=S.Group(S.codas(new,screen=False)); rows.append(S.tally(G,S.reactable(G)))
    e=S.effect(S.add(rows)); return S.verdict(rows),e[0],e[1]
if __name__=='__main__':
    d=S.load(sys.argv[2])
    CTX.extend([[S.clean([x for x in r if len(x[0])>=2]) for r in recs] for c in S.MAIN for recs in d[c].values()])
    with mp.get_context('fork').Pool(3) as p:
        for kind in('longer','shorter'):
            for q,sh in((.05,1),(.1,.5),(.2,.25)):
                r=p.map(w,[(i,kind,q,sh) for i in range(100)])
                print(kind,q,'in share of days',sh,collections.Counter(x[0] for x in r),'mean',round(sum(x[1] for x in r)/100,1),round(sum(x[2] for x in r)/100,1),flush=True)
