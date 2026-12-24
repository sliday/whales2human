"""After the score: can the test see phrases with the largest clan alone, and without it? Usage: python3 by_clan.py S02.csv"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score as s
T,n,a=s.pacific(sys.argv[1]); 
for lab,U in (('REG only',[t for t in T if t['group']=='REG']),('without REG',[t for t in T if t['group']!='REG'])):
    for ph in (5,10,20):
        h,m=0,[]
        for k in range(10):
            C,x=s.planted(U,n,a,1.0,100+k,ph); m.append(x); h+=s.test(U,n,a,k,99,C)[2]<=.025
        print(lab,ph,'moved',sum(m)/10,'found',h,'of 10',flush=True)
    r,N,p,*_=s.test(U,n,a,5,400); print(lab,'real',r,'shuffled',round(N.mean(),1),'p',round(p,3),flush=True)
