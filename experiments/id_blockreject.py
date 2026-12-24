"""Reproduce the six held dates of #1407, then jackknife reference dates."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys
import warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

here = Path(__file__).parent.resolve()
dates = ('2005-01-23','2005-01-26','2005-02-03','2005-02-07','2005-02-17','2005-02-18')


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def inputs(root):
    features = read(here/'id-pooledlag-features.csv',
        '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
    source = read(root/'S01/DominicaCodas.csv',
        '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
    locators = read(here/'s07-join-audit/clip-rows.csv',
        '32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55')
    mapping = {r['clip']:int(r['line'])-2 for r in locators}
    x = []
    for r in features:
        s = source[mapping[r['clip']]]
        d,m,y = s['Date'].replace('-','/').split('/')
        assert r['label']==s['IDN'] and r['day']==f'{y}-{m}-{d}'
        n = int(float(s['nClicks']))
        x.append([n]+[float(s[f'ICI{i}']) for i in range(1,n)]+[0]*(10-n)
                 +[float(r[f'x{i}']) for i in range(9,39)])
    assert np.shape(x)==(231,40)
    return features,np.array(x)


def classify(x,y,train,test):
    scaler = StandardScaler().fit(x[train])
    model = LogisticRegression(solver='liblinear',multi_class='ovr',class_weight='balanced',
                               C=1,random_state=1,max_iter=500,tol=.0001)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',FutureWarning)
        model.fit(scaler.transform(x[train]),y[train])
    prob = model.predict_proba(scaler.transform(x[test]))
    return model.classes_[prob.argmax(1)],prob.max(1)


def equal_count(score,count):
    if not count:
        return np.zeros(len(score))
    cut = sorted(score,reverse=True)[count-1]
    assert cut>=.90
    return (score>cut)+(score==cut)*((count-sum(score>cut))/sum(score==cut))


def trials(features,x,panel,winner=False):
    day = np.array([r['day'] for r in features])
    y = np.array([r['label'] for r in features])
    use = np.array([panel=='all' or r['clean']=='1' for r in features])
    closed = []
    for d in dates:
        test = np.flatnonzero(use&(day==d))
        pool = use&(day!=d)
        closed.extend(classify(x,y,pool,test)[0]==y[test])
        for omitted in sorted(set(y[test])):
            train = pool&(y!=omitted)
            pred,score = classify(x,y,train,test)
            refdays = sorted(set(day[train]))
            changes = [[] for i in test]
            for r in refdays:
                keep = train & (day!=r)
                assert set(y[keep])==set(y[train])
                opt,prob = classify(x,y,keep,test)
                for j in np.flatnonzero((score>=.9)&((pred!=opt)|((prob<.9) & (not winner)))):
                    changes[j].append(r)
            valid = (score>=.9)&np.array([not v for v in changes])
            control = equal_count(score,sum(valid))
            assert abs(sum(valid)-sum(control))<1e-10
            for j,i in enumerate(test):
                yield dict(panel=panel,day=d,clip=features[i]['clip'],label=y[i],
                           omit=omitted,winner=pred[j],score=score[j],issued=int(score[j]>=.9),
                           kept=int(valid[j]),control=control[j],failed=' '.join(changes[j]))
    if panel=='all':
        assert sum(closed)==142 and len(closed)==190
    print(panel,'intact forced',sum(closed),len(closed))


def counts(group):
    absent = [r for r in group if r['label']==r['omit']]
    known = [r for r in group if r['label']!=r['omit']]
    cells = [len(absent),len(known)]
    for key in ('issued','kept','control'):
        cells.extend([sum(r[key] for r in absent),
              sum(r[key] for r in known if r['winner']==r['label']),
              sum(r[key] for r in known if r['winner']!=r['label'])])
    print(*(f'{v:g}' for v in cells))


def summarize(group):
    panel = group[0]['panel']
    if panel=='all':
        absent = [r for r in group if r['label']==r['omit']]
        assert len({(r['day'],r['omit']) for r in group})==15
        assert len(absent)==190 and len(group)==583 and sum(r['issued'] for r in absent)==39
    print(panel,'masked known, then (false hits wrong) for original stable control')
    print('pooled',end=' ')
    counts(group)
    for k in ('day','omit'):
        for val in sorted({r[k] for r in group}):
            print(val,end=' ')
            counts([r for r in group if r[k]==val])
    copies = Counter(r['clip'] for r in group if r['label']!=r['omit'])
    print(panel,'known averaged per clip',len(copies),'correct wrong')
    for key in ('issued','kept','control'):
        print(key,*[round(sum(r[key]/copies[r['clip']] for r in group if r['label']!=r['omit']
                      and (r['winner']==r['label'])==ok)/len(copies),6) for ok in (True,False)])
    print(panel,'masked savings omitting each date')
    for d in dates:
        print(d,sum(r['control']-r['kept'] for r in group if r['label']==r['omit'] and r['day']!=d))


if __name__=='__main__':
    features,x = inputs(Path(sys.argv[1]))
    winner = '--winner' in sys.argv
    rows = []
    for panel in ('all','clean'):
        group = list(trials(features,x,panel,winner))
        summarize(group)
        rows.extend(group)
    output = 'id-blockreject-winner.csv' if winner else 'id-blockreject-decisions.csv'
    with (here/output).open('w') as f:
        out = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
