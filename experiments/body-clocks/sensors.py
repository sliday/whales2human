"""Source parsing and pre-onset body measurements for the two-clock study."""
from collections import defaultdict
from decimal import Decimal
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import csv
import numpy as np
from scipy.io import loadmat

EXP = Path(__file__).resolve().parents[1]
META = EXP/'galapagos-ocean/extensions/dominica'
LAB = EXP/'behaviour-labels'
US = 1_000_000
SEEN = '2015-03-02'
PAIRS = [('119a','119b',1870161000),('061b','061c',3833840000),
         ('078a','078c',2466838000),('090a','090b',1449715000),
         ('091a','091b',2000202000),('133a','133b',109238000)]
FILES = {
    'bouts':'faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7',
    'retagged.csv':'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'sperm-whale-dialogues.csv':'1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
    'dates':'17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304',
    'credit':'dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda',
    'wear':'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee',
    'manifest':'81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f'
}


def verify(f, digest):
    if sha256(f.read_bytes()).hexdigest()!=digest:
        raise ValueError(f.name)


def read(path, key=None):
    verify(path, FILES[key or path.name])
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def inputs(root):
    dates = {r['tag'][-4:]:r['date'] for r in read(META/'deployments.csv','dates')}
    credit = read(META/'retag_context.csv','credit')
    secs = [(Decimal(r['TsTo']),r['REC'][6:9]) for r in read(root/'sperm-whale-dialogues.csv')
            if r['REC'].startswith('sw061b')]
    rows,blocks = {},defaultdict(list)
    for i,(r,c) in enumerate(zip(read(root/'retagged.csv'),credit,strict=True),2):
        tag = r['Tag'][-4:]
        rec = r['REC']
        t = Decimal(r['TsTo'])
        if rec=='sw061b00':
            part, = {v for u,v in secs if abs(t-u)<=Decimal('.0001')}
            rec += '/'+part
        assert int(c['row'])==i and c['tag']==r['Tag']
        own = r['Whale']=='1' and r['Focal']=='1.0' and c['dual_credit']=='0'
        n = int(r['nClicks'])
        gaps = [Decimal(r['ICI'+str(j)] or 0) for j in range(1,n)] if 3<=n<=41 else []
        rows[i] = dict(i=i,t=round(t*US),tag=tag,rec=rec,day=dates[tag],
                       role=int(r['Whale']),own=own,other=r['Focal']=='0.0',gaps=gaps)
        blocks[tag,rec].append(rows[i])
    return rows,{k:sorted(v,key=lambda r:(r['t'],r['i'])) for k,v in sorted(blocks.items())}


@lru_cache(None)
def basis(hz):
    t = np.arange(round(20*hz))/hz
    line = np.linalg.qr(np.column_stack([np.ones(len(t)),t]))[0]
    f = np.arange(125,351,5)/1000
    arg = 2*np.pi*f[:,None]*t
    s = np.stack((np.sin(arg),np.cos(arg)),axis=2)
    s -= line@(line.T@s)
    waves = np.linalg.qr(s)[0]
    return f,line,waves


def oscillations(x,hz):
    f,line,waves = basis(hz)
    residual = x-line@(line.T@x)
    energy = (residual**2).sum(axis=0)
    proj = (waves.transpose(0,2,1)@residual)**2
    ss = proj.sum(axis=1)
    result = {}
    for key, sl in [('a',slice(0,3)),('m',slice(3,6)),('pitch',slice(6,7))]:
        den = float(energy[sl].sum())
        scores = ss[:,sl].sum(axis=1)/den if den else np.zeros(len(f))
        j = int(scores.argmax())
        result[key] = dict(mhz=int(round(1000*f[j])),fraction=float(scores[j]),
                           rms=(den/len(x))**.5)
    a = result['a']
    result['good'] = a['fraction']>=.30 and a['rms']>=.02
    for name in ('m','pitch'):
        v = result[name]
        result[name+'_ok'] = result['good'] and v['fraction']>=.20 and abs(v['mhz']-a['mhz'])<=30
    return result


class Motion:
    def __init__(self,root):
        self.root = root
        self.bounds = {r['tag'][-4:]:(int(r['on_whale_s']),int(r['off_whale_s']))
                       for r in read(LAB/'deployments.csv','wear')}
        manifest = LAB/'inputs.sha256'
        verify(manifest,FILES['manifest'])
        self.files = {f[5:9]:(f,h) for h,f in map(str.split,manifest.read_text().splitlines())}

    @lru_cache(4)
    def load(self,tag):
        name,digest = self.files[tag]
        path = self.root/name
        verify(path,digest)
        mat = loadmat(path,variable_names=['p','A','M','pitch','fs'])
        hz = float(mat['fs'].item())
        x = np.column_stack([mat[k] for k in ('A','M','pitch','p')])
        assert hz in (10,12.5) and x.shape[1]==8
        return hz,x

    @lru_cache(None)
    def sample(self,tag,t):
        on,off = self.bounds[tag]
        if t-20*US<on*US or t>=off*US:
            return None
        if tag=='078c' and t>=16316*US or tag=='091a' and t-20*US<6432*US<=t:
            return None
        hz,x = self.load(tag)
        end = -(-(t*int(2*hz))//(2*US))
        segment = x[end-round(20*hz):end]
        if len(segment)!=round(20*hz) or not np.isfinite(segment).all():
            return None
        res = oscillations(segment[:,:7],hz)
        p = segment[:,-1]
        m,start = round(hz),len(p)-round(11*hz)
        res['depth'] = float(np.median(p[-m:]))
        res['speed'] = (res['depth']-float(np.median(p[start:start+m])))/10
        res['dir'] = 'down' if res['speed']>=.5 else 'up' if res['speed']<=-.5 else 'level'
        return res
