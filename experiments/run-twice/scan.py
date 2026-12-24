"""Which programs draw random numbers inside a loop over a set? Static scan with ast."""
import ast,sys,subprocess
files=subprocess.run(["git","ls-files","*.py"],capture_output=True,text=True).stdout.split()
def isset(n,names):
    if isinstance(n,(ast.Set,ast.SetComp)): return True
    if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in("set","frozenset"): return True
    if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in("list","tuple","enumerate","iter") and n.args: return isset(n.args[0],names)
    if isinstance(n,ast.BinOp) and isinstance(n.op,(ast.BitAnd,ast.BitOr,ast.Sub)): return isset(n.left,names) or (isset(n.right,names) and not isinstance(n.op,ast.Sub))
    if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr in("intersection","union","difference"): return isset(n.func.value,names)
    return isinstance(n,ast.Name) and n.id in names
RN=("rng","random","shuffle","permutation","choice","integers","normal","uniform","sample","randint","randrange")
def draws(n): 
    return any((isinstance(x,ast.Name) and x.id in("rng","random","rnd","gen")) or (isinstance(x,ast.Attribute) and x.attr in RN) for x in ast.walk(n))
hit=0;use=0
for f in files:
    try: src=open(f).read(); t=ast.parse(src)
    except Exception: continue
    if not any(k in src for k in("default_rng","random","shuffle")): continue
    use+=1
    names=set()
    for x in ast.walk(t):
        if isinstance(x,ast.Assign) and isset(x.value,names):
            names|={y.id for y in x.targets if isinstance(y,ast.Name)}
    lists=set()
    for x in ast.walk(t):
        it=[]
        if isinstance(x,ast.For): it=[(x.iter,x)]
        elif isinstance(x,(ast.ListComp,ast.GeneratorExp,ast.DictComp,ast.SetComp)): it=[(g.iter,x) for g in x.generators]
        elif isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id in("list","tuple") and x.args: it=[(x.args[0],x)]
        for i,b in it:
            if isset(i,names):
                kind="DRAWS" if draws(b) else "order"
                lists.add((x.lineno,kind,ast.unparse(b if isinstance(b,ast.expr) else i)[:110]))
    if lists:
        hit+=1
        for l in sorted(lists): print(f,*l)
print("files with random",use,"with a set loop",hit,file=sys.stderr)
