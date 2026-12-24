"""Independent recount and null verification of the private sensitivity table."""
import csv, json, math, pathlib, sys, random
import numpy as np
p=pathlib.Path(sys.argv[1]); report=json.loads((p/'stereo_level_sensitivity.json').read_text(encoding='utf-8'))
with (p/'stereo_level_sensitivity_private.tsv').open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f,delimiter='\t'))
def val(r,k):
    try:return float(r[k])
    except:return math.nan
def estimate(col):
    focal=[r for r in rows if r['focal']=='1']; marks={r['idx']:(any((float(o['on'])<float(r['off']) and float(o['off'])>float(r['on'])) or 0<=float(r['on'])-float(o['off'])<5 for o in rows if o['focal']=='0')) for r in focal}
    diffs=[]
    for r in focal:
        y=val(r,col)
        if not marks[r['idx']] or not math.isfinite(y):continue
        near=[val(q,col) for q in focal if q['idx']!=r['idx'] and not marks[q['idx']] and math.isfinite(val(q,col)) and abs(float(q['on'])-float(r['on']))<60]
        if near:diffs.append(y-sum(near)/len(near))
    return (sum(diffs)/len(diffs) if len(diffs)>=5 else None,len(diffs))
checks=[]
for key,col in [('pooled','pooled_tail'),('ch1','ch1_tail'),('ch2','ch2_tail')]:
    got,n=estimate(col); exp=report['channels'][key]['company_contrast_db']; assert n==report['channels'][key]['marked_n']; assert abs(got-exp)<1e-9; checks.append((key,got,n))
offs=[]
for i,x in enumerate(report['offsets']):
    got,n=estimate(f'offset_{i}'); assert n==x['marked_n']
    if n<5: assert got is None and x['contrast_db'] is None and x['permutation'] is None
    else: assert abs(got-x['contrast_db'])<1e-9; offs.append(got)
print('PASS',len(rows),'rows; 3 channel contrasts and 81 offsets independently match (<1e-9 dB); scored offset range',min(offs),max(offs))

def check_coverage(prefix,levelcol,summary):
    def total(s): return sum(int(float(r[prefix+'_'+s])) for r in rows)
    focal=[r for r in rows if r['focal']=='1']
    assert total('candidate')==summary['candidate_click_windows']
    assert total('eligible_peak')==summary['eligible_click_windows']
    assert total('eligible_tail')==summary['eligible_tail_windows']
    assert total('overlap_excluded')==summary['overlap_excluded_clicks']
    assert total('boundary_excluded')==summary['boundary_excluded_clicks']
    assert sum(int(float(r[prefix+'_eligible_peak'])) for r in focal)==summary['eligible_focal_click_windows']
    assert sum(int(float(r[prefix+'_eligible_tail'])) for r in focal)==summary['eligible_focal_tail_windows']
    assert sum(math.isfinite(val(r,levelcol)) for r in rows)==summary['eligible_coda_levels']
    assert sum(r['focal']=='1' and math.isfinite(val(r,levelcol)) for r in rows)==summary['eligible_focal_coda_levels']
    marks={r['idx']:any((float(o['on'])<float(r['off']) and float(o['off'])>float(r['on'])) or 0<=float(r['on'])-float(o['off'])<5 for o in rows if o['focal']=='0') for r in focal}
    co=[r for r in focal if marks[r['idx']] and math.isfinite(val(r,levelcol))]; al=[r for r in focal if not marks[r['idx']] and math.isfinite(val(r,levelcol))]
    assert len(co)==summary['company_codas'] and len(al)==summary['alone_codas']
    assert sum(int(float(r[prefix+'_eligible_peak'])) for r in co)==summary['company_click_windows']
    assert sum(int(float(r[prefix+'_eligible_peak'])) for r in al)==summary['alone_click_windows']

for key in ('pooled','ch1','ch2'): check_coverage(key,key+'_tail',report['channels'][key]['coverage'])
for i,x in enumerate(report['offsets']): check_coverage(f'offset{i}',f'offset_{i}',x['coverage'])
print('PASS coverage totals, focal/company/alone windows, overlap and boundary exclusions for all variants')

# Independent Monte Carlo implementation for the primary pooled interval/p.
rows.sort(key=lambda r:float(r['on']))
gaps=[]; mx=-math.inf
for i,r in enumerate(rows):
    on,off=float(r['on']),float(r['off'])
    gaps.append(i==0 or on-mx>60); mx=max(mx,off)
parts=[]; part=[]
for r,g in zip(rows,gaps):
    if g and part: parts.append(part); part=[]
    part.append(r)
if part:parts.append(part)
groups=[]
for part in parts:
    own=[r for r in part if r['focal']=='1']; others=[r for r in part if r['focal']=='0']
    if len(own)<2: continue
    mark=[]
    for r in own:
        mark.append(any((float(o['on'])<float(r['off']) and float(o['off'])>float(r['on'])) or 0<=float(r['on'])-float(o['off'])<5 for o in others))
    groups.append((own,mark))
def c_for(shifts):
    vals=[]
    for (own,base),shift in zip(groups,shifts):
        mark=base[-shift:]+base[:-shift] if shift else base
        ys=[val(r,'pooled_tail') for r in own]
        for i,(r,m) in enumerate(zip(own,mark)):
            if not m or not math.isfinite(ys[i]):continue
            near=[ys[j] for j,q in enumerate(own) if j!=i and not mark[j] and math.isfinite(ys[j]) and abs(float(q['on'])-float(r['on']))<60]
            if near:vals.append(ys[i]-sum(near)/len(near))
    return sum(vals)/len(vals) if len(vals)>=5 else math.nan
real=c_for([0]*len(groups)); rnd=random.Random(20261223); null=[]
for _ in range(10000):null.append(c_for([rnd.randrange(len(m)) for _,m in groups]))
null=[x for x in null if math.isfinite(x)]; center=sum(null)/len(null); dev=sorted(abs(x-center) for x in null); half=dev[math.ceil(.95*len(dev))-1]; delta=real-center
p=(1+sum(abs(x-center)>=abs(delta) for x in null))/(1+len(null))
primary=report['channels']['pooled']['permutation']
same_rng=np.random.default_rng(1); same=[]
for _ in range(10000): same.append(c_for([int(same_rng.integers(len(m))) for _,m in groups]))
same=np.asarray([x for x in same if math.isfinite(x)]); same_center=float(same.mean()); same_dev=np.abs(same-same_center)
same_half=float(np.quantile(same_dev,.95)); same_delta=real-same_center
same_p=float((1+np.sum(same_dev>=abs(same_delta)))/(1+len(same)))
assert abs(same_p-primary['p_two_sided'])<1e-12, (same_p,primary['p_two_sided'])
assert all(abs(a-b)<1e-10 for a,b in zip([same_delta-same_half,same_delta+same_half],primary['ci95'])), ([same_delta-same_half,same_delta+same_half],primary['ci95'])
print('PASS same-draw NumPy pooled permutation: CI',[same_delta-same_half,same_delta+same_half],'p',same_p,'exact match')
assert abs(real-primary['observed_db'])<1e-9
assert abs(p-primary['p_two_sided'])<.03
assert all(abs(a-b)<.20 for a,b in zip([delta-half,delta+half],primary['ci95']))
print('PASS independent pooled permutation: observed',real,'CI',[delta-half,delta+half],'p',p,'within 0.20 dB / 0.03 of frozen-seed 10k result')
