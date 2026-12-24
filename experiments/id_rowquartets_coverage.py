"""Recompute #2290 ranks and audit coverage without grouping scores."""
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
    with (here/f'id-rowquartets-{key}.csv').open('w',newline='') as f:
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
    selected = []
    for _ in range(13):
        j = pos[np.argmax(z[pos])]
        selected.append(j)
        pos = pos[abs(pos-j)>fs//100]
    h = z[selected]
    assert min(h)>0
    return np.array(selected[:4])-m,int(np.log(h[:-1]/h[1:]).argmax())+1,int(abs(x[m:-m]).max()>=.999)


def label(p,marks,fs):
    d = sorted((abs(t-p),i,iso) for t,i,iso in marks)
    if not d or d[0][0]>fs//500:
        return '-'
    if len(d)>1 and d[0][0]==d[1][0]:
        return '?'
    return str(d[0][1]) if d[0][2] else 'x'


def support(root,path):
    groups = defaultdict(list)
    with checked(path,'f77abe232e44ea31fdb3d0d8d89d101852aa378ccbdd3c99b11ad18b3b67cdaa').open() as f:
        for r in csv.DictReader(f):
            groups[r['panel'],r['file']].append(r)
    for (panel,name),rows in groups.items():
        with audio(root,panel,name) as f:
            fs = f.samplerate
            assert fs==(60000 if panel=='S04' else 96000) and len(rows)==len(f)//fs
            cells = worksheet(root,panel,name,fs)
            sos = butter(4,(3000,20000),btype='bandpass',fs=fs,output='sos')
            for j,r in enumerate(rows):
                p,k,flag = peaks(f,sos,j)
                assert int(r['second'])==j and k==int(r['k']) and len(cells[j])==int(r['count'])
                ids = [label(v,cells[j],fs) for v in p]
                if all(v.isdigit() for v in ids):
                    counts = tuple(sorted(Counter(ids).values(),reverse=True))
                    cat = {(4,):'4+0',(3,1):'3+1',(2,2):'2+2'}.get(counts,'other')
                else:
                    cat = 'incomplete'
                yield dict(panel=panel,file=name,day=r['day'],second=j,count=r['count'],k=k,clipped=flag,
                           peaks=' '.join(map(str,p)),lines=' '.join(ids),category=cat)


if __name__=='__main__':
    data = list(support(*map(Path,sys.argv[1:])))
    assert len(data)==7414
    write('support',data)
    for panel in ['Remote','S04']:
        sub = [r for r in data if r['panel']==panel]
        dates = sorted({r['day'] for r in sub})
        print(panel,len(sub),len(dates),Counter(r['category'] for r in sub))
        print('common',[(d,sum(r['day']==d and r['category']=='2+2' for r in sub))
                        for d in dates if {'4+0','3+1','2+2'}<={r['category'] for r in sub if r['day']==d}])
