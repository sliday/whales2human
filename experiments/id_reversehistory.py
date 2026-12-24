"""Chronological score-only calibration across both BLE panels."""
from pathlib import Path
import csv
from hashlib import sha256
from statistics import median
import sys

HERE = Path(__file__).resolve().parent


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def inputs(folder,table):
    transfer = read(folder/'id-weakrecover-calls.csv','b4f18eef5a038a332b36cce3156164405de5cbe66f97595d4bf2601699707dff')
    interior = read(folder/'id-weakmask-calls.csv','dc66b0458a9ad34c65296d49b572f278ec2009b6f636f9fa0feb3ab81709032f')
    reverse = read(table,'34f36146f4f9391e9168f6b06ec993a44415908dddee3fc6740c3482a9d6eb8c')
    scores = {'forward':[(r['day'],float(r['winner'])) for r in transfer+interior if r['call']!=''],
              'reverse':[(r['day'],float(r['winner'])) for r in reverse if r['kind']!='mask' and r['called']=='1']}
    if list(map(len,scores.values()))!=[322,422]:
        raise ValueError('timing counts')
    return scores,reverse


def freeze(scores):
    days = sorted({d for pairs in scores.values() for d,_ in pairs})
    for day in days:
        for direction,pairs in scores.items():
            previous = sorted({d for d,_ in pairs if d<day})
            for omit in ['none']+previous:
                history = [v for d,v in pairs if d<day and d!=omit]
                yield dict(day=day,direction=direction,omit=omit,current=sum(d==day for d,_ in pairs),
                           days=len(previous)-int(omit!='none'),calls=len(history),
                           cutoff=median(history) if history else '')


if __name__=='__main__':
    scores,_ = inputs(*map(Path,sys.argv[1:]))
    cuts = list(freeze(scores))
    with (HERE/'id-reversehistory-cuts.csv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=cuts[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(cuts)
