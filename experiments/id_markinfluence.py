"""Single January 23 PCM-component interventions on #2221."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import math
import sys
import numpy as np

here = Path(__file__).resolve().parent
release = Path(sys.argv[2]).resolve()
for name,sha in [('id_runoff','57b047c2389781c91b70cc13b838c18d3f871c9bf36bfcaa35963f5e7fcd9ee3'),
                 ('id_runoffmask','6106bf4ad2cc01156ae62bb31c7d47dbe335613ef1eb0ef1a7d036c6047acaa2')]:
    if sha256((release/(name+'.py')).read_bytes()).hexdigest()!=sha:
        raise ValueError(name)
sys.path.insert(0,str(release))
from id_runoffmask import clip,day,y,block,read,predict,direct,pos


def write(key,rows):
    with (here/f'id-markinfluence-{key}.csv').open('w') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


marks = read(Path(sys.argv[3]),'b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da')
reference = read(Path(sys.argv[4]),'c4b8b0823bcb92008f5a4d774923873cc111911ac9cef873094564bed55bc6c8')
ref = {int(r['clip']):r for r in reference if r['omit']=='none'}
sets = defaultdict(set)
for row in marks:
    sets[int(row['clip'])].add(row['samples'])
unique = np.array([len(sets[c])==1 for c in clip])
assert len(ref)==144 and unique.sum()==167
mode = np.array(['singleton' if sum(block==b)==1 else 'pure' if len(set(y[block==b]))==1 else 'mixed' for b in block])
q = np.array([pos[c] for c in sorted(ref)])
dates = sorted(set(day[q]))
folds = [(day<d,np.flatnonzero(day[q]==d)) for d in dates]
rules = ['first','rerank','base','gate']


def model(mask):
    result = np.full((len(q),5),'',dtype='<U16')
    for past,ix in folds:
        train = past&mask
        ids = set(y[train])
        if len(ids)<2 or not any(len(set(day[train&(y==a)]))>=2 for a in ids):
            raise ValueError('unsupported history')
        assert len(ids)>=2
        roster,scores = predict(train,q[ix])
        pairs = defaultdict(list)
        for k,r in zip(ix,scores):
            i,j = np.argsort(-r,kind='stable')[:2]
            assert r[i]>r[j]
            result[k,0]=roster[i]
            if r[i]>=.80:
                result[k,2]=roster[i]
            result[k,4]="-".join(sorted((roster[i],roster[j])))
            pairs[tuple(sorted((roster[i],roster[j])))].append(k)
        for pair,indices in pairs.items():
            p = direct(train&np.isin(y,pair),q[indices])
            for k,v in zip(indices,p):
                result[k,1]=pair[1] if v>.5 else pair[0] if v<.5 else result[k,0]
                if result[k,0]==result[k,1]:
                    result[k,3]=result[k,2]
    return result


old = model(np.ones(len(clip),bool))
actual = model(unique)
for start,pred in [('old_',old),('',actual)]:
    expect = [[ref[clip[i]][start+key] for key in rules] for i in q]
    np.testing.assert_array_equal(pred[:,:4],expect)
absent = np.array([ref[clip[i]]['status']!='known' for i in q])
assert absent.sum()==12
start = '2005-01-23'
first = day[q]=='2005-02-01'
assert len(q)==144 and first.sum()==29
assert (old[first,1]==y[q[first]]).sum()==14 and (actual[first,1]==y[q[first]]).sum()==1
subsets = {'all':np.ones(len(q),bool),'first':first,'first_5560':first&(y[q]=='5560'),
           'first_5130':first&(y[q]=='5130'),'later':~first}
for d in dates:
    subsets[d]=day[q]==d
for label,sub in list(subsets.items()):
    subsets[label+'_pair']=sub&(old[:,4]=='5560-5561')
summary = []
changes = []
for action,base in [('restore',actual),('remove',old)]:
    baseline = unique if action=='restore' else np.ones(len(clip),bool)
    for c in sorted(set(block[day==start])):
        members = block==c
        assert set(day[members])=={start}
        mask = baseline.copy()
        mask[members]=action=='restore'
        modified = mask!=baseline
        if not modified.any():
            continue
        labels = sorted(set(y[modified]))
        group = ('other' if '5560' not in labels else 'only' if len(labels)==1 else 'mixed')
        lost = set(y[baseline&(day==start)])-set(y[mask&(day==start)])
        result = model(mask)
        meta = dict(action=action,component=c,changed_clips=' '.join(map(str,clip[modified])),
                    names=' '.join(labels),group=group,all_names=' '.join(sorted(set(y[members]))),
                    lost_support=' '.join(sorted(lost)))
        for k in np.flatnonzero((base!=result).any(axis=1)):
            changes.append(dict(**meta,date=day[q[k]],clip=clip[q[k]],actual=y[q[k]],
                                original='|'.join(base[k]),after='|'.join(result[k])))
        for key,sub in subsets.items():
            if not sub.any():
                continue
            z = y[q[sub]]
            before = base[sub]
            after = result[sub]
            ids = block[q[sub]]
            sizes = Counter(ids)
            weight = np.array([1/sizes[i] for i in ids])
            a,b = before[:,1]==z,after[:,1]==z
            known = ~absent[sub]
            row = dict(**meta,scope=key,n=len(z),components=len(sizes),
                       old=int(a.sum()),new=int(b.sum()),delta=int(b.sum()-a.sum()),
                       gained=int(sum(~a&b)),lost=int(sum(a&~b)),
                       original_mass=float(weight@a),new_mass=float(weight@b),
                       pair_changes=int(sum(before[:,4]!=after[:,4])),
                       changed=int(sum(before[:,1]!=after[:,1])),
                       old_first=int(sum(before[:,0]==z)),new_first=int(sum(after[:,0]==z)))
            for prefix,res in [('old',before),('new',after)]:
                for j,name in [(2,'base'),(3,'gate')]:
                    call=res[:,j]!=''
                    good=res[:,j]==z
                    row.update({prefix+'_'+name+'_issues':sum(call),prefix+'_'+name+'_hits':sum(good),
                                prefix+'_'+name+'_wrong':sum(call&known&~good),
                                prefix+'_'+name+'_absent':sum(call&~known)})
            summary.append(row)
write('changes',changes)
write('summary',summary)
assert not any(r['lost_support'] for r in summary)
print('action group scope count n base min median max min_mass max_mass max_lost max_gained max_pair_changes')
for act in ('restore','remove'):
    for g in ('all','only','mixed','other'):
        for label in ('first','first_5560','first_5130','first_pair','later','later_pair','all'):
            pool = [r for r in summary if r['action']==act and r['scope']==label and (g=='all' or r['group']==g)]
            if pool:
                z = [r['new'] for r in pool]
                mass = [r['new_mass'] for r in pool]
                print(act,g,label,len(pool),pool[0]['n'],pool[0]['old'],min(z),np.median(z),max(z),
                      round(min(mass),3),round(max(mass),3),*[max(r[k] for r in pool) for k in ('lost','gained','pair_changes')])
