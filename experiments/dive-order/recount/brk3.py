import sys; sys.path.insert(0,sys.argv[1])
from recount import *
X=prep(read_xlsx(sys.argv[1]+'/konrad.xlsx'))
D0,_=build(X); J0=joints(D0); K0=keep_pairs(J0)
def whales(J,tag,draws=20000,minn=12):
    n=Counter()
    for j in J: n[j['first']]+=1; n[j['second']]+=1
    ws=sorted(w for w in n if n[w]>=minn); ix={w:i for i,w in enumerate(ws)}; days=sorted({j['day'] for j in J}); dx={d:i for i,d in enumerate(days)}
    M=np.zeros((len(days),len(ws)))
    for j in J:
        if j['first'] in ix: M[dx[j['day']],ix[j['first']]]+=1
        if j['second'] in ix: M[dx[j['day']],ix[j['second']]]-=1
    N=np.array([n[w] for w in ws]); sdv=np.sqrt((M**2).sum(0))
    r=np.random.default_rng(2); S=np.concatenate([(r.integers(0,2,(2000,len(days)))*2.-1)@M for _ in range(draws//2000)])
    T=lambda s:(s**2/N).sum(-1); real=M.sum(0)
    z0=abs(real)/sdv; zz=(abs(S)/sdv).max(1)
    print(tag,'whales',len(ws),'uneven-firsts p %.4f'%((1+(T(S)>=T(real)-1e-9).sum())/(1+draws)),'| one at a time, corrected for all whales:',
      [(ws[i],'%.0f%%'%(50+50*real[i]/N[i]),'z %.1f'%z0[i],'p %.4f'%((1+(zz>=z0[i]-1e-9).sum())/(1+draws))) for i in np.argsort(-z0)[:4]])
whales(J0,'all'); whales([j for j in J0 if '5562' not in(j['first'],j['second'])],'no 5562'); 
whales([j for j in J0 if j['year']!=2015],'no 2015'); whales([j for j in J0 if j['year']!=2015 and '5562' not in(j['first'],j['second'])],'no 2015 no 5562')
print('tagged whale: first or second')
tg={(x['w'],x['day']) for x in X if x['part'].upper().startswith('TAG') and x['w']}
print(' whale-days with a TAG row',len(tg))
a=[(j['first'],j['day']) in tg for j in J0]; b=[(j['second'],j['day']) in tg for j in J0]
print(' only first tagged',sum(p and not q for p,q in zip(a,b)),'only second tagged',sum(q and not p for p,q in zip(a,b)))
K=[j for j in J0 if (j['first'],j['day']) not in tg and (j['second'],j['day']) not in tg]; show('no tagged whale that day',run(keep_pairs(K)))
print('AU years',sorted(Counter(v['year'] for v in D0 if v['org']=='AU').items()),'DAL years',sorted(Counter(v['year'] for v in D0 if v['org']=='DAL').items()))
print('row order against time inside equal seconds irrelevant; negative steps in row time:',sum(b['t']<a['t'] for a,b in zip(X,X[1:])))
print('== 5562, by gap'); 
for lo,hi in((1,2),(3,5),(6,10),(11,30),(31,300)):
    L=[j for j in joints(D0,lo=1) if lo<=j['dt']<=hi and '5562' in(j['first'],j['second'])]; print('  ',lo,hi,sum(j['first']=='5562' for j in L),len(L))
print('== pair score by gap (habit from all other days)'); H=defaultdict(list)
for j in K0: H[frozenset((j['first'],j['second']))].append(j)
B=defaultdict(lambda:[0,0])
for j in K0:
    h=[k for k in H[frozenset((j['first'],j['second']))] if k['day']!=j['day']]; a=sum(k['first']==j['first'] for k in h)
    b='3-5' if j['dt']<=5 else '6-10' if j['dt']<=10 else '11-30' if j['dt']<=30 else '31-300'; B[b][1]+=1; B[b][0]+=1 if 2*a>len(h) else .5 if 2*a==len(h) else 0
print('  ',{k:'%.1f%% of %d'%(100*v[0]/v[1],v[1]) for k,v in B.items()})
s=1-303/2/303
print('simple yardsticks: photographs earlier-listed ID (smaller number) goes first',sum(int(j['first'])<int(j['second']) for j in K0 if j['first'].isdigit() and j['second'].isdigit()),'of',len(K0))
L=[j for j in J0 if j['year']!=2015 and '5562' not in(j['first'],j['second'])]
show('no 2015, no 5562 |oth',run(keep_pairs(L))); show('no 2015, no 5562 |ear',run(keep_pairs(L),'earlier'))
