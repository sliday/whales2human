"""Tapes named in the published Caribbean table (S28V, sheet by recording, 1981 to 1995) against the codas found here: same tape, same click count, every gap within 10 ms; beside it equal numbers of codas drawn from the other tapes."""
import zipfile,re,collections,json,sys,random
z=zipfile.ZipFile(sys.argv[1]); s=[''.join(re.findall(r'<t[^>]*>([^<]*)',x)) for x in re.findall(r'<si>(.*?)</si>',z.read('xl/sharedStrings.xml').decode(),re.S)]
E=collections.defaultdict(list)
for i in(1,2):
    for r in re.findall(r'<row [^>]*>(.*?)</row>',z.read(f'xl/worksheets/sheet{i}.xml').decode(),re.S)[1:]:
        v=[(re.match(r'[A-Z]+',re.search(r'r="([A-Z]+)',a)[1])[0],s[int(v)] if 't="s"' in a else v) for a,v in re.findall(r'<c ([^>]*)>(?:<f>.*?</f>)?<v>([^<]*)</v>',r)]; w=[b for _,b in v]
        if i==1 and w[0][:2]=='19': E[re.sub(r'\D','',w[1])[:5]].append([float(q) for q in w[5:] if re.fullmatch(r'[\d.E-]+',q) and 0<float(q)<5])
print({k:len(v) for k,v in sorted(E.items())})
K=[k for k in json.load(open(sys.argv[2])) if k['conf']!='low' and not k['same_as']]; mine=collections.Counter(k['cut'][:5] for k in K); q=collections.Counter(); random.seed(1)
def hit(k,L): return any(len(g)==len(k['gaps']) and max(abs(a-b) for a,b in zip(g,k['gaps']))<=.01 for g in L)
for k in K:
    t=k['cut'][:5]
    if k['how']!='finder' or not E.get(t): continue
    o=[g for u in E if u!=t and u[:2]!=t[:2] for g in E[u]]; q[t,'n']+=1; q[t,'same']+=hit(k,E[t]); q[t,'other']+=sum(hit(k,random.sample(o,min(len(o),len(E[t])))) for _ in range(50))/50
for t in sorted(mine): print(t,'found here',mine[t],'published',len(E.get(t,[])),'with gaps',q[t,'n'],'twin on same tape',q[t,'same'],'twin among other years',round(q[t,'other'],1))
