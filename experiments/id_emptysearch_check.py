"""Independently verify interval choice and recover the peaks by iterative masking."""
import csv
from collections import defaultdict
from pathlib import Path
import sys
import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt
import soundfile as sf
import xlrd

here = Path(__file__).parent.resolve()
sys.path.insert(0,str(here))
from id_emptysearch_support import source, read

root,table = map(Path,sys.argv[1:])
files = defaultdict(list)
for r in read(table):
    if r['stage']=='reference':
        files[r['panel'],r['file']].append(r)
with (here/'id-emptysearch-decisions.csv').open() as f:
    decisions = {(r['panel'],r['file'],r['start']):r for r in csv.DictReader(f)}

checked = 0
for (panel,stem),rows in files.items():
    remote = panel=='Remote'
    sheet = xlrd.open_workbook(str(source(root,panel,stem,'xls'))).sheet_by_index(0)
    with sf.SoundFile(source(root,panel,stem,'wav' if remote else 'flac')) as audio:
        fs = audio.samplerate
        ms = fs//1000
        grid = 50*ms
        stamps = set()
        for i in range(sheet.nrows):
            if not remote and i==0:
                continue
            for j in range(0 if remote else 4,sheet.ncols):
                value = sheet.cell_value(i,j)
                if isinstance(value,(int,float)):
                    stamps.add(round(fs*value))
        originals = []
        for r in rows:
            p = list(map(int,r['positions'].split()))
            start = min(p)-min(p)%grid-45*ms
            stop = max(p)+(-max(p))%grid+45*ms+1
            originals.append((start,stop,r['start']))
        forbidden = [(a,b) for a,b,_ in originals]+[(s,s+1) for s in stamps]
        accepted = []
        for start,stop,j in sorted(originals,key=lambda t:(t[1],t[0],int(t[2]))):
            key = panel,stem,j
            if any(start<b and stop>a for a,b in accepted):
                assert key not in decisions
                continue
            accepted.append((start,stop))
            record = decisions[key]
            assert start==int(record['lo']) and stop==int(record['hi'])+1
            starts = np.arange(start%grid,len(audio)-(stop-start)+1,grid)
            available = np.ones(len(starts),bool)
            for a,b in forbidden:
                left = np.searchsorted(starts,a-(stop-start),side='right')
                right = np.searchsorted(starts,b)
                available[left:right] = False
            lo = int(min(starts[available],key=lambda t:abs(t-start)))
            end = lo+stop-start
            assert lo==int(record['control_lo']) and end==int(record['control_hi'])+1
            forbidden.append((lo,end))
            audio.seek(lo)
            samples = audio.read(end-lo,always_2d=True)[:,0]
            filt = butter(4,(3000,20000),btype='bandpass',fs=fs,output='sos')
            z = abs(sosfiltfilt(filt,samples))
            peaks = find_peaks(z)[0]
            keep = np.zeros(len(z),bool)
            keep[peaks] = True
            keep[:20*ms] = keep[-20*ms:] = False
            selected = []
            for _ in range(7):
                if not keep.any():
                    break
                idx = np.argmax(np.where(keep,z,-np.inf))
                selected.append(lo+idx)
                keep[idx-10*ms:idx+10*ms+1] = False
            assert sorted(selected)==list(map(int,record['control_positions'].split()))
            checked += 1
assert checked==len(decisions)==534
print('Verified all 534 control contexts and peak sets.')
