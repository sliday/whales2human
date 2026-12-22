"""Reproduce the 244 and 620 selection gates only. No response variables."""
import csv
import io
import json
import math
import re
import struct
import sys
import zlib
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import median
from typing import NamedTuple

PINS = {
    'S01/DominicaCodas.csv':'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
    'S19A/retagged.csv':'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'S58B/codamd.csv':'e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899',
    'S06/sw14_119aprh10.mat':'1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48',
    'S06/sw14_119bprh10.mat':'782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e',
    'S06/sw15_078aprh10.mat':'d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c',
    'S06/sw15_078cprh10.mat':'88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704',
    'S06/sw15_090aprh10.mat':'3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371',
    'S06/sw15_090bprh10.mat':'277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8',
    'S06/sw15_091aprh10.mat':'f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e',
    'S06/sw15_091bprh10.mat':'b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853',
}


def verified(root, key):
    p = root/key
    assert key in PINS and not p.is_symlink() and p.is_file()
    b = p.read_bytes()
    if sha256(b).hexdigest() != PINS[key]:
        raise ValueError('input pin mismatch')
    return b


def rows(root, key):
    return csv.DictReader(io.StringIO(verified(root, key).decode('utf-8-sig'), newline=''),
                          strict=True)


def element(buf, k):
    kind, length = struct.unpack_from('<HH', buf, k)
    if length:
        assert length <= 4
        return kind, buf[k+4:k+4+length], k+8
    length, = struct.unpack_from('<I', buf, k+4)
    return kind, buf[k+8:k+8+length], k+8+((length+7)//8)*8


@lru_cache(None)
def finite(root, tag, day):
    """Keep availability flags only, no movement measures or time series."""
    data = verified(root, f'S06/sw{day[2:4]}_{tag}prh10.mat')
    assert data[126:128] == b'IM'
    flags = {}
    i = 128
    while i < len(data):
        kind, length = struct.unpack_from('<II', data, i)
        buf = data[i:i+8+length]
        assert len(buf)==length+8
        i += length+8
        if kind==15:
            stream = zlib.decompressobj()
            buf = stream.decompress(buf[8:], 128_000_000)
            assert stream.eof
        assert struct.unpack_from('<I',buf)[0]==14
        _, _, pos = element(buf,8)
        _, dims, pos = element(buf,pos)
        _, name, pos = element(buf,pos)
        if name not in (b'p',b'pitch',b'fs'):
            continue
        assert name not in flags
        kind, raw, _ = element(buf,pos)
        v = array({1:'b',2:'B',3:'h',4:'H',5:'i',6:'I',7:'f',9:'d'}[kind])
        v.frombytes(raw)
        if sys.byteorder!='little':
            v.byteswap()
        assert math.prod(struct.unpack('<II',dims))==len(v)
        if name==b'fs':
            assert list(v)==[10]
            flags[name] = True
        else:
            flags[name] = bytes(map(math.isfinite,v))
    assert len(flags)==3 and len(flags[b'p'])==len(flags[b'pitch'])
    return flags[b'p'],flags[b'pitch']


class C(NamedTuple):
    idx:int
    tag:str
    key:str
    claim:bool
    valid:bool
    other:bool
    start:object
    duration:object
    end:object
    rhythm:str
    gaps:tuple
    n:int


def roster(root, num):
    calendar = {}
    for r in rows(root,'S01/DominicaCodas.csv'):
        d,m,y = map(int,re.split('[-/]',r['Date']))
        day = date(y,m,d).isoformat()
        known = calendar.setdefault(r['codaNUM2018'],day)
        assert known == day
    marks = defaultdict(list)
    for idx,r in enumerate(rows(root,'S19A/retagged.csv'),2):
        tag = r['Tag'].removeprefix('sw')
        assert re.fullmatch('[0-9]{3}[a-z]',tag)
        count = Decimal(r['nClicks'])
        n = int(count)
        assert count==n and n>0
        gaps = tuple(num(r['ICI'+str(j)]) for j in range(1,min(n,41)))
        duration = sum(gaps)
        t = num(r['TsTo'])
        f,w = r['Focal'],r['Whale']
        claim = f=='1.0' or w=='1'
        valid = f=='1.0' and w=='1' and len(gaps)==n-1 and all(x>0 for x in gaps)
        other = f=='0.0' and w.isdigit() and int(w)>1
        marks[tag].append(C(idx,tag,r['codaNUM2018'],claim,valid,other,t,duration,
                            t+duration,r['guy_coda_type'],gaps,n))
    days = {}
    for tag,group in marks.items():
        days[tag], = {calendar[c.key] for c in group if c.key in calendar}
        assert date.fromisoformat(days[tag]).timetuple().tm_yday==int(tag[:3])
    return marks,days


def selection(root, num, history=False):
    marks,days = roster(root,num)
    disputed = set()
    linked = defaultdict(list)
    offsets = {}
    counts = {}
    tol = num('0.002')
    for a,b in combinations(sorted(marks),2):
        if days[a]!=days[b]:
            continue
        by_count = defaultdict(list)
        for v in marks[b]:
            by_count[v.n].append(v)
        pairs = [(u,v) for u in marks[a] for v in by_count[u.n]
                 if all(abs(x-y)<=tol for x,y in zip(u.gaps,v.gaps,strict=True))]
        for u,v in pairs:
            if u.claim and v.claim:
                disputed.update((u.idx,v.idx))
        lag = sorted(v.start-u.start for u,v in pairs if u.n>=3)
        if not lag:
            continue
        widths = [sum(t-anchor<=3 for t in lag[i:]) for i,anchor in enumerate(lag)]
        peak = max(widths)
        if peak<5:
            continue
        i = widths.index(peak)
        off = median(lag[i:i+peak])
        offsets[a,b],offsets[b,a] = off,-off
        counts[a+'/'+b] = peak
        for u,v in pairs:
            if abs(v.start-u.start-off)<=num('1.5'):
                linked[u.idx,b].append(v)
                linked[v.idx,a].append(u)
    bad_ends = {a:sorted(r.end for r in group if r.idx in disputed)
                for a,group in marks.items()}
    valid = {a:sorted((r for r in group if r.valid),key=lambda c:c.start)
             for a,group in marks.items()}

    def clear(a,t):
        ends = bad_ends[a]
        i = bisect_right(ends,t)
        return not i or ends[i-1]<t-30

    def in_span(b,t):
        return bool(valid[b]) and valid[b][0].start<=t<=valid[b][-1].end

    def coverage(a,t,left,right,pitch=True):
        series = finite(root,a,days[a])
        idx = math.floor(t*10+(0 if num==Decimal else 1e-9))
        first,last = idx-left*10,idx+right*10
        return first>=0 and last<len(series[0]) and all(
            0 not in v[first:last+1] for v in (series if pitch else series[:1]))

    eligible = []
    flow = Counter()
    for a in marks:
        for b in marks:
            if a==b or days[a]!=days[b]:
                continue
            for u in marks[a]:
                if not u.claim:
                    continue
                flow['candidates']+=1
                if (a,b) not in offsets:
                    flow['unmapped']+=1
                elif not u.valid:
                    flow['invalid']+=1
                elif not (clear(a,u.end) and clear(b,u.end+offsets[a,b])):
                    flow['disputed']+=1
                else:
                    eligible.append((u,b,u.end+offsets[a,b]))
    manual = {}
    for r in rows(root,'S58B/codamd.csv'):
        if r['focal']=='True':
            k = r['codanum']
            assert k not in manual
            manual[k] = (r['handv'],num(r['Duration']))
    parent, retained = {},{}
    for u,b,t in eligible:
        a = u.tag
        category,duration = manual.get(u.key,('',0))
        if category not in ('a','i') or abs(u.duration-duration)>num('.001'):
            flow['unrated']+=1
            continue
        if not in_span(b,t):
            flow['span']+=1
            continue
        if not (coverage(a,u.end,10,0,False) and coverage(b,t,10,10)):
            flow['coverage']+=1
            continue
        assert re.fullmatch('[A-Za-z0-9+?. _/-]{0,40}',u.rhythm)
        assert (u.idx,b) not in parent
        parent[u.idx,b] = (a,b,u.rhythm,category)
        hits = linked[u.idx,b]
        if len(hits)!=1:
            flow['multiple' if hits else 'unlinked']+=1
            continue
        v, = hits
        if len(linked[v.idx,a])!=1:
            flow['reverse_ambiguity']+=1
        elif not v.other:
            flow['role']+=1
        elif not in_span(b,v.end) or not clear(b,v.end):
            flow['local_exclusion']+=1
        elif not all(coverage(tag,stamp,20,10)
                     for tag,stamp in [(a,u.end),(b,t),(b,v.end)]):
            flow['local_coverage']+=1
        else:
            assert (u.idx,v.idx) not in retained
            retained[u.idx,v.idx] = (a,b,u.rhythm,category)
    flow.update(disputed_rows=len(disputed),parent=len(parent),retained=len(retained))
    if history:
        return retained, marks, disputed, valid
    return parent,retained,dict(flow),counts


def summarize(root):
    original = selection(root,float)
    exact = selection(root,Decimal)
    assert original == exact, "Float and exact decimal membership or flow disagreement"
    before,kept,flow,clocks = original
    groups = defaultdict(Counter)
    for a,b,r,c in kept.values():
        groups[a,b,r][c]+=1
    table = [dict(A=a,B=b,rhythm=r,a=k['a'],i=k['i'])
             for (a,b,r),k in sorted(groups.items())]
    dates = defaultdict(Counter)
    for a,b,r,c in kept.values():
        dates[a[:3]][c]+=1
    mixed = sum(sum(c.values()) for c in groups.values() if min(c['a'],c['i']))
    pairs = sum(min(c['a'],c['i']) for c in groups.values())
    n_mixed = sum(bool(k['a'] and k['i']) for k in groups.values())
    parent_by_direction = Counter(a+'->'+b for a,b,_,_ in before.values())
    assert flow['candidates']==832 and flow['parent']==206 and flow['retained']==116
    assert len(groups)==14 and mixed==78 and sum(sum(k.values()) for k in groups.values())==116
    assert {d:(v['a'],v['i']) for d,v in dates.items()}=={
        '078':(2,6),'090':(31,29),'091':(26,7),'119':(9,6)}
    return dict(flow=flow,matched_clock_sizes=clocks,counts_by_day_of_year=dates,
                parent_by_direction=parent_by_direction,mixed_blocks=n_mixed,
                exact_parent_agreement=before==exact[0],exact_kept_agreement=kept==exact[1],
                decimal_flow=exact[2],decimal_clocks=exact[3],blocks=len(table),
                calls_in_mixed_blocks=mixed,max_unspaced_pairs=pairs,table=table)


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit('Run with one data folder and assertions enabled')
    print(json.dumps(summarize(Path(sys.argv[1])),indent=2))
