"""Small explicit source inventory. Only --fetch writes, only outside the Git tree."""
import argparse, csv, hashlib, tempfile, urllib.request, os, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
S19 = 'S19A/retag.csv'
S01 = 'S01/sperm-whale-dialogues.csv'
S06 = 'S06/sw15_061bprh10.mat'
BASE = {
    S19: ('17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
          'https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv'),
    S01: ('1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
          'https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv'),
    S06: ('3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861',
          'https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/85d44da1-2cd0-4687-88bf-d35bede7abf4/file_downloaded'),
}
REV = 'a2e5d6dd02fc60343e1288c33314e14e8b7aa5be'
CLIPS = tuple(range(1392, 1397)) + tuple(range(1408, 1416))

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for buf in iter(lambda: stream.read(1 << 20), b''):
            h.update(buf)
    return h.hexdigest()

def wav_meta(c):
    pins = dict((rel, h) for h, rel in (l.split() for l in
                (ROOT/'experiments/wearer-physics-archives.sha256').read_text().splitlines()))
    rel = f'S07/{c}.wav'
    return rel, (pins[rel], f'https://huggingface.co/datasets/orrp/DSWP/resolve/{REV}/{c}.wav')

def mapping(table):
    """Catalogue bookkeeping only; replay.py independently matches cue clips by acoustics."""
    assert digest(table) == BASE[S19][0]
    with table.open(newline='') as f:
        source = list(csv.DictReader(f))[:218]
    assert {r['Tag'] for r in source} == {'sw061b'}
    order = list(dict.fromkeys(r['REC'] for r in source))
    rows = sorted(enumerate(source),
                  key=lambda s:(order.index(s[1]['REC']), int(s[1]['Whale']), s[0]))
    return dict(zip([c for c in range(1204, 1423) if c != 1390], [r for _, r in rows]))

def inventory(data, all_starts=False):
    files = dict(BASE)
    ids = set(CLIPS)
    if all_starts:
        ids.update(c for c,r in mapping(data/S19).items() if r['Focal']=='1.0')
    files.update(dict(wav_meta(c) for c in sorted(ids)))
    return files

def retrieve(data, entries, fetch=False):
    if fetch and (data.resolve() == ROOT or ROOT in data.resolve().parents):
        raise ValueError('Choose an input directory outside the repository.')
    for rel, (pin, url) in entries.items():
        outfile = data/rel
        if outfile.is_file():
            if digest(outfile) != pin:
                raise ValueError(f'{rel} differs from the pinned source; not overwritten')
            continue
        if not fetch:
            raise FileNotFoundError(f'{outfile}: obtain the pinned source first')
        outfile.parent.mkdir(exist_ok=True, parents=True)
        # A corrupt or interrupted download never becomes a verified input.
        for attempt in range(3):
            tmp = None
            try:
                with tempfile.NamedTemporaryFile(dir=outfile.parent, delete=False) as stream:
                    tmp = Path(stream.name)
                    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent':
                        'whales2human source replay/1.0'}), timeout=45) as response:
                        while (buf := response.read(1 << 20)):
                            stream.write(buf)
                if digest(tmp) != pin: raise ValueError('wrong downloaded SHA-256: '+rel)
                os.replace(tmp,outfile);break
            except OSError:
                if attempt==2: raise
                time.sleep(attempt+1)
            finally:
                if tmp is not None and tmp.exists(): tmp.unlink()
    return len(entries)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('data',type=Path);ap.add_argument('--fetch',action='store_true')
    ap.add_argument('--all-starts',action='store_true');args=ap.parse_args()
    retrieve(args.data, BASE, args.fetch)
    print('Pinned files verified:',retrieve(args.data, inventory(args.data,args.all_starts),args.fetch))
