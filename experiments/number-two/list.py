"""Which programs follow a caller number through a file or a tag? Rule: rule.md, step 1.

  python3 -I experiments/number-two/list.py REPO OUTDIR     writes programs.csv and pages.csv

Reads source text only. It runs none of the programs.

Corrected on 24 December 2026 after a review by @DenisSergeevitch: the first version lost a number that was stored as
role[i] = ..., and more. The added lines ask for s.level (0 is the first version) or NEW. Both files give the class of
the first version next to the new one, and "-" for a program or a page that it did not take in. See the note in rule.md.
"""
import ast,collections,csv,os,pathlib,re,subprocess,sys
R=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.')
py=[p for p in subprocess.run(['git','ls-files','*.py'],cwd=R,capture_output=True,text=True).stdout.split()]
md=[p for p in subprocess.run(['git','ls-files','*.md'],cwd=R,capture_output=True,text=True).stdout.split()]
src={p:(R/p).read_text(errors='replace') for p in py}
bystem=collections.defaultdict(list)
for p in py: bystem[pathlib.Path(p).stem].append(p)
imp={}
for p,s in src.items():
    names=set(re.findall(r'^\s*(?:from|import)\s+([\w\.]+)',s,re.M))|set(re.findall(r'^\s*import\s+([\w, ]+)',s,re.M))|set(re.findall(r'["\']([\w\-/\.]+)\.py["\']',s))
    out=set()
    for n in names:
        for q in n.split(','):
            q=re.split(r'[\./]',q.strip().split(' ')[0])[-1]
            c=bystem.get(q,[])
            if not c: continue
            d=os.path.dirname(p)
            same=[x for x in c if os.path.dirname(x)==d]
            par=[x for x in c if d.startswith(os.path.dirname(x))]
            out|=set(same or par or (c if len(c)==1 else []))
    imp[p]=out-{p}
def closure(p):
    seen={p};st=[p]
    while st:
        for q in imp[st.pop()]:
            if q not in seen: seen.add(q);st.append(q)
    return seen
clo={p:closure(p) for p in py}
mds={m:(R/m).read_text(errors='replace') for m in md}
stand=[m for m in md if m.startswith(('theories/current/','discoveries/'))]
E=mds['experiments/README.md']
def slug(h):
    h=re.sub(r'\[([^\]]*)\]\([^)]*\)',r'\1',h).strip().lower()
    h=re.sub(r'[^\w\- ]','',h); return h.replace(' ','-')
sec={}  # doc -> anchor -> text
def sections(m):
    if m in sec: return sec[m]
    s=mds[m]; out={}; hs=list(re.finditer(r'^(#+) (.*)$',s,re.M)); c=collections.Counter()
    for i,h in enumerate(hs):
        a=slug(h[2]); k=a if not c[a] else f'{a}-{c[a]}'; c[a]+=1
        end=next((x.start() for x in hs[i+1:] if len(x[1])<=len(h[1])),len(s))
        out[k]=s[h.start():end]
    for a in re.finditer(r'<a (?:id|name)="([^"]+)"',s):
        n=next((x.start() for x in hs if x.start()>a.start()+200),len(s)); out.setdefault(a[1],s[a.start():n])
    sec[m]=out; return out
def progs_in(text,d):
    o=set()
    for l in re.findall(r'[\w\-/\.]+\.py',text):
        for q in (os.path.normpath(os.path.join(d,l)),os.path.normpath(l)):
            if q in src: o.add(q);break
        else:
            c=bystem.get(pathlib.Path(l).stem,[])
            if len(c)==1:o.add(c[0])
    return o
def page_programs(m,new=True):
    s=mds[m];d=os.path.dirname(m);o=progs_in(s,d);via=set()
    if new:                                                    # a link into a folder of experiments that has the name of the page
        for l in re.findall(r'\]\(([^)#\s]+)',s):
            q=os.path.normpath(os.path.join(d,l)).split('/')
            if len(q)>2 and q[0]=='experiments' and norm(q[1])==norm(pathlib.Path(m).stem): o|={p for p in py if p.startswith(f'experiments/{q[1]}/')}
    for l,a in re.findall(r'\]\(([^)#\s]*)#([^)\s]+)\)',s):
        q=os.path.normpath(os.path.join(d,l)) if l else m
        if q.startswith('experiments') and q in mds:
            t=sections(q).get(a)
            if t: 
                # only if the section links back to the page or page has the word replay near
                if pathlib.Path(m).name in t: o|=progs_in(t,os.path.dirname(q)); via.add(a)
    for l in re.findall(r'\]\(([^)#\s]+)\)',s):   # plan pages / dirs
        q=os.path.normpath(os.path.join(d,l))
        if q.startswith('experiments/') and q.endswith('.md') and q!='experiments/README.md' and q in mds:
            o|=progs_in(mds[q],os.path.dirname(q))
    # README sections that link to this page
    return o,via
back=collections.defaultdict(set)
for a,t in sections('experiments/README.md').items():
    if t.startswith('# '): continue
    for l in re.findall(r'\]\(([^)#\s]+)',t):
        back[os.path.normpath(os.path.join('experiments',l))].add(a)
S01=re.compile(r'sperm-whale-dialogues'); S19=re.compile(r'dswp-2014-2016|retagged')
SH1='1856c8bf915cc5ae'; SH2='17b37605e56a21fb'
def tabs(p):
    t=set()
    for q in clo[p]:
        s=src[q]
        if S01.search(s) or SH1 in s: t.add('S01')
        if S19.search(s) or SH2 in s: t.add('S19A')
    return t
WRAP={'int','float','str','round','strip','lower','upper','split','item','astype','rstrip','lstrip','to_numpy'}
HOLD={'copy','list','tuple','sorted','set','array','asarray','fromiter','unique'}     # these keep the numbers of a container
SEED={'Whale':'W','whale':'W','REC':'F','Tag':'F','tag':'F','rec':'F','Bout':'B','bout':'B'}
tree={}
def T(p):
    if p not in tree:
        try: tree[p]=ast.parse(src[p])
        except SyntaxError: tree[p]=ast.parse('')
    return tree[p]
def const(n): return n.value if isinstance(n,ast.Constant) and isinstance(n.value,str) else None
def idx(n):  # index constants
    return const(n.slice)
class C:
    def __init__(s,mods,level=2):
        s.level=level; s.ret={}; s.held={}; s.mods=mods; s.key={}   # attr / dict key -> set of kinds
        s.var={}; s.param=collections.defaultdict(set)
        s.funcs={}; s.classes={}; s.init={}
        for m in mods:
            for n in ast.walk(T(m)):
                if isinstance(n,(ast.FunctionDef,)): s.funcs.setdefault(n.name,[]).append((m,n))
                if isinstance(n,ast.ClassDef):
                    f=[b.target.id for b in n.body if isinstance(b,ast.AnnAssign) and isinstance(b.target,ast.Name)]
                    if f:s.classes[n.name]=f
                    s.init.setdefault(n.name,[]).extend((m,b) for b in n.body if isinstance(b,ast.FunctionDef) and b.name=='__init__')
                if isinstance(n,ast.Assign) and isinstance(n.value,ast.Call) and getattr(n.value.func,'id',getattr(n.value.func,'attr',''))=='namedtuple' and len(n.value.args)==2:
                    a=n.value.args[1]
                    f=a.value.replace(',',' ').split() if isinstance(a,ast.Constant) else [const(e) for e in getattr(a,'elts',[])]
                    if isinstance(n.targets[0],ast.Name): s.classes[n.targets[0].id]=f
        ch=True;k=0
        while ch and k<8: ch=s.step();k+=1
    def kind(s,m,n):
        if isinstance(n,ast.Constant): return set()
        if isinstance(n,ast.Subscript):
            c=idx(n)
            if c is not None: return {SEED[c]} if c in ('Whale','REC','Tag','Bout') else set(s.key.get(c,()))
            if isinstance(n.value,(ast.Name,ast.Attribute,ast.Call,ast.Subscript)):
                q=s.kind(m,n.value); return q if q<= {'F'} or not isinstance(n.value,ast.Name) else q
            return set()
        if s.level and isinstance(n,ast.Attribute) and n.attr=='values': return s.kind(m,n.value)
        if s.level and isinstance(n,ast.Attribute) and n.attr in ('Whale','REC','Tag','Bout'): return {SEED[n.attr]}      # table.Whale
        if isinstance(n,ast.Attribute): return set(s.key.get(n.attr,()))
        if isinstance(n,ast.Name): return set(s.var.get((m,n.id),()))
        if s.level>1 and isinstance(n,(ast.ListComp,ast.SetComp,ast.GeneratorExp)): return s.kind(m,n.elt)
        if s.level>1 and isinstance(n,ast.DictComp): return s.kind(m,n.value)
        if isinstance(n,ast.Call):
            f=n.func; nm=getattr(f,'id',getattr(f,'attr',''))
            if s.level and nm in HOLD:
                if isinstance(f,ast.Attribute) and not (isinstance(f.value,ast.Name) and f.value.id in ('np','numpy')): return s.kind(m,f.value)
                return s.kind(m,n.args[0]) if n.args else set()
            if nm=='get' and s.level and isinstance(f,ast.Attribute) and n.args and const(n.args[0]) is None: return s.kind(m,f.value)
            if s.level>1 and nm in s.funcs and nm not in WRAP:
                return set(s.ret.get(nm,()))
            if nm=='get' and n.args and const(n.args[0]): c=const(n.args[0]); return {SEED[c]} if c in ('Whale','REC','Tag','Bout') else set(s.key.get(c,()))
            if nm in WRAP or s.level and nm in ('Decimal','decimal'):
                return s.kind(m,n.args[0]) if n.args and isinstance(f,ast.Name) else (s.kind(m,f.value) if isinstance(f,ast.Attribute) else set())
            return set()
        if isinstance(n,ast.IfExp): return s.kind(m,n.body)|s.kind(m,n.orelse)
        if isinstance(n,ast.BoolOp): return set().union(*[s.kind(m,v) for v in n.values])
        return set()
    def put(s,d,k,v):
        if not v or k in ('i','j','k','x','n','_'): return False
        o=d.setdefault(k,set()); 
        if v<=o: return False
        o|=v; return True
    def assign(s,m,t,v):
        ch=False
        if isinstance(t,ast.Tuple) and isinstance(v,ast.Tuple) and len(t.elts)==len(v.elts):
            for a,b in zip(t.elts,v.elts): ch|=s.assign(m,a,b)
        elif isinstance(t,ast.Name): ch|=s.put(s.var,(m,t.id),s.kind(m,v))
        elif isinstance(t,ast.Attribute): ch|=s.put(s.key,t.attr,s.kind(m,v))
        elif isinstance(t,ast.Subscript) and idx(t): ch|=s.put(s.key,idx(t),s.kind(m,v))
        elif s.level and isinstance(t,ast.Subscript): ch|=s.hold(m,t.value,s.kind(m,v))     # role[i] = ...: the container holds numbers
        elif s.level>1 and isinstance(t,ast.Tuple) and isinstance(v,ast.Call):                    # a, b = f(...), and f returns a tuple
            for mm,fn in s.funcs.get(getattr(v.func,'id',getattr(v.func,'attr','')),[]):
                for q in ast.walk(fn):
                    if isinstance(q,ast.Return) and isinstance(q.value,ast.Tuple) and len(q.value.elts)==len(t.elts):
                        for a,b in zip(t.elts,q.value.elts):
                            if isinstance(a,ast.Name): ch|=s.put(s.var,(m,a.id),s.kind(mm,b))
        return ch
    def hold(s,m,c,v):
        while isinstance(c,ast.Subscript) and not idx(c): c=c.value                             # role[a][b] = ...
        if isinstance(c,ast.Name): return s.put(s.var,(m,c.id),v)
        if isinstance(c,ast.Attribute): return s.put(s.key,c.attr,v)
        if isinstance(c,ast.Subscript): return s.put(s.key,idx(c),v)
        return False
    def loop(s,m,t,v):                                                                          # for t in v
        nm=getattr(getattr(v,'func',None),'id','')
        if nm=='enumerate' and isinstance(t,ast.Tuple) and len(t.elts)==2: return s.loop(m,t.elts[1],v.args[0])
        if nm=='zip' and isinstance(t,ast.Tuple) and len(t.elts)==len(v.args): return any([s.loop(m,a,b) for a,b in zip(t.elts,v.args)])
        return s.put(s.var,(m,t.id),s.kind(m,v)) if isinstance(t,ast.Name) else False
    def step(s):
        ch=False
        for m in s.mods:
            for n in ast.walk(T(m)):
                if isinstance(n,ast.Assign):
                    for t in n.targets: ch|=s.assign(m,t,n.value)
                elif s.level and isinstance(n,(ast.AnnAssign,ast.AugAssign)) and n.value is not None: ch|=s.assign(m,n.target,n.value)
                elif s.level>1 and isinstance(n,(ast.For,ast.comprehension)): ch|=s.loop(m,n.target,n.iter)
                elif isinstance(n,ast.NamedExpr): ch|=s.assign(m,n.target,n.value)
                elif s.level>1 and isinstance(n,ast.FunctionDef):
                    for q in ast.walk(n):
                        if isinstance(q,ast.Return) and q.value is not None and not isinstance(q.value,ast.Tuple): ch|=s.put(s.ret,n.name,s.kind(m,q.value))
                elif isinstance(n,ast.Dict):
                    for a,b in zip(n.keys,n.values):
                        if a is not None and const(a): ch|=s.put(s.key,const(a),s.kind(m,b))
                elif isinstance(n,ast.Call):
                    nm=getattr(n.func,'id',getattr(n.func,'attr',''))
                    if s.level>1 and nm in ('append','add','extend') and isinstance(n.func,ast.Attribute) and n.args: ch|=s.hold(m,n.func.value,s.kind(m,n.args[0]))
                    for q in n.keywords:
                        if q.arg: ch|=s.put(s.key,q.arg,s.kind(m,q.value))
                    if nm in s.classes:
                        for a,b in zip(s.classes[nm],n.args): 
                            if a: ch|=s.put(s.key,a,s.kind(m,b))
                    for mm,f in s.funcs.get(nm,[])+(s.init.get(nm,[]) if s.level else []):
                        pa=[a.arg for a in f.args.args]
                        if pa and pa[0]=='self': pa=pa[1:]
                        for a,b in zip(pa,n.args): ch|=s.put(s.var,(mm,a),s.kind(m,b))
        return ch
    def fixed(s,m,n):                                                                           # a constant, or a name that only ever holds constants
        if isinstance(n,ast.Constant): return True
        if isinstance(n,(ast.Tuple,ast.List,ast.Set)): return all(s.fixed(m,e) for e in n.elts)
        if isinstance(n,ast.UnaryOp): return s.fixed(m,n.operand)
        if isinstance(n,ast.Call): return getattr(n.func,'id','') in ('str','int','float','Decimal','Fraction','set','range') and all(s.fixed(m,e) for e in n.args)
        if isinstance(n,ast.Attribute): return n.attr.isupper()
        if not isinstance(n,ast.Name): return False
        if n.id.isupper(): return True
        if (m,n.id) not in s.held:
            s.held[m,n.id]=False; ok=[]
            for q in ast.walk(T(m)):
                if isinstance(q,ast.arg) and q.arg==n.id: ok.append(False)
                elif isinstance(q,ast.Assign):
                    for t in q.targets:
                        if isinstance(t,ast.Name) and t.id==n.id: ok.append(s.fixed(m,q.value))
                        elif isinstance(t,ast.Tuple) and any(isinstance(e,ast.Name) and e.id==n.id for e in t.elts): ok.append(isinstance(q.value,ast.Tuple) and s.fixed(m,q.value))
                elif isinstance(q,(ast.For,ast.comprehension)) and any(isinstance(e,ast.Name) and e.id==n.id for e in ast.walk(q.target)): ok.append(s.fixed(m,q.iter))
            s.held[m,n.id]=bool(ok) and all(ok)
        return s.held[m,n.id]
    def uses(s):
        out=collections.defaultdict(list)
        for m in s.mods:
            for n in ast.walk(T(m)):
                L=getattr(n,'lineno',0)
                if isinstance(n,(ast.Tuple,ast.List)) and isinstance(getattr(n,'ctx',ast.Load()),ast.Load):
                    ks=[s.kind(m,e) for e in n.elts]
                    if any('W' in k for k in ks):
                        o=set().union(*ks)
                        if isinstance(n,ast.Tuple): out['key with conversation' if 'B' in o else 'key of file or tag and number' if any('F' in k and 'W' not in k for k in ks) else 'tuple with number'].append((m,L))
                elif isinstance(n,ast.Subscript) and idx(n) is None and not isinstance(n.slice,(ast.Slice,ast.Tuple)) and 'W' in s.kind(m,n.slice): out['groups by number'].append((m,L))
                elif isinstance(n,ast.Call) and getattr(n.func,'attr','') in('setdefault','add') and n.args and 'W' in s.kind(m,n.args[0]): out['groups by number'].append((m,L))
                elif isinstance(n,ast.Compare):
                    a=[n.left]+n.comparators
                    w=['W' in s.kind(m,e) for e in a]
                    if sum(w)>=2: out['same number?'].append((m,L))
                    elif any(w) and s.level and not all(s.fixed(m,e) for e,q in zip(a,w) if not q): out['same number?'].append((m,L))
                    elif any(w): out['number against a constant'].append((m,L))
                elif s.level and isinstance(n,ast.Call) and getattr(n.func,'attr','')=='groupby' and 'Whale' in (names:={const(e) for a in n.args for e in ast.walk(a)}): out['key of file or tag and number' if names&{'REC','Tag','Date'} else 'groups by number'].append((m,L))
                elif isinstance(n,(ast.SetComp,)) and 'W' in s.kind(m,n.elt): out['groups by number'].append((m,L))
        return out
def classify(p):
    c=C(sorted(clo[p])); return c,c.uses()

def cat(use):
    if 'key with conversation' in use: return 'talk'
    if 'key of file or tag and number' in use or 'same number?' in use: return 'follow'
    if 'groups by number' in use or 'tuple with number' in use: return 'group'
    if 'number against a constant' in use: return 'wearer'
    return 'unused'
def norm(s): return re.sub(r'[^a-z0-9]','',s.lower())
def own(m,p):
    st=norm(pathlib.Path(m).stem);a=norm(pathlib.Path(p).stem);d=norm(pathlib.Path(p).parent.name);s=0
    if a==st or (d==st and a in ('score','run','analyze','analysis','main','test')): s=5
    elif d==st or a.startswith(st) or st.startswith(a): s=3
    s+=p in mds[m] or pathlib.Path(p).name in mds[m]
    return s-bool(re.search(r'check|review|posthoc|test_|audit|power|calib',pathlib.Path(p).stem))
FIRST={'talk':['key with conversation'],'follow':['key of file or tag and number','same number?'],'group':['groups by number','tuple with number'],'wearer':['number against a constant'],'unused':[]}
def programs(new):
    rd=re.compile(r"""["']Whale["']|\.Whale\b""" if new else r"""["']Whale["']"""); c={}
    for p in py:
        if any(rd.search(src[q]) for q in clo[p]) and (new or tabs(p)):    # new: also a program that is told the table in its command
            use=C(sorted(clo[p]),2 if new else 0).uses(); k=cat(use)
            c[p]=(k,sorted({f'{a}:{b}' for f in FIRST[k] for a,b in use.get(f,())},key=lambda x:(x.split(':')[0]!=p,x)))
    return c
def by_page(c,new):
    pages={}
    for m in stand:
        o,via=page_programs(m,new)
        for a in back.get(m,()):
            t=sections('experiments/README.md')[a]
            if len(t)<30000: o|=progs_in(t,'experiments')
        if not m.endswith('README.md'): pages[m]=sorted(p for p in o if p in c)
    return pages
def main():
    out=pathlib.Path(sys.argv[2]); c0,c=programs(False),programs(True); pages0,pages=by_page(c0,False),by_page(c,True)
    tied=collections.defaultdict(list)
    for m,v in pages.items():
        for p in v: tied[p].append(m)
    with open(out/'programs.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['program','tables','class','where','standing_pages','first_class'])
        for p,(k,L) in sorted(c.items()): w.writerow([p,'+'.join(sorted(tabs(p))) or 'not named',k,' '.join(x.replace(p+':','line ') for x in L[:2]),len(tied[p]),c0[p][0] if p in c0 else '-'])
    skip={'LOG.md','SOURCES.md','DISCOVERY_REVIEWS.md'}
    inc=collections.Counter(q for m in md if m not in skip and not m.endswith('README.md') for q in {os.path.normpath(os.path.join(os.path.dirname(m),l)) for l in re.findall(r'\]\(([^)#\s]+)',mds[m])} if q!=m)
    table={os.path.normpath(l) for l in re.findall(r'\]\(([^)#\s]+)',mds['README.md'].split('## Discoveries so far')[1].split('\n## ')[0])}
    def best(m,c,v):
        b=sorted([p for p in v if c[p][0] in ('follow','group')] or v,key=lambda p:-own(m,p))
        return (b[0],c[b[0]][0]) if b else ('','no such program')
    rows=[]
    for m,v in pages.items():
        rank=0 if m in table else 1 if m.startswith('discoveries') else 2
        rows.append((rank,-inc[m],m,['README table','discoveries','current'][rank],inc[m],*best(m,c,v),*best(m,c0,pages0[m])))
    with open(out/'pages.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['page','place','links_from_other_pages','own_program','class','first_own_program','first_class'])
        for r in sorted(rows): w.writerow(r[2:])
    for lab,c,pages in (('first version',c0,pages0),('corrected',c,pages)):
        g={p for p in c if c[p][0] in ('follow','group')}; t={p for v in pages.values() for p in v}; on=[m for m in pages if g&set(pages[m])]
        print(f'{lab}: {len(py)} programs; {len(c)} name the caller number:',dict(collections.Counter(k for k,_ in c.values())))
        print('  of these named by a standing page:',dict(collections.Counter(c[p][0] for p in t)))
        print(f'  {len(pages)} pages; {len(on)} name a program that follows or groups, {sum(len(g&set(pages[m]))>1 for m in on)} of them more than one; such programs on no page: {len(g-t)}')
if __name__=='__main__': main()
