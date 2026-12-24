"""One channel per moment: cuts of a tape with the same cue string and length are channels of one moment; keep the one with most clicks. Writes uniq.csv."""
import csv,json,collections,sys
T={r['id']:r for r in csv.DictReader(open('out/tech.csv'))}; D=[json.loads(l) for l in open('out/scan.jsonl')]; G=collections.defaultdict(list)
for d in D:
    r=T[d['id']]; G[(r['tape'],r['cue'] or d['id'],round(d['dur'],1))].append(d)
U=[]
for k,v in G.items():
    b=max(v,key=lambda d:(max(d['n']),d['id'])); U.append((b['id'],round(b['dur'],2),max(b['n']),' '.join(sorted(d['id'] for d in v))))
w=csv.writer(open('out/uniq.csv','w')); w.writerow(['id','dur','clicks','cuts']); w.writerows(sorted(U))
if __name__=='__main__':
    print('moments',len(U)); 
    for a,b in((0,.5),(.5,3),(3,6),(6,15),(15,60),(60,1e9)):
        v=[u for u in U if a<=u[1]<b]; c=[u for u in v if u[2]>=3]; print(a,b,len(v),'>=3 clicks',len(c),'sum s',round(sum(u[1] for u in c)))
