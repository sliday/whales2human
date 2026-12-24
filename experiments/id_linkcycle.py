"""Blind link comparison. Project inputs onto timing, predicted IDs and mask flags."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def checked(p,h):
    if sha256(p.read_bytes()).hexdigest()!=h:
        raise ValueError(p)
    return p


def project(p,fields):
    with p.open() as f:
        for r in csv.DictReader(f):
            yield {k:r[k] for k in fields}


def main():
    F,R,M = map(Path,sys.argv[1:])
    forward = checked(HERE/'id-lagtag-windows.jsonl','972e061035e0fc9bd910ef6cd1e7d6546caa556be00b2ca6f50d79ed67a8a6d0')
    reverse = checked(R/'id-weakreverse-windows.jsonl','632bef9684a1e4065868fe932bb146c842edad2ed652b3c99d376363a2a6734d')
    links = {}
    for w in map(json.loads,forward.read_text().splitlines()):
        for a,b,*_ in w['seeds']:
            links[w['first'],w['block'],a] = a,b
    for w in map(json.loads,reverse.read_text().splitlines()):
        for b,a,*_ in w['links']:
            links[w['second'],w['block'],b] = a,b
    pred = {}
    for p in (checked(F/'id-weakangle-decisions.csv','7dfbdad42d642d31248e6de6113a4a3ba792813ca969614780d52fda875996bf'),
              checked(R/'id-weakreverse-decisions.csv','34f36146f4f9391e9168f6b06ec993a44415908dddee3fc6740c3482a9d6eb8c')):
        with p.open() as f:
            for r in csv.DictReader(f):
                if not r['seed']:
                    continue
                key = r['file'],r['sample'],int(r['kind']=='mask')
                if key in pred:
                    raise ValueError('ambiguous query')
                block = int(r['block']) if 'block' in r else int(r['sample'])//320000
                pred[key] = (block,*links[r['file'],block,int(r['seed'])],int(r['keep_winner']))
    calls = checked(M/'id-mutualerrors-calls.csv','ab239bb21b7c8d51ad1703d8210d429e1c81e00e3c0bccc6d7d8d18134cfa55e')
    frozen = {}
    for r in project(calls,'panel day direction file sample mask other event backmask status'.split()):
        if r['status']!='exact':
            continue
        a = r['file'],r['sample'],int(r['mask'])
        b = r['other'],r['event'],int(r['backmask'])
        if r['direction']=='R':
            a,b = b,a
        block,fa,fb,fw = pred[a]
        other,ra,rb,rw = pred[b]
        if block!=other:
            raise ValueError('block')
        frozen[a,b] = dict(panel=r['panel'],day=r['day'],block=block,
                           file384=a[0],sample384=a[1],mask384=a[2],
                           file705=b[0],sample705=b[1],mask705=b[2],
                           f384=fa,f705=fb,r384=ra,r705=rb,wave=fw*rw,agree=int((fa,fb)==(ra,rb)))
    if len(frozen)!=194:
        raise ValueError('scenario coverage')
    with (HERE/'id-linkcycle-blind.csv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=next(iter(frozen.values())),lineterminator='\n')
        writer.writeheader()
        writer.writerows(frozen.values())


if __name__=='__main__':
    main()
