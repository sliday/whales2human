"""Audit late S01 pairnovel labels on the exact gated queries."""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv
import runpy
import sys
import tempfile

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
script = Path(sys.argv[2])
assert sha256(script.read_bytes()).hexdigest()=='7dca177914988b911c2a42f2983340627407c07ec13bdc148a70de49ec22bf94'
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)/script.name
    path.write_bytes(script.read_bytes())
    g = runpy.run_path(str(path))
sys.path.insert(0,str(here))
import pulse_portability as pp
from shortlist import csv_rows, INPUT


def read(name,pin,key):
    rows = csv_rows(root,name,pin)
    data = {r[key]:r for r in rows}
    assert len(data)==len(rows)
    return data


def write(label,rows):
    with (here/f'id-pairlabels-{label}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


s = read('S01/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45','codaNUM2018')
tag = read('S19A/retagged.csv',pp.PIN,'codaNUM2018')
md = read('S58B/codamd.csv',INPUT['S58B/codamd.csv'],'codanum')
sp = read('S58B/codasp.csv','770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b','codanum')
assert (root/'S19A/retagged.csv').read_bytes()==(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv').read_bytes()
assert sp.keys()==md.keys()
assert all(all(sp[i][f]==md[i][f] for f in ('whale','focal','codatype')) for i in md)
batches = defaultdict(list)
late = set()
types = Counter()
for i,r in s.items():
    data,_,_ = g['archive']([r],False)
    (key,[v]), = data.items()
    d,n,t,*gaps = key
    w,k,u,x = v
    if d.year>2010 and k=='5R1':
        types['raw']+=1
        types['zero']+=int(w in ('0',''))
        repeat = g['lc'][d,tuple(gaps[:4])]>1
        types['repeated']+=int(repeat)
        types['repeated_zero']+=int(repeat and w in ('0',''))
        types['repeated_named']+=int(repeat and w not in ('0',''))
    if g['eligible'](key,v,g['lc']):
        batches[d].append((i,u,w,tuple(z/sum(gaps[:4]) for z in gaps[:4])))
        if d.year>2010:
            late.add(i)
assert len(late)==200 and sum(map(len,batches.values()))==488
print('raw late',types)
print('focal and spectral',Counter((tag[i]['Focal'],tag[i]['Whale'],bool(md.get(i,{}).get('whale'))) for i in late))
print('type fields',Counter((tag[i]['ELKI2name'],tag[i]['guy_coda_type'],md.get(i,{}).get('codatype')) for i in late))
sys.argv = [sys.argv[0],str(root/'S19A/retagged.csv')]
pairs,_,_ = pp.load()
index = dict(enumerate(tag,2))
links = defaultdict(set)
wide = set()
for left,right in pairs:
    _,aligned = pp.linked(left,right)
    for a,b in aligned:
        i,j = index[a.line],index[b.line]
        links[i].add(j)
        links[j].add(i)
assert sum(map(len,links.values()))==610
# Reproduce #1057 using the original tag-prefix and exact decimal rule.
groups = defaultdict(list)
for i,r in tag.items():
    n = int(r['nClicks'])
    if r['Focal']=='1.0' and r['Whale']=='1' and n<=41:
        groups[r['Tag'][2:5],n].append((i,r['Tag'],[Decimal(r[f'ICI{k}']) for k in range(1,n)]))
for items in groups.values():
    for (i,a,x),(j,b,y) in combinations(items,2):
        if a!=b and all(abs(v-w)<=Decimal('.002') for v,w in zip(x,y)):
            wide.update((i,j))
assert len(wide)==109
clusters = {}
for i in late:
    nodes = {i}
    pending = [i]
    while pending:
        for j in links[pending.pop()]-nodes:
            nodes.add(j)
            pending.append(j)
    clusters[i] = frozenset(nodes)
print('linked components / repeated targets',len(set(clusters.values())),
      Counter(len(nodes&late) for nodes in set(clusters.values())))
print('wide',len(wide&late))
paired = sorted(tuple(sorted(c&late)) for c in set(clusters.values()) if len(c&late)==2)
assert len(paired)==8 and all(s[i]['IDN']!=s[j]['IDN'] for i,j in paired)
print('double credit pairs',sorted(Counter((s[i]['Date'],*sorted((s[i]['IDN'],s[j]['IDN'])))
                                           for i,j in paired).items()))


def day(r):
    return datetime.strptime(r['Date'].replace('מרץ','03').replace('מאי','05').replace('/','-'),'%d-%m-%Y').date()


def classify(i):
    if i not in tag:
        return 'absent'
    a,b = s[i],tag[i]
    if b['IDN'] in ('','0','9999') or a['IDN']=='9999' or b['Name'] in ('','UNID'):
        return 'placeholder'
    if (b['Focal'],b['Whale'],b['IDN'],day(b),b['Unit'])!=('1.0','1',a['IDN'],day(a),a['Unit']):
        return 'conflict'
    if a['nClicks']!=b['nClicks'] or any(abs(float(a[f])-float(b[f]))>.001 for f in
                                         ['Duration','ICI1','ICI2','ICI3','ICI4']):
        return 'timing'
    if i not in md:
        return 'missing_spectral'
    if not md[i]['whale']:
        return 'blank_spectral'
    if md[i]['whale']!=b['Name'] or md[i]['focal']!='True':
        return 'conflict'
    if abs(float(md[i]['Duration'])-float(b['Duration']))>.001:
        return 'timing'
    return 'agree'


def views(i):
    if not links[i]:
        return 'single_view'
    other = {tag[j]['Focal'] for j in clusters[i]-{i}}
    if '1.0' in other:
        return 'double'
    return 'complement' if other=={'0.0'} else 'incomplete'


print('late labels / views',Counter((classify(i),views(i)) for i in late))

def replay(allowed,center=g['center']):
    history = defaultdict(lambda:defaultdict(list))
    units = defaultdict(set)
    scores = {}
    for d,rows in sorted(batches.items()):
        profiles = {u:{w:center(v) for w,v in ref.items()} for u,ref in history.items()}
        additions = defaultdict(list)
        for i,u,w,x in rows:
            if i in late and i not in allowed:
                continue
            if i in late:
                for method,scope in [('local',u),('global','*')]:
                    roster = profiles.get(scope,{})
                    z = g['decide'](x,roster,w,u,units)
                    scores[i,method] = Counter(missing=int(w not in roster),**z)
            for scope in (u,'*'):
                additions[scope,w].append(x)
        for (scope,w),v in additions.items():
            history[scope][w].append(center(v))
            if scope!='*':
                units[w].add(scope)
    return scores


baseline = replay(late)
agree = {i for i in late if classify(i)=='agree'}
panels = dict(all=late,nonplaceholder={i for i in late if s[i]['IDN']!='9999'},agree=agree,
              no_double={i for i in agree if views(i)!='double'},
              no_links={i for i in agree if not links[i]},no_dispute=agree-wide,
              no_links_or_dispute={i for i in agree-wide if not links[i]})
summary = []
for panel,allowed in panels.items():
    refit = replay(allowed)
    for mode,scores in [('frozen',baseline),('refit',refit)]:
        for method in ('local','global'):
            total = Counter()
            for i in sorted(allowed):
                total.update(scores[i,method])
            if panel=='all':
                assert (total['right'],total['wrong'])==((3,5) if method=='local' else (1,16))
            summary.append(dict(panel=panel,mode=mode,method=method,days=len({day(s[i]) for i in allowed}),
                                ids=len({s[i]['IDN'] for i in allowed}),**total))
write('summary',summary)
details = defaultdict(Counter)
for i in late:
    for m in ['local','global']:
        details[day(s[i]),s[i]['IDN'],classify(i),views(i),int(i in wide),m].update(baseline[i,m])
write('days',[dict(day=d,ID=w,metadata=c,views=v,dispute=h,method=m,**z)
              for (d,w,c,v,h,m),z in sorted(details.items())])

# Post hoc ambiguity range. Keep one view of each double credit, never relabel it.
from itertools import product
from functools import lru_cache
orig = g['center']
cached = lru_cache(None)(orig)
def fast_center(v):
    return cached(tuple(v))
sensitivity = Counter()
for drop in product(*paired):
    allowed = late-set(drop)
    assert len(allowed)==192
    fitted = replay(allowed,fast_center)
    for mode,scores in [('frozen',baseline),('refit',fitted)]:
        for method in ('local','global'):
            values = [scores[i,method] for i in sorted(allowed)]
            result = tuple(sum(v[k] for v in values) for k in ('missing','right','wrong','abstain'))
            sensitivity[mode,method,*result]+=1
write('oneview',[dict(mode=mode,method=m,missing=a,right=b,wrong=c,abstain=d,choices=n)
                 for (mode,m,a,b,c,d),n in sorted(sensitivity.items())])
