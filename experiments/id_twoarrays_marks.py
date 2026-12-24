"""Lossless compact timing export and replay for #1600. No recording samples."""
import csv
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parent


def convert(root,extra,export):
    panel = 'extra' if extra else 'main'
    folder = root/('twoarrays-extra' if extra else 'twoarrays')
    manifest = here/('id-twoarrays-extra.csv' if extra else 'id-twoarrays.csv')
    with manifest.open() as f:
        names = sorted({r[key] for r in csv.DictReader(f) for key in ('first','second')})
    table = here/f'id-twoarrays-{panel}-marks.tsv'
    columns = ['file','track','sample_deltas']
    if export:
        with table.open('w') as f:
            writer = csv.writer(f,delimiter='\t',lineterminator='\n')
            writer.writerow(columns)
            for name in names:
                with np.load(folder/(Path(name).stem+'.npz')) as z:
                    times,labels = z['times'],z['labels']
                idx = np.rint(times*16000).astype(int)
                assert np.array_equal(times,idx/16000)
                if not len(idx):
                    writer.writerow([name,'-','-'])
                for label in np.unique(labels):
                    group = idx[labels==label]
                    deltas = np.diff(group,prepend=0)
                    writer.writerow([name,label,','.join(map(str,deltas))])
    data = {}
    with table.open() as f:
        for row in csv.DictReader(f,delimiter='\t'):
            marks = data.setdefault(row['file'],[])
            if row['track']!='-':
                idx = np.cumsum([int(z) for z in row['sample_deltas'].split(',')])
                marks.extend((int(t),int(row['track'])) for t in idx)
    assert sorted(data)==names
    if not export:
        folder.mkdir(parents=True,exist_ok=False)
    for name,pairs in data.items():
        path = folder/(Path(name).stem+'.npz')
        ordered = sorted(pairs)
        t = np.array([a for a,b in ordered],dtype=float)/16000
        y = np.array([b for a,b in ordered],dtype=int)
        if export:
            with np.load(path) as z:
                assert np.array_equal(z['times'],t) and np.array_equal(z['labels'],y)
        else:
            np.savez(path,times=t,labels=y)
    print(panel,len(data),'files',sum(map(len,data.values())),'marks',sum(not x for x in data.values()),'empty')


if __name__=='__main__':
    assert sys.argv[1] in ('read','export')
    for extra in (False,True):
        convert(Path(sys.argv[2]),extra,sys.argv[1]=='export')
