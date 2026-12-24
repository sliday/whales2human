"""Find nonoverlapping same-file unmarked controls before opening audio samples."""
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from hashlib import file_digest
from pathlib import Path
import sys
import soundfile as sf
import xlrd

here = Path(__file__).parent.resolve()
manifest = {}
for key in ('inputs','paired-opening','may-audio'):
    for line in (here/(key+'.sha256')).read_text().splitlines():
        if line.strip():
            digest,name = line.split(maxsplit=1)
            manifest[name] = digest


def checked(path,digest):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError(path)
    return path


def source(root,panel,stem,ext):
    rel, = [name for name in manifest if name.lower()==f'{panel}/{stem}.{ext}'.lower()]
    return checked(root/rel,manifest[rel])


def read(path):
    with checked(path,'b63ee674571997588fbf9d2d5f68fcc74bbe60e3ddc31ae477d6974f2d2b4e24').open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-emptysearch-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def support(root,table):
    files = defaultdict(list)
    for r in read(table):
        if r['stage']=='reference':
            files[r['panel'],r['file']].append(r)
    for (panel,stem),rows in sorted(files.items()):
        remote = panel=='Remote'
        h = sf.info(source(root,panel,stem,'wav' if remote else 'flac'))
        rate = h.samplerate
        assert rate==(96000 if remote else 60000)
        sheet = xlrd.open_workbook(str(source(root,panel,stem,'xls'))).sheet_by_index(0)
        times = sorted(round(v*rate) for i in range(0 if remote else 1,sheet.nrows)
                       for v in sheet.row_values(i)[0 if remote else 4:] if isinstance(v,(int,float)))
        grid,pad = rate//20,45*(rate//1000)
        windows = []
        for r in rows:
            t = list(map(int,r['positions'].split()))
            assert set(t)<=set(times)
            lo,hi = t[0]//grid*grid-pad,-(-t[-1]//grid)*grid+pad
            assert 0<=lo<=hi<h.frames
            windows.append((hi,lo,int(r['start']),r['day']))
        occupied = [(lo,hi) for hi,lo,_,_ in windows]
        last = -1
        for hi,lo,start,day in sorted(windows):
            row = dict(panel=panel,file=stem,day=day,start=start,lo=lo,hi=hi,
                       control_lo='',control_hi='',reason='source_overlap')
            if lo>last:
                last = hi
                row['reason'] = 'no_fit'
                for shift in sorted(range(-(lo//grid),(h.frames-1-hi)//grid+1),key=lambda x:(abs(x),x)):
                    a,b = lo+shift*grid,hi+shift*grid
                    i = bisect_left(times,a)
                    if i<len(times) and times[i]<=b:
                        continue
                    if any(a<=right and b>=left for left,right in occupied):
                        continue
                    row.update(control_lo=a,control_hi=b,reason='paired')
                    occupied.append((a,b))
                    break
            yield row


if __name__=='__main__':
    data = list(support(*map(Path,sys.argv[1:])))
    write('support',data)
    for panel in ('Remote','S04'):
        subset = [r for r in data if r['panel']==panel]
        print(panel,'total',len(subset),'files',len(set(r['file'] for r in subset)))
        print(sorted(Counter(r['reason'] for r in subset).items()))
        pairs = [r for r in subset if r['reason']=='paired']
        print('paired files',len(set(r['file'] for r in pairs)),'day groups',len(set(r['day'] for r in pairs)))
        print(sorted(Counter(r['day'] for r in pairs).items()))
