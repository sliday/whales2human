"""Outside-role timelines only. No listener outcomes or movement values."""
from collections import Counter, defaultdict
from csv import DictReader
from fractions import Fraction as F
from hashlib import sha256
from math import ceil, expm1, log, log1p, fsum
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace
from typing import NamedTuple

EARLY = '106a 114b 119a 061b 078a 085a 090a'.split()
LATE = '091a 097a 100b 115b 134a'.split()
OTHER = ['103a']
GROUP = (EARLY, LATE, OTHER)
TAGS = EARLY + LATE + OTHER
# Usable tenths from #1371 after guard bands at release.
END = dict(zip(TAGS, (306250, 233600, 334400, 268000, 355700, 342300, 397958,
                      403041, 265737, 382230, 94948, 261749, 446952), strict=True))
PINS = {'S01/sperm-whale-dialogues.csv':'1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
        'S19A/retagged.csv':'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
        'recognition_donors.py':'ea276c466c0a7eac9458a04a1a34658388a8f12f07753d868b5d3771cab3f3ee',
        'rhythm_evidence_power.py':'ae8e87dbdbb9f82a64045eaaf4a5d776b6e49722f8698f7749aa09fec9ed0706'}


def checked(root, f):
    p = root/f
    if not __debug__ or p.is_symlink() or not p.is_file() or p.stat().st_size>32_000_000:
        raise ValueError('Check release and interpreter options')
    raw = p.read_bytes()
    if sha256(raw).hexdigest()!=PINS[f]:
        raise ValueError('Check revision')
    return raw


def local(name):
    checked(Path(__file__).parent, name)
    return SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name(name))))


class Trial(NamedTuple):
    tag: str
    line: int
    age: int
    rec: str
    ticks: tuple
    gaps: tuple


def trials(root, observer):
    labels = defaultdict(set)
    for r in DictReader(checked(root,'S01/sperm-whale-dialogues.csv').decode().splitlines()):
        if r['REC'].startswith('sw061b00') and int(r['Whale'])>1:
            labels[F(r['TsTo'])].add(r['REC'])
    calls = defaultdict(list)
    fixed = Counter()
    table = checked(root, 'S19A/retagged.csv').decode().splitlines()
    for i, r in enumerate(DictReader(table), 2):
        tag = r['Tag'][2:]
        if tag not in TAGS or r['Focal']!='0.0' or int(r['Whale'])<=1:
            continue
        t, rec = F(r['TsTo']), r['REC']
        if rec=='sw061b00':
            rec, = labels[t]
            fixed[rec] += 1
        gaps = tuple(F(r['ICI'+str(j)] or 0) for j in range(1,5))
        calls[tag].append((t,i,rec,gaps))
    assert sorted(fixed.values())==[20,46,556]
    counts = Counter()
    out = []
    for tag in TAGS:
        items = sorted(calls[tag])
        duplicates = Counter(t for t,*_ in items)
        for k, (t,i,rec,gaps) in enumerate(items):
            counts['starts'] += 1
            if t<30 or 10*(t+2)>=END[tag]:
                counts['clock'] += 1
                continue
            if duplicates[t]>1:
                counts['tie'] += 1
                continue
            n = 40 if k+1==len(items) else min(40,ceil(20*(items[k+1][0]-t)))
            assert 1<=n<=40
            out.append(Trial(tag,i,n,rec,observer.bins(gaps),gaps))
    print('Repaired',sum(fixed.values()),'outside',dict(counts),'eligible',len(out))
    return out


def series(path,j):
    # At tick j, signs report the changes available two ticks earlier.
    def at(age):
        p,f,d,g = path[max(0,age)][:4]
        return p-f, p-g, g-f, p-d, d-f
    z = tuple(a-b for a,b in zip(at(j-2),at(j-10),strict=True))
    assert z[0]==z[1]+z[2]==z[3]+z[4]
    return z


def divergence(episode):
    """Floating-point backwards diagnostic. The stop also has a rational proof."""
    cap = 0.
    for z in reversed(episode):
        if not z:
            continue
        a = log(2)*float(z)
        t = expm1(-a)
        if a!=cap:
            q = -1/t-1/(a-cap)
            if 0<q<1:
                cap = max(cap,q*a+log1p(q*t)+(1-q)*cap)
    return cap


def score(roster, model, minimum):
    paths = []
    for row in roster:
        full = model.trace(row.ticks, minimum)
        ticks = tuple(t for t in row.ticks if t<=row.age-1)
        assert full[:row.age] == model.trace(ticks,minimum,row.age-1)
        values = [series(full,j) for j in range(row.age)]
        held = sum(full[max(0,j-2)].held for j in range(row.age))
        paths.append((row,tuple(zip(*values)),held,full[6:25]))
    print('Donor minimum',minimum,'update order total split timing p-d d-f')
    for panel in GROUP:
        sample = [x for x in paths if x[0].tag in panel]
        print('Panel',panel[0],'episodes, ticks, unsupported episodes and ticks',
              len(sample), sum(t.age for t,*_ in sample), sum(bool(k) for _,_,k,_ in sample),
              sum(k for _,_,k,_ in sample))
        for index in range(5):
            energy = Counter()
            both = 0
            episodes = []
            for tag in panel:
                e = [v[index] for t,v,_,_ in sample if t.tag==tag]
                both += any(max(a)>0 for a in e) and any(min(a)<0 for a in e)
                episodes += e
                energy[tag] = sum(z*z for a in e for z in a)
            total = sum(energy.values())
            big = max(energy,key=energy.get)
            print(index, both,'dates with both signs',float(total),big,float(energy[big]/total),
                  'KL', fsum(map(divergence,episodes)))
            if panel==LATE and index<2:
                assert total < (16,9)[index]
            if panel==EARLY and index<2:
                assert 2*energy[big]>total
        # Diagnostic only, computed after causal trajectories. Average dates equally.
        losses = []
        for tag in panel:
            tests = []
            for t,_,_,values in sample:
                if t.tag!=tag:
                    continue
                a,b,c,d = t.gaps
                h = min(a,b,c,d)>0 and min(a,b)>max(c,d) and 5*(a+b)>=7*(c+d)
                tests.extend(tuple(float(u-h)**2 for u in row[:4]) for row in values)
            losses.append(tuple(fsum(x)/len(x) for x in zip(*tests)))
        print('Incoming Brier p f d g',*(fsum(x)/len(x) for x in zip(*losses)))
    return paths


def diagnostics(paths):
    # Added after the planned screen. How broadly is the update supported?
    sample = [(row,v) for row,v,_,_ in paths if row.tag in LATE]
    for key in range(2):
        energy = [sum(z*z for z in v[key]) for _,v in sample]
        total = sum(energy)
        print('Concentration',key,'one and ten largest',float(max(energy)/total),
              float(sum(sorted(energy)[-10:])/total))
        for tag in LATE:
            group = [v[key] for t,v in sample if t.tag==tag]
            print(tag,len(group),sum(any(e) for e in group),
                  float(sum(z*z for e in group for z in e)), fsum(map(divergence, group)))
        for sign in (-1,1):
            values = [(t,j,z) for t,v in sample for j,z in enumerate(v[key]) if z*sign>0]
            print('Sign',sign,'nonzero',len(values),'share',float(sum(z*z for t,j,z in values)/total))
        for level in (3,4,5):
            # Current rank at the causal information cut, pooled ranks 1 to 3.
            stage = [z for t,v in sample for j,z in enumerate(v[key])
                     if max(3,1+sum(a<=j-2 for a in t.ticks))==level]
            print('Rank',level,'bins, changed, share',len(stage),sum(bool(z) for z in stage),
                  float(sum(z*z for z in stage)/total))
        # An empty bin itself can change the evidence. Partition by whether
        # any of ranks 2 to 5 arrived in the eight ticks of new evidence.
        absent = sum(z*z for t,v in sample for j,z in enumerate(v[key])
                     if not any(j-10<k<=j-2 for k in t.ticks))
        print('Share without new mark',float(absent/total))


def main(root, power):
    donor = local('recognition_donors.py')
    model = donor.Observer(donor.load(root)[0])
    roster = trials(root, donor)
    if power or '--earlier' in sys.argv[2:]:
        calculator = local('rhythm_evidence_power.py')
    for minimum in (1,7):
        paths = score(roster, model, minimum)
        if '--detail' in sys.argv[2:]:
            diagnostics(paths)
        if power:
            for index in (0,1):
                episodes = [v[index] for t,v,_,_ in paths if t.tag in LATE]
                assert len(episodes)==269
                print('Changed episodes and bins',sum(any(a) for a in episodes),
                      sum(bool(z) for a in episodes for z in a))
                grid,sides = (2048,32) if minimum==1 else (512,16)
                lo,hi = calculator.bracket(episodes,grid,sides)
                assert 0<lo<=hi<F(4,5)
                print('Power bounds in hundred-millionths',index,lo*10**8//1,-(-hi*10**8//1),flush=True)

        # Retrospective review check. The earlier series helped set up the test.
        if minimum==1 and '--earlier' in sys.argv[2:]:
            for label,tags,n in [('early', EARLY, 1471), ('combined', EARLY+LATE, 1740)]:
                for index in (0,1):
                    episodes = [v[index] for t,v,_,_ in paths if t.tag in tags]
                    assert len(episodes)==n
                    lo,hi = calculator.bracket(episodes,2048,32)
                    print('Retrospective bounds in hundred-millionths',label,index,
                          lo*10**8//1,-(-hi*10**8//1),flush=True)

if __name__=='__main__':
    main(Path(sys.argv[1]), '--power' in sys.argv[2:])
