"""The wearers' own 1+1+3 and 5R1 in real dives and while sinking gently. After the score, on the same tags.

  dives.py INPUTS         INPUTS holds retagged.csv. Prints totals only
"""
import csv,os,sys; from collections import defaultdict
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); HERE=os.path.dirname(os.path.abspath(__file__)); SLOW=.925   # the dip between the two forms in DominicaCodas.csv
rows=lambda f:list(csv.DictReader(open(f,encoding="utf-8-sig"))); name=lambda t:"sw"+t[5:]
on={name(r["tag"]):(float(r["on_whale_s"]),float(r["off_whale_s"])) for r in rows(HERE+"/../behaviour-labels/deployments.csv")}; sit=defaultdict(list)
for r in rows(HERE+"/situations.csv"): sit[name(r["tag"])].append((float(r["start_s"]),float(r["end_s"]),r["situation"]))
gaps=lambda r:tuple(round(float(r[f"ICI{i}"]),3) for i in range(1,5)); t=lambda r:float(r["TsTo"])
own=[r for r in rows(sys.argv[1]+"/retagged.csv") if r["Focal"] not in("","0","0.0") and int(float(r["nClicks"]))==5 and r["Tag"] in on and on[r["Tag"]][0]<=t(r)<=on[r["Tag"]][1]]
who=defaultdict(set); [who[r["Tag"][2:5],gaps(r)].add(r["Tag"]) for r in own]; n=len(own); own=[r for r in own if len(who[r["Tag"][2:5],gaps(r)])==1]; print(f"own codas of five clicks {len(own)}, left out because two wearers are credited {n-len(own)}")
C=[(r["Tag"],r["decision_tree_coda_type"],float(r["Duration"]),next((w for a,b,w in sit[r["Tag"]] if a<=t(r)<b),"none")) for r in own]
for w,s in (("real dive","deep_descent"),("sinking gently","sinking_shallow")):
    x=[c for c in C if c[3]==s and c[1]=="1+1+3"]; print(f"{w}: 1+1+3 {len(x)} on {len({c[0] for c in x})} tags, of them {SLOW} s or longer {sum(c[2]>=SLOW for c in x)}; 5R1 {sum(c[3]==s and c[1]=='5R1' for c in C)}")
print("5R1 anywhere else",sum(c[1]=="5R1" and c[3] not in("deep_descent","sinking_shallow") for c in C)); print("mean 1+1+3 on tags with two or more in real dives and two or more elsewhere:")
for k in sorted(on):
    a,b=[[c[2] for c in C if c[0]==k and c[1]=="1+1+3" and (c[3]=="deep_descent")==q] for q in(True,False)]
    if len(a)>1 and len(b)>1: print(f"  {k}: real dives {sum(a)/len(a):.2f} s ({len(a)}), elsewhere {sum(b)/len(b):.2f} s ({len(b)})")
