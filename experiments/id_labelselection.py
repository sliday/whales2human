"""Leave-one-date-out selection into a catalogue field."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, date
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
import openpyxl

root = Path(sys.argv[1])
here = Path(__file__).resolve().parent
s01 = root/'S01/DominicaCodas.csv'
photos = root/'independentset/photo.xlsx'
units = root/'independentset/units.xlsx'
for path,digest in [
    (s01,'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),
    (photos,'10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f'),
    (units,'705d73a1af8801c5d916b5f822e1d307fc2b8b52cc15e8ba292feaabf9e54103')]:
    assert sha256(path.read_bytes()).hexdigest()==digest


def table(path):
    it = openpyxl.load_workbook(path,read_only=True,data_only=True).worksheets[0].values
    header = next(it)
    for row in it:
        yield dict(zip(header,row))


unit = {str(r['Individual']):str(r['Social Unit']) for r in table(units)
        if r['Individual'] and r['Social Unit']}
rosters = defaultdict(set)
images = Counter()
for r in table(photos):
    if str(r['IDN']).isdigit() and int(r['IDN']) and r['Class']!='M':
        d = date(r['Year'],r['Month'],r['Day'])
        images[d]+=1
        rosters[d].add(str(int(r['IDN'])))

rows = []
screen = Counter()
with s01.open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if not 1<=int(r['codaNUM2018'])<=4930:
            continue
        d = datetime.strptime(r['Date'],'%d/%m/%Y').date()
        k = r['Unit']
        if not k or k not in unit.values():
            screen['unit']+=1
        elif not images[d]:
            screen['no_photo']+=1
        else:
            screen['included']+=1
            rows.append((d,k,r['CodaType'],r['nClicks'],r['IDN']))
print('screen',dict(screen))


def run(records, writer, panel, calendar=False, mapping=unit):
    day,group,kind,count,identity = zip(*records)
    dates = sorted(set(day))
    cells = Counter(zip(day,group))
    sizes = Counter(day)
    y = np.array([int(n.isdigit() and int(n)>0) for n in identity],float)
    w = np.array([1/sizes[d] for d in day])
    visible = {(d,k):sum(mapping.get(n)==k for n in rosters[d]) for d,k in cells}
    levels = (group,[d.year for d in day],kind,count)
    dummy = [np.array(a)==level for a in levels for level in sorted(set(a))]
    obs = np.log1p([[images[d],len(rosters[d]),sizes[d],cells[d,k]] for d,k in zip(day,group)])
    x = np.column_stack([*dummy,obs,[visible[d,k] for d,k in zip(day,group)]])
    dates_arr,groups_arr = np.array(day),np.array(group)
    scores = []
    matched_scores = []
    matched_units = set()
    for held in dates:
        if calendar and held.year!=2010:
            continue
        test = dates_arr==held
        train = np.array([d.year<2010 for d in day]) if calendar else ~test
        total = w[train].sum()
        mu = w[train]@x[train]/total
        center = x-mu
        scale = np.sqrt(w[train]@(center[train]**2)/total)
        scale[np.ptp(x[train],axis=0)==0]=0
        z = np.divide(center,scale,out=np.zeros_like(center),where=scale>0)
        intercept = w[train]@y[train]/total

        def fit(z):
            xt = z[train].T*w[train]
            beta = np.linalg.solve(xt@z[train]+np.eye(z.shape[1]),xt@(y[train]-intercept))
            return intercept+z[test]@beta,beta[-1]

        base,_ = fit(z[:,:-1])
        full,slope = fit(z)
        def loss(pred):
            return (y[test]-np.clip(pred,0,1))**2
        a,b = loss(base),loss(full)
        control = np.full(len(a),np.nan)
        movable = 0
        for k in sorted(set(groups_arr[test])):
            cell = groups_arr[test]==k
            choices = [visible[d,k] for d,g in cells if g==k and d.year==held.year and d!=held]
            if choices:
                matched_units.add(k)
                movable += int(any(v!=visible[held,k] for v in choices))*int(cell.sum())
                step = slope/scale[-1] if scale[-1] else 0
                control[cell] = np.mean([loss(full+(v-visible[held,k])*step)[cell] for v in choices],axis=0)
        ok = np.isfinite(control)
        scores.append((held.year,a.mean(),b.mean()))
        matched = []
        if ok.any():
            matched = [a[ok].mean(),b[ok].mean(),control[ok].mean()]
            matched_scores.append(matched)
        writer.writerow([panel,held,len(a),int(y[test].sum()),ok.sum(),movable,
                         *[f'{v:.10f}' for v in (a.mean(),b.mean(),*matched)],*['']*(3-len(matched))])
    if calendar:
        print(panel,'train',int(train.sum()),'test',int((~train).sum()),'test days',len(scores),
              'base full',*np.round(np.mean(scores,axis=0)[1:],7))
        matched = np.array(matched_scores)
        print('matched',len(matched),'base full swap',*np.round(matched.mean(0),7))
        for index in (0,2):
            gain = matched[:,index]-matched[:,1]
            omit = (gain.sum()-gain)/(len(gain)-1)
            print('rival',index,'omit gain range',*np.round([omit.min(),omit.max()],7))
        return
    print(panel,'rows',len(y),'days',len(scores),'positive',int(y.sum()),'matched dates',len(matched_scores),
          'units',len(matched_units))
    print('matched base full swap',*np.round(np.mean(matched_scores,axis=0),7))
    print('year days base full omit_gain')
    yr,a,b = np.array(scores).T
    for v in sorted(set(yr)):
        mask = yr==v
        print(int(v),mask.sum(),*np.round([a[mask].mean(),b[mask].mean(),(a-b)[~mask].mean()],7))
    for label,m in [('all',yr>0),('through 2010',yr<=2010)]:
        print(label,m.sum(),*np.round([a[m].mean(),b[m].mean(),(a-b)[m].mean()],7))


with (here/'id-labelselection-days.csv').open('w') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow('panel date rows positive matched changeable base full matched_base matched_full swap'.split())
    run(rows,out,'all')
    run([r for r in rows if not r[-1] or r[-1].isdigit()],out,'plain')

    positives = [(n,k) for _,k,_,_,n in rows if n.isdigit() and int(n)]
    print('positive missing unit',sum(n not in unit for n,k in positives),
          'different unit',sum(n in unit and unit[n]!=k for n,k in positives))
    historical = {n:k for d,k,_,_,n in rows if d.year<2010 and unit.get(n)==k}
    print('unit members original historical',len(unit),len(historical))
    previous = [r for r in rows if r[0].year<=2010]
    run(previous,out,'2010-static',True)
    run(previous,out,'2010-earlier',True,historical)
