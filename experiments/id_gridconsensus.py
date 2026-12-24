"""One-to-one worksheet evaluation after freezing sample choices."""
from collections import defaultdict
import csv
from pathlib import Path
import re
from statistics import mean
import sys
import xlrd

here = Path(__file__).parent.resolve()
sys.path.insert(0,str(here))
from id_gridconsensus_freeze import checked,manifest,write

march = {70:1,86:2,104:3,109:4,116:4,157:7,184:10,192:10,205:13,221:13,225:13,232:15}


def day(name):
    if name.startswith('sw'):
        return '2018-05-20' if name.startswith('sw140') else '2018-05-23'
    if name=='CETI22-027':
        return '2022-07-09'
    if name[-1].isdigit() and int(name[-3:]) in march:
        return f'2023-03-{march[int(name[-3:])]:02}'
    return re.sub('[a-z]$','',name)


def entries(path,remote,fs):
    sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
    lines = {}
    for i in range(0 if remote else 1,sheet.nrows):
        stamps = tuple(round(v*fs) for v in sheet.row_values(i)[0 if remote else 4:] if isinstance(v,(int,float)))
        lines.setdefault(stamps,i+1)
    return sorted((t,line,j) for stamps,line in lines.items() for j,t in enumerate(stamps,1))


def match(marks,picks,tol):
    ordered = sorted(picks)
    i,j = 0,0
    hits = set()
    while i<len(marks) and j<len(ordered):
        t = marks[i][0]
        if t<ordered[j]-tol:
            i += 1
        elif ordered[j]<t-tol:
            j += 1
        else:
            hits.add(marks[i])
            i += 1
            j += 1
    return hits


methods = ('original','shifted','agreement','height_original','height_shifted')


def counts(root):
    path = checked(here/'id-gridconsensus-frozen.csv','163554ba1af7656e3a59bc56840d43697b8d618bbe1c6b707ec2edc3e061d593')
    with path.open() as f:
        for r in csv.DictReader(f):
            stem,panel = r['file'],r['panel']
            fs,lo,hi,q = (int(r[k]) for k in ('fs','lo','hi','quota'))
            name, = [k for k in manifest if k.lower()==f'{panel}/{stem}.xls'.lower()]
            all_marks = entries(checked(root/name,manifest[name]),panel=='Remote',fs)
            marks = [m for m in all_marks if lo<=m[0]<hi]
            choices = {k:list(map(int,r[k].split())) for k in ('original','shifted')}
            choices['agreement'] = sorted(set(choices['original'])&set(choices['shifted']))
            for k in ('original','shifted'):
                choices['height_'+k] = choices[k][:q]
            assert all(len(choices[k])==q for k in methods[2:])
            hits = {}
            row = dict(panel=panel,file=stem,day=day(stem),seconds=(hi-lo)/fs,total=len(all_marks),
                       marks=len(marks),excluded=len(all_marks)-len(marks))
            for k in methods:
                assert len(set(choices[k]))==len(choices[k]) and all(lo<=t<hi for t in choices[k])
                hits[k] = match(marks,choices[k],fs//500)
                row[k+'_n'] = len(choices[k])
                row[k+'_hit'] = len(hits[k])
            for k in ('original','shifted'):
                row[k+'_net_loss'] = len(hits[k])-len(hits['agreement'])
                row[k+'_lost_marks'] = len(hits[k]-hits['agreement'])
                row[k+'_new_marks'] = len(hits['agreement']-hits[k])
            yield row


def summary(data):
    for panel in ('Remote','S04'):
        group = [r for r in data if r['panel']==panel]
        subsets = {'all':group}
        for d in sorted(set(r['day'] for r in group)):
            subsets['day_'+d] = [r for r in group if r['day']==d]
            subsets['drop_'+d] = [r for r in group if r['day']!=d]
        for tag,part in subsets.items():
            totals = {k:sum(r[k] for r in part) for k in ('seconds','total','marks','excluded')}
            for method in methods:
                n,h = method+'_n',method+'_hit'
                picks = sum(r[n] for r in part)
                hits = sum(r[h] for r in part)
                files = [r[h]/r[n] for r in part if r[n]]
                rates = [r[h]/r['marks'] for r in part if r['marks']]
                row = dict(panel=panel,subset=tag,method=method,files=len(part),**totals,
                           picks=picks,hits=hits,zero=len(part)-len(files),
                           fraction=hits/picks if picks else '',coverage=hits/totals['marks'] if totals['marks'] else '',
                           file_fraction=mean(files) if files else '',file_coverage=mean(rates) if rates else '')
                if tag=='all':
                    print(*row.values())
                yield row


if __name__=='__main__':
    data = list(counts(Path(sys.argv[1])))
    write('files',data)
    print('panel subset method files seconds total marks excluded picks hits zero fraction coverage file_fraction file_coverage')
    write('summary',list(summary(data)))
