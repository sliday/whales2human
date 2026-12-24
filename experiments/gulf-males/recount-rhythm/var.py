import sys,os; sys.path.insert(0,'.')
import numpy as np
from bcd import *
rng=np.random.default_rng(41); v=('aug_loso',.7,20)
lab={s:labels(s,*v) for s in S}
print('D no edge-recording rule',sumD(visits(*v,edge=False,relabel=lab),rng))
V=visits(*v,relabel=lab); f,l=V[:,2],V[:,3]; print('D exactly one of three slow, none on other side',int(((f==1)&(l==0)).sum()),int(((l==1)&(f==0)).sum()),'two or three',int(((f>1)&(l==0)).sum()),int(((l>1)&(f==0)).sum()))
for md in (12,24,48): print('D visits >=',md*5,'min',sumD(visits(*v,mind=md,relabel=lab),rng))
for br in (24,48,96): print('D break',br*5,'min',sumD(visits(*v,brk=br,relabel=lab),rng))
for br in (24,48,144,288): R=rowsC(*v,brk=br,relabel=lab); print('C break',br/12,'h episodes',len(R),[countC(R,g,rng) for g in (0,6,12)])
for cov in (0,.9,1): R=rowsC(*v,cov=cov,relabel=lab); print('C recorded >=',cov,len(R),[countC(R,g,rng) for g in (0,6,12)])
R=rowsC(*v,relabel=lab)
print('C middle-only episodes / with a large slot:')
big=np.array([(lab[S[r[0]]][0][r[4]:r[5]+1]==2).any() for r in R]); print('  no large',(~big).sum(),[countC(R[~big],g,rng) for g in (0,6,12)],'with large',big.sum(),[countC(R[big],g,rng) for g in (0,6,12)])
print('C nothing small within g on EITHER side but other side free after g: (first small later than g after; before later than g too) nearest comparison')
for g in (6,12): 
    k=(R[:,2]>=g)&(R[:,3]>=g); print('  gap',g*5,'isolated episodes',k.sum(),'after-only',int((k&(R[:,3]<999)&(R[:,2]==999)).sum()),'before-only',int((k&(R[:,2]<999)&(R[:,3]==999)).sum()),'both',int((k&(R[:,2]<999)&(R[:,3]<999)).sum()),'neither',int((k&(R[:,2]==999)&(R[:,3]==999)).sum()))
print('all episodes: both sides',int(((R[:,2]<999)&(R[:,3]<999)).sum()),'neither',int(((R[:,2]==999)&(R[:,3]==999)).sum()))
for w in ((1,2),(1,),(2,)): print('B for classes',w,taskB(*v,which=w))
for br in (72,288): print('B join',br/12,'h',taskB(*v,brk=br))
