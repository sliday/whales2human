"""Full-grid exclusion comparison with fixed worksheet isolation."""
from collections import Counter, defaultdict
from hashlib import file_digest
from pathlib import Path
import csv
import sys
import numpy as np
from scipy.signal import butter,find_peaks,sosfiltfilt
import soundfile as sf
import xlrd

here = Path(__file__).parent.resolve()
manifest = {}
for k in ('paired-opening','inputs','may-audio'):
    for line in (here/(k+'.sha256')).read_text().splitlines():
        if line.strip():
            digest,name = line.split(maxsplit=1)
            manifest[name] = digest


def checked(path,digest):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError(path)
    return path


def write(key,rows):
    with (here/f'id-rowguard-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def audio(root,panel,name):
    rel = f'{panel}/{name}'+('.flac' if panel=='S04' else '.WAV')
    return sf.SoundFile(checked(root/rel,manifest[rel]))


def worksheet(root,panel,name,fs):
    rel = f'{panel}/{name}.xls'
    sheet = xlrd.open_workbook(str(checked(root/rel,manifest[rel]))).sheet_by_index(0)
    seen = set()
    times = []
    for i in range(int(panel=='S04'),sheet.nrows):
        t = tuple(round(v*fs) for v in sheet.row_values(i)[4*int(panel=='S04'):] if isinstance(v,(int,float)))
        if t not in seen:
            seen.add(t)
            times.extend((v,i+1) for v in t)
    times.sort()
    cells = defaultdict(list)
    for j,(t,line) in enumerate(times):
        iso = (j==0 or t-times[j-1][0]>fs//100) and (j+1==len(times) or times[j+1][0]-t>fs//100)
        cells[t//fs].append((t%fs,line,iso))
    return cells


def peaks(f,sos,s):
    fs = f.samplerate
    m = fs//50
    a,b = s*fs-m,(s+1)*fs+m
    lo,hi = max(a,0),min(len(f),b)
    f.seek(lo)
    x = np.pad(f.read(hi-lo,always_2d=True)[:,0],(lo-a,b-hi),mode='reflect')
    z = abs(sosfiltfilt(sos,x))
    pos = find_peaks(z)[0]
    pos = pos[(pos>=m)&(pos<m+fs)]
    y = np.zeros_like(z)
    y[pos] = z[pos]
    for ms in (10,4):
        distance = ms*fs//1000
        v = y.copy()
        p = []
        for _ in range(13):
            i = int(v.argmax())
            p.append(i)
            v[i-distance:i+distance+1] = 0
        h = z[p]
        assert min(h)>0
        yield [i-m for i in p],int(np.log(h[:-1]/h[1:]).argmax())+1


def match(p,marks,fs):
    ranks = {}
    labels = []
    for k,i in enumerate(p,1):
        cand = sorted((abs(t-i),t,line,iso) for t,line,iso in marks if abs(t-i)<=fs//500)
        if not cand:
            labels.append('-')
        elif len(cand)>1 and cand[0][0]==cand[1][0]:
            labels.append('?')
        elif not cand[0][3]:
            labels.append('x')
        else:
            _,t,line,_ = cand[0]
            assert t not in ranks
            ranks[t] = k
            labels.append(str(line))
    return ranks,labels


def lookup(path,digest):
    with checked(path,digest).open() as f:
        return {(r['file'],r['second']):r for r in csv.DictReader(f)}


def collect(root,support,internal,external):
    inside = lookup(internal,'7c98d030ce48b33a3d196c2066d57ebac6ffb79e7ad11eb4d16e9ee6d0442045')
    outside = lookup(external,'71b3def074cd9fd8b2e960621822dc4250268e47a7e5644afa70c291bf5a7e9e')
    groups = defaultdict(list)
    for r in lookup(support,'9bf2dc033dfb5106ce22e87c1b251df3838993569dafc9c7456784ff53a3a655').values():
        groups[r['panel'],r['file']].append(r)
    for (panel,name),rows in groups.items():
        with audio(root,panel,name) as f:
            fs = f.samplerate
            assert fs==(60000 if panel=='S04' else 96000) and len(rows)==len(f)//fs
            cells = worksheet(root,panel,name,fs)
            sos = butter(4,(3000,20000),btype='bandpass',fs=fs,output='sos')
            for j,r in enumerate(rows):
                key = name,r['second']
                assert int(r['second'])==j and len(cells[j])==int(r['count'])
                lines = {t:i for t,i,ok in cells[j] if ok}
                header = dict(panel=panel,file=name,day=r['day'],second=j)
                ranks = {}
                base = dict(n=1,clipped=int(r['clipped']),clean=len(lines))
                roles = {}
                paired = key in inside and inside[key]['tie']=='0'
                held = paired and int(outside[key]['minimum'])>=2 and outside[key]['reverse']!=''
                for mode,ok in [('in',paired),('out',held)]:
                    base[mode+'_n'] = int(ok)
                    low = 'high' if mode=='out' and ok and outside[key]['reverse']=='1' else 'low'
                    for group in ('quiet','loud'):
                        role = mode+'_'+group
                        roles[role] = {t for t,i in lines.items() if ok and
                                       (i==int(inside[key][low+'_row']))==(group=='quiet')}
                        base[role] = len(roles[role])
                for method,(p,k) in zip(('wide','narrow'),peaks(f,sos,j),strict=True):
                    hits,labels = match(p,cells[j],fs)
                    if method=='wide':
                        assert k==int(r['k']) and p[:4]==list(map(int,r['peaks'].split()))
                        assert labels[:4]==r['lines'].split()
                    header[method+'_picks'] = ' '.join(map(str,p))
                    header[method+'_k'] = k
                    for depth,b in [('13',13),('4',4),('k',k)]:
                        tag = method+'_'+depth
                        selected = {t for t,z in hits.items() if z<=b}
                        ranks[tag] = selected
                        secondary = {idx+1 for idx,x in enumerate(p[:b]) if any(abs(x-y)<=fs//100 for y in p[:idx])}
                        counts = Counter(lines[t] for t in selected)
                        base.update({tag+'_slots':b,tag+'_hits':len(selected),
                                     tag+'_unmatched':b-len(selected),tag+'_close':len(secondary),
                                     tag+'_close_unmatched':len(secondary-set(hits.values())),
                                     tag+'_both':int(sum(z>=2 for z in counts.values())>=2)})
                        for role,ts in roles.items():
                            base[tag+'_'+role] = len(selected&ts)
                assert base['wide_4_both']==int(r['category']=='2+2')
                base['k_change'] = int(header['wide_k']!=header['narrow_k'])
                for depth in ['13','4','k']:
                    a,b = ranks['wide_'+depth],ranks['narrow_'+depth]
                    base['gain_'+depth] = len(b-a)
                    base['loss_'+depth] = len(a-b)
                yield dict(**header,**base)


def summary(rows):
    for panel in ['Remote','S04']:
        data = [r for r in rows if r['panel']==panel]
        subsets = [('all','',data)]
        for field in ['file','day']:
            for k in sorted({r[field] for r in data}):
                subsets.append((field,k,[r for r in data if r[field]==k]))
                if field=='day':
                    subsets.append(('drop_day',k,[r for r in data if r[field]!=k]))
        for scope,key,sub in subsets:
            fields = list(rows[0])[8:]
            yield dict(panel=panel,scope=scope,key=key,**{k:sum(r[k] for r in sub) for k in fields})


rows = list(collect(*map(Path,sys.argv[1:])))
assert len(rows)==7414
write('seconds',rows)
write('summary',list(summary(rows)))
