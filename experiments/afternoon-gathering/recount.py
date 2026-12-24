"""Second program, written from plan.md, sharing no code with afternoon.py: rows by regex, dense design matrix with
year columns, Newton steps by Cholesky, sandwich error over days."""
import sys,re,zipfile,html,math
z=zipfile.ZipFile(sys.argv[1]); MANY=int(sys.argv[2])
st=[html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>",s))) for s in re.findall(r"<si>(.*?)</si>",z.read("xl/sharedStrings.xml").decode(),re.S)]
D={}
hdr=None
for row in re.findall(r"<row [^>]*>(.*?)</row>",z.read("xl/worksheets/sheet1.xml").decode(),re.S):
    v={}
    for col,att,body in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)>(.*?)</c>',row,re.S):
        m=re.search(r"<v>([^<]*)</v>",body)
        if m: v[col]=(st[int(m[1])] if 't="s"' in att else m[1]).strip()
    if hdr is None: hdr={n:c for c,n in v.items()}; continue
    g=lambda n: v.get(hdr[n],"")
    x=float(g("DateTime")); day=int((round(x*86400))//86400)
    if day==42470: continue
    s=round(x*86400)-day*86400
    d=D.setdefault(day,{"t":[],"y":None,"c":{}}); d["t"].append(s); d["y"]=d["y"] or (g("Year")[:4] or None)
    if g("Cluster"):
        c=d["c"].setdefault(g("Cluster"),[[],0]); c[0].append(s); m=re.match(r"\d+",g("Adults"))
        if m: c[1]=max(c[1],int(m[0]))
R=[]
for day,d in sorted(D.items()):
    t=sorted(d["t"]); cut=[0]+[i for i in range(1,len(t)) if t[i]-t[i-1]>7200]+[len(t)]
    for i,j in zip(cut,cut[1:]):
        a=t[i]; k=0
        while a+k*1200<=t[j-1]:
            lo=a+k*1200; hit=any(n>=MANY and min(q)<lo+1200 and max(q)>=lo for q,n in d["c"].values())
            R.append((day,d["y"],(lo+600)/3600,k/3,float(k==0),int(hit))); k+=1
ys=sorted({r[1] for r in R if r[5]}); R=[r for r in R if r[1] in ys]
X=[[r[2]-12.6,r[3]-3,r[4]]+[float(r[1]==y) for y in ys] for r in R]; p=len(X[0]); b=[0.]*3+[-2.5]*len(ys)
def inv(M):
    n=len(M); A=[m[:]+[float(i==j) for j in range(n)] for i,m in enumerate(M)]
    for i in range(n):
        q=max(range(i,n),key=lambda r:abs(A[r][i])); A[i],A[q]=A[q],A[i]; f=A[i][i]; A[i]=[a/f for a in A[i]]
        for r in range(n):
            if r!=i and A[r][i]: f=A[r][i]; A[r]=[a-f*c for a,c in zip(A[r],A[i])]
    return [r[n:] for r in A]
for it in range(15):
    H=[[0.]*p for _ in range(p)]; G=[0.]*p; U={}
    for x,r in zip(X,R):
        nz=[i for i in range(p) if x[i]]; m=1/(1+math.exp(-sum(b[i]*x[i] for i in nz))); e=r[5]-m; w=m*(1-m)
        u=U.setdefault(r[0],[0.]*p)
        for i in nz:
            G[i]+=e*x[i]; u[i]+=e*x[i]
            for j in nz: H[i][j]+=w*x[i]*x[j]
    V=inv(H); s=[sum(V[i][j]*G[j] for j in range(p)) for i in range(p)]; b=[a+c for a,c in zip(b,s)]
    if max(map(abs,s))<1e-9: break
k=len(U)
for i,(n,h) in enumerate((("clock",9),("followed",3))):
    se=math.sqrt(sum(sum(V[i][j]*u[j] for j in range(p))**2 for u in U.values())*k/(k-1))
    print(MANY,n,"x%.2f (%.2f to %.2f)"%tuple(math.exp(h*q) for q in(b[i],b[i]-2*se,b[i]+2*se)),"steps",len(R),"on",sum(r[5] for r in R),"days",len({r[0] for r in R if r[5]}))
