"""Audit exact preselected anchor survival and center shift with fixed gallery."""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import csv
import sys
import wave
import numpy as np

here = Path(__file__).parent


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def indexed(path,digest):
    return {(r['component'],r['second']):r for r in read(path,digest)}


def save(key,rows):
    with (here/f'id-namechain-{key}.csv').open('w',newline='') as f:
        w = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def lag(y,centers):
    seq = []
    for a in centers:
        cut = y[a-88:a+353].astype(float)
        assert len(cut)==441
        cut -= cut.mean()
        norm = cut@cut
        if not norm:
            raise ValueError('zero energy')
        seq.append([abs(cut[:-j]@cut[j:])/norm for j in range(89,221)])
    return int(np.mean(seq,axis=0).argmax())+89


def credit(q,refs):
    costs = [sum(abs(a-b) for a,b in zip(q,order)) for order in [refs,refs[::-1]]]
    return (0.5 if costs[0]==costs[1] else float(costs[0]<costs[1])),costs


def run(root,anchor_path,case_path,query_path,peak_path,decision_path):
    anchors = read(anchor_path,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
    meta = {r['clip']:r for r in read(here/'id-pooledlag-features.csv',
        '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
    cases = indexed(case_path,'5739b8f12f72dc7d010c4b49e501142e8671a5a6f9998008e4efe804f6cb91a4')
    queries = indexed(query_path,'963dc7fd02467c636059507b8857ab71ee39ebb05ba58a36a381142fe4063f96')
    pool = indexed(peak_path,'3e1b14af030838a13058e92a39cfff4b5d5f66213be26a1fa893cacc1b283180')
    decisions = indexed(decision_path,'424410ed8fee2ba640a0384250b086fc18d9515545bba0ab54bdebe67861942b')
    assert set(queries)|{('226','1')}=={k for k,r in cases.items() if r['clean_past']=='1'}
    digest = sha256()
    audio = {}
    for j in range(1,363):
        path = root/'S07'/f'{j}.wav'
        digest.update(sha256(path.read_bytes()).digest())
        if str(j) in meta:
            with wave.open(str(path)) as f:
                assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(44100,2,1)
                audio[str(j)] = np.frombuffer(f.readframes(f.getnframes()),'<i2')
    if digest.hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
        raise ValueError('S07 release mismatch')
    shifts,groups,windows = {},defaultdict(list),{}
    freq = Counter(r['window'] for r in anchors)
    for r in anchors:
        i,w,a = r['clip'],r['window'],int(r['local'])
        shifts[i] = int(r['offset'])
        cut = audio[i][a-88:a+353]
        assert windows.setdefault(cut.tobytes(),w)==w
        groups[r['component']].append((a+shifts[i],i,w))
    assert len(windows)==len(freq)==1256
    rows,trace = [],[]
    for key,case in cases.items():
        if case['clean_past']!='1':
            continue
        c,s = key
        marks = sorted(groups[c])
        clips = {i for t,i,w in marks}
        origin = min(shifts[i] for i in clips)
        assert origin==int(pool[key]['origin'])
        start = origin+44100*int(s)
        cell = [(t,i,w) for t,i,w in marks if start<=t<start+44100]
        clean = defaultdict(list)
        for t,i,w in cell:
            if freq[w]==1 and sum(abs(t-u)<=441 for u,_,_ in marks)==1:
                clean[meta[i]['label']].append((t,i))
        assert len(clean)==2 and min(map(len,clean.values()))>=2
        if any(v[0][1]!=v[1][1] for v in clean.values()):
            assert key==('226','1')
            continue
        q = queries[key]
        names = sorted(clean,key=lambda n:clean[n][0][0])
        assert q['first']==names[0] and q['names']==case['names']==' '.join(sorted(names))
        assert {meta[i]['day'] for i in clips}=={q['day']}=={case['day']}
        picks = [start+int(v) for v in pool[key]['picks'].split()]
        entry = dict(component=c,second=s,day=q['day'],names=q['names'],any_four=int(decisions[key]['joint13']))
        original,shifted,used = [],[],set()
        for j,n in enumerate(names):
            i = q[f'clip{j}']
            times = list(map(int,q[f'anchors{j}'].split()))
            assert clean[n][:2]==[(a+shifts[i],i) for a in times]
            original.append(lag(audio[i],times))
            assert original[-1]==int(q[f'query{j}'])
            moves = []
            for a in times:
                target = a+shifts[i]
                match = [k for k,p in enumerate(picks) if abs(p-target)<=88]
                assert len(match)<=1
                rank,delta,local = '','',''
                reason = 'absent'
                if match:
                    k = match[0]
                    p = picks[k]
                    rank,delta,local = k+1,p-target,p-shifts[i]
                    near = [(t,b) for t,b,w in cell if abs(t-p)<=abs(delta)]
                    if near!=[(target,i)] or k in used:
                        reason = 'ambiguous'
                    elif local<88 or local+353>len(audio[i]):
                        reason = 'crop_edge'
                    else:
                        assert decisions[key]['assignment'].split()[k]==n
                        for b in clips:
                            l,h = max(p-88,shifts[b]),min(p+353,shifts[b]+len(audio[b]))
                            if h>l:
                                assert np.array_equal(audio[b][l-shifts[b]:h-shifts[b]],
                                                      audio[i][l-shifts[i]:h-shifts[i]])
                        used.add(k)
                        reason = 'ok'
                        moves.append(local)
                trace.append(dict(component=c,second=s,group=j,clip=i,anchor=a,rank=rank,
                                  displacement=delta,center=local,status=reason))
            shifted.append(moves)
            entry[f'clip{j}'] = i
            entry[f'original{j}'] = original[-1]
        refs = [float(q[f'median{j}']) for j in (0,1)]
        initial,costs = credit(original,refs)
        assert initial==float(q['lag']) and costs==[float(q[f'cost{j}']) for j in (0,1)]
        entry.update(initial=initial,recovered=len(used),complete=int(len(used)==4),
                     moved0='',moved1='',moved='')
        if len(used)==4:
            assert entry['any_four']
            after = [lag(audio[q[f'clip{j}']],shifted[j]) for j in (0,1)]
            entry.update(moved0=after[0],moved1=after[1],moved=credit(after,refs)[0])
        rows.append(entry)
    assert len(rows)==20 and len(trace)==80
    save('marks',trace)
    save('decisions',rows)
    print('marks',Counter(r['status'] for r in trace),'per cell',Counter(r['recovered'] for r in rows))
    print('transitions',Counter((r['initial'],r['moved']) for r in rows))
    print('group n any_four complete components original_correct tie reverse shifted_correct tie reverse')
    for key in ['all',*sorted({r['day'] for r in rows}),*sorted({r['names'] for r in rows})]:
        sub = [r for r in rows if key in ['all',r['day'],r['names']]]
        paired = [r for r in sub if r['complete']]
        print(key.replace(' ','/'),len(sub),sum(r['any_four'] for r in sub),len(paired),
              len({r['component'] for r in paired}),
              *(sum(r[field]==v for r in paired) for field in ['initial','moved'] for v in [1,.5,0]))


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
