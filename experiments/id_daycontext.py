"""Chronological metadata control for historical catalogue IDs."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, date
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys
import openpyxl

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
s01 = root/'S01/DominicaCodas.csv'
photos = root/'independentset/photo.xlsx'
links = here/'s07-join-audit/clip-rows.csv'
for path,digest in [
    (s01,'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),
    (photos,'10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f'),
    (links,'32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55')]:
    assert sha256(path.read_bytes()).hexdigest()==digest

with links.open() as f:
    lines = {int(r['line']) for r in csv.DictReader(f)}
mapped = set()
training = defaultdict(Counter)
dates = defaultdict(set)
latest = {}
held = defaultdict(Counter)
counts = Counter()
ambiguous = Counter()
units_by_id = defaultdict(set)
with s01.open(encoding='utf-8-sig') as f:
    for i,r in enumerate(csv.DictReader(f),2):
        if not 1<=int(r['codaNUM2018'])<=4930:
            continue
        d = datetime.strptime(r['Date'],'%d/%m/%Y').date()
        if i in lines:
            mapped.add(d)
        n,u = r['IDN'],r['Unit']
        if n and not n.isdigit():
            ambiguous['prior' if d.year<2010 else 'held' if d.year==2010 else 'later']+=1
        if n.isdigit() and int(n) and u:
            units_by_id[n].add(u)
        if not n.isdigit() or not int(n) or not u:
            counts['unavailable']+=1
        elif d.year < 2010:
            counts['train']+=1
            training[u][n]+=1
            dates[u,n].add(d)
            latest[u] = max(latest.get(u,d),d)
        elif d.year==2010:
            counts['test']+=1
            held[d,u][n]+=1
        else:
            counts['later']+=1
print('historical',dict(counts))
print('ambiguous',dict(ambiguous),'multi_unit',sum(len(v)>1 for v in units_by_id.values()))
rosters = defaultdict(set)
alternate = defaultdict(set)
it = openpyxl.load_workbook(photos,read_only=True,data_only=True)['Pix'].values
head = next(it)
for row in it:
    r = dict(zip(head,row))
    if str(r['IDN']).isdigit() and int(r['IDN']) and r['Class']!='M':
        alternate[r['DateTime'].date()].add(str(int(r['IDN'])))
        rosters[date(r['Year'],r['Month'],r['Day'])].add(str(int(r['IDN'])))


def winners(freq, roster):
    choices = (set(freq)&roster) or set(freq)
    best = max(freq[n] for n in choices)
    return {n for n in choices if freq[n]==best}


def average(rows):
    return tuple(mean(c) for c in zip(*rows))


def fmt(values):
    return ' '.join(f'{v:.6f}' for v in values)


def run(unmapped, by_dates, equal_ids):
    daily = defaultdict(list)
    total = Counter()
    missing = set()
    for (d,u),targets in sorted(held.items()):
        if unmapped and d in mapped:
            continue
        size = sum(targets.values())
        total['opportunities']+=size
        freq = training[u]
        if len(freq)<2:
            total['excluded']+=size
            print('excluded',d,u,size,'names',len(freq))
            continue
        if by_dates:
            freq = {n:len(dates[u,n]) for n in freq}
        yesterday = rosters[latest[u]]
        choices = [winners(freq,seen) for seen in [set(),rosters[d],yesterday]]
        unseen = sum(v for n,v in targets.items() if n not in freq)
        missing.update((u,n) for n in targets if n not in freq)
        total['alternate_unpictured']+=sum(v for n,v in targets.items() if n not in alternate[d])
        unpictured = sum(v for n,v in targets.items() if n not in rosters[d])
        total['eligible']+=size
        total['unseen']+=unseen
        total['unpictured']+=unpictured
        total['changed']+=size*(choices[0]!=choices[1])
        total['fallback']+=size*(not set(freq)&rosters[d])
        weights = {n:(1 if equal_ids else v) for n,v in targets.items()}
        scores = [sum(weights.get(n,0) for n in selected)/len(selected)/sum(weights.values())
                  for selected in choices]
        daily[d].append(scores)
        print(d,u,size,len(targets),unseen,unpictured,len(freq),len(set(freq)&rosters[d]),
              int(choices[0]!=choices[1]),*[len(c) for c in choices],fmt(scores))
    print('counts',dict(total),'distinct_new',len(missing))
    by_day = {d:average(v) for d,v in daily.items()}
    for d,values in by_day.items():
        print('date',d,fmt(values))
    if len(by_day)>1:
        for day in by_day:
            base,photo,past = average(v for d,v in by_day.items() if d!=day)
            print('omit',day,fmt((photo-base,photo-past)))
    print('mean',len(by_day),fmt(average(by_day.values())))


print('date unit rows distinct_IDs unseen unpictured candidates seen_candidates changed tiesBase tiesPhoto tiesPrevious base photo previous')
for unmapped in (True,False):
    for by_dates,equal_ids in [(False,False),(True,False),(False,True)]:
        print('unmapped',unmapped,'train_by_dates',by_dates,'equal_test_IDs',equal_ids)
        run(unmapped,by_dates,equal_ids)
