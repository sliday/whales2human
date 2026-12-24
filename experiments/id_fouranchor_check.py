"""Summarize frozen decisions. Run after id_fouranchor.py."""
from collections import Counter,defaultdict
import csv
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from id_fouranchor import HERE, BASE, inputs, write, sha256
from common import load_map
from id_fourjoin import choose

root = Path(sys.argv[1])
files, rows = inputs(root)
locator = load_map()
with (root/'S01/DominicaCodas.csv').open(encoding='utf-8-sig') as f:
    ids = {i:r['IDN'] for i,r in enumerate(csv.DictReader(f),2)}
with (BASE/'id-fourjoin-blind.csv').open() as f:
    original = {int(r['clip']):r for r in csv.DictReader(f)}
path = HERE/'id-fouranchor-scores.csv'
if sha256(path.read_bytes()).hexdigest() != (HERE/'id-fouranchor-scores.sha256').read_text().split()[0]:
    raise ValueError(path)
hits = defaultdict(dict)
gate = defaultdict(set)
with path.open() as f:
    for r in csv.DictReader(f):
        i,m,j,a,h = map(int,r.values())
        if a:
            gate[i].add(j)
        hits[i,m][j] = h
four = {j for j,(_,p) in rows.items() if len(p)==4}
focus = {i for i in files if int(original[i]['proposal_final']) and ids[locator[i]]=='5722'}
assert len(focus)==7
details = []
for m in (500,470,530,0):
    for i in files:
        h = hits[i,m or 500]
        g = gate[i]
        l = locator[i]
        if not m:
            h = {j:v for j,v in h.items() if j!=l}
            g = g-{l}
        hg = {j:h[j] for j in g}
        strong = {j for j,v in h.items() if j in four and v==4}
        near = {j for j,v in h.items() if j in four and v==3}
        outside = len(strong-g)
        if m==500:
            assert outside == int(original[i]['full'])
        vals = dict(length=next(iter(g)) if len(g)==1 and g<=four else 0,
                    full=choose(hg,rows) if 4*outside<=int(original[i]['outside']) else 0,
                    unique=next(iter(strong)) if len(strong)==1 else 0,
                    strict=next(iter(strong)) if len(strong)==1 and not near else 0)
        details.append(dict(clip=i,ms=m,locator=l,short=int(l in four),focus=int(i in focus),
                            full_others=len(strong-{l}),three_others=len(near-{l}),
                            alternative_ids='|'.join(sorted({ids[j] for j in strong-{l}})),
                            same_id=sum(ids[j]==ids[l] for j in strong-{l}),**vals))
print('ms method raw final agree wrong short_wrong focus_agree focus_wrong')
for m in (500,470,530,0):
    sub = [r for r in details if r['ms']==m]
    for k in ('length','full','unique','strict'):
        counts = Counter(r[k] for r in sub if r[k])
        for r in sub:
            r[k+'_final']=r[k] if counts[r[k]]==1 else 0
            if m==500 and k=='full':
                assert r[k+'_final']==int(original[r['clip']]['proposal_final'])
        selected = [r for r in sub if r[k+'_final']]
        agree = [r for r in selected if r[k]==r['locator']]
        wrong = [r for r in selected if r[k]!=r['locator']]
        print(m,k,sum(counts.values()),len(selected),len(agree),len(wrong),
              sum(r['short'] for r in wrong),sum(r['focus'] for r in agree),sum(r['focus'] for r in wrong))
    if m==500:
        print('length/full agreements',Counter((r['length_final']==r['locator'],r['full_final']==r['locator']) for r in sub if r['short']))
        for r in sub:
            if r['focus']:
                print('focus',r['clip'],r['full_others'],r['three_others'],r['alternative_ids'] or '-',r['same_id'])
        print('all seven, alternatives, other id, same id',
              sum(r['full_others'] for r in sub if r['focus']),
              sum(r['full_others']-r['same_id'] for r in sub if r['focus']),
              sum(r['same_id'] for r in sub if r['focus']))
write('audit',details)
print('alternative IDN',Counter(ids[j] for i in sorted(focus) for j,v in hits[i,500].items()
                                if j in four and v==4 and j!=locator[i]))
