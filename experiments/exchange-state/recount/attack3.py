import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from recount import *
import itertools
dep,cod,win=load();ex=build(dep,cod,win);S=Set(ex,OPN);H=Set(ex,HLD);part=sys.argv[1]
if part=='exact':
    V=H.Z@train(S.Z,S.y);tg=sorted(set(H.tag));ix=[np.where(H.tag==t)[0] for t in tg];o=avg(pairs(V,H.y,H.enc,HLD));n=[];
    for r in itertools.product(*[range(len(i)) for i in ix]):
        y=H.y.copy()
        for i,k in zip(ix,r): y[i]=np.roll(H.y[i],k)
        n.append(avg(pairs(V,y,H.enc,HLD)))
    n=np.array(n);print('EXACT held: all %d rotations, %d reach %.4f, p=%.4f, mean %.3f'%(len(n),np.sum(n>=o-1e-12),o,np.mean(n>=o-1e-12),n.mean()))
    acc=lambda V,T:(np.mean(V.argmax(1)==T.y),[[int(np.sum((T.y==a)&(V.argmax(1)==b))) for b in range(3)] for a in range(3)])
    print('plain 3-way naming, open',acc(loo(S,S.y),S),'held',acc(V,H),'(rows true D U S, columns named)')
    for q in(.5,.6,.7): print('median coda duration < %.1f s:'%q,{CL[a]:'%d of %d'%(sum(np.median([c[1] for c in x['e']])<q for x in ex if x['y']==a),sum(x['y']==a for x in ex)) for a in range(3)})
    print('DOWN exchanges that are not short:',[(x['tag'],int(x['t0']),len(x['e'])) for x in ex if x['y']==0 and np.median([c[1] for c in x['e']])>=.6])
    for x in ex:
        p,fs=depth(x['tag']);z=p[int(x['t0']*fs):int(x['t1']*fs)+1]
        if z.min()<-3 or np.abs(np.diff(z)).max()*fs>10: print('DEPTH GLITCH in kept exchange',x['tag'],int(x['t0']),CL[x['y']],'min %.1f, largest speed %.0f m/s'%(z.min(),np.abs(np.diff(z)).max()*fs))
if part=='recut':
    no10=[j for j in range(13) if j!=9]
    for nm,f,c in(('A recut: no 5R',lambda c:not c[3].startswith('5R'),no10),('A recut: other whales',lambda c:not c[4],None)):
        e=build(dep,{t:[q for q in cod[t] if f(q)] for t in cod},win);show(nm,Set(e,OPN,c),Set(e,HLD,c),2000)
    G=Set(ex,OPN);J=Set(ex,HLD);m,s=S.X.mean(0),S.X.std(0);G.Z=(S.X-m)/s;J.Z=(H.X-m)/s;show('no scaling inside encounters',G,J,2000)
