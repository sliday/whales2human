"""Catalogue rows whose species list holds a sperm whale."""
import csv,hashlib,json,lzma,re,pathlib
SRC=pathlib.Path(__file__).resolve().parent.parent/'src'
SP=re.compile(r'^Physeter',re.I)
def rows():
    s=lzma.open(SRC/'cat.json.xz','rt').read(); d=json.JSONDecoder(); i=0
    while i<len(s):
        if s[i].isspace(): i+=1; continue
        r,i=d.raw_decode(s,i); yield r
def sperm(r): return any(SP.match(g.get('name') or '') for g in r['animal']['genus'])
def years():
    """Year of every cut from field OD of the archive's own catalogue, raw-source.csv, pinned by #1680. The JSON copy that rows() reads has lost the date where OD gives the year in two digits."""
    f=SRC/'raw-source.csv'; pin=next(l.split()[0] for l in open(pathlib.Path(__file__).resolve().parents[2]/'w01-watkins-gap/inputs.sha256') if 'raw-source.csv' in l)
    if hashlib.sha256(f.read_bytes()).hexdigest()!=pin: raise SystemExit('raw-source.csv differs from the pinned SHA-256')
    return {r['RN']:'19'+re.fullmatch(r'.*-(?:19)?(\d\d)',r['OD'].split()[0])[1] for r in csv.DictReader(open(f,newline='')) if 'Physeter' in r['GS']}
