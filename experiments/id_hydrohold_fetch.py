"""One bounded range per complete held-out WAV member."""
from hashlib import sha256
import csv
from pathlib import Path
import runpy
import struct
import subprocess
import sys
import tempfile
import zlib


here = Path(__file__).resolve().parent
reader = Path(sys.argv[1])/"id_externalpanel_fetch.py"
assert sha256(reader.read_bytes()).hexdigest()=="eef0135fb0ea84771d42acd1cc0ad0f4f44fb036a412aa58057f9cd83f98f8c8"
module = runpy.run_path(str(reader))
root = Path(sys.argv[2])
root.mkdir(parents=True,exist_ok=True)
with (here/"id-hydrohold-manifest.csv").open() as f:
    rows = [r for r in csv.DictReader(f) if int(r["selected"])]
assert len(rows)==12 and sum(int(r["packed"])+512 for r in rows)==53206324


def download(row, name):
    offset = int(row["offset"])
    size = int(row["packed"])+512
    end = offset+size-1
    with tempfile.TemporaryDirectory() as tmp:
        headers = Path(tmp)/"headers"
        raw = subprocess.check_output(["curl","--fail","--silent","--show-error",
            "--max-time","150","--range",f"{offset}-{end}","--max-filesize",str(size),
            "--dump-header",str(headers),module["URL"]])
        lines = headers.read_text().lower().strip().split("\n\n")[-1].splitlines()
        assert lines[0].split()[1]=="206" and len(raw)==size
        assert f"content-range: bytes {offset}-{end}/656208638" in lines
    magic,_,flags,method,_,_,crc,packed,original,nlen,elen = struct.unpack_from("<4s5H3I2H",raw)
    assert magic==b"PK\x03\x04" and (flags,method)==(0,8)
    assert (crc,packed,original)==tuple(int(row[k]) for k in ("crc32","packed","size"))
    expected = f"Physeter_macrocephalus/3-complete-WAV/deployment-{name[:5]}/{name}"
    assert raw[30:30+nlen].decode()==expected
    start = 30+nlen+elen
    assert start<=512
    block = zlib.decompress(raw[start:start+packed],-15)
    assert len(block)==original and zlib.crc32(block)==crc
    return block


for row in rows:
    filename = f"B_D{row['device']}_{row['stamp']}.WAV"
    path = root/filename
    if not path.exists():
        path.write_bytes(download(row,filename))
    module["check"](path,int(row["device"]),int(row["crc32"]))
    print(filename,sha256(path.read_bytes()).hexdigest(),flush=True)
