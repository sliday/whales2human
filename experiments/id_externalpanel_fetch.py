"""Bounded range extraction from Jankauskaite et al. 10.5281/zenodo.17282717."""
from hashlib import sha256
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import wave
import zlib


URL = "https://zenodo.org/api/records/17282717/files/Physeter_macrocephalus.zip/content"
# Deployment, timestamp, ZIP local offset, compressed bytes, uncompressed CRC32.
entries = [
    (9,"20240512_092600",337036204,1915462,3461714482),
    (10,"20240512_092600",353768038,5384565,584651996),
    (11,"20240512_095500",401319368,1917076,1048832493),
    (12,"20240512_095500",425861135,5038701,1306720290),
    (15,"20240613_125600",499621452,2498168,845812756),
    (16,"20240613_125600",534562861,8802382,2832681381),
]


def read_range(offset, size):
    end = offset+size-1
    with tempfile.TemporaryDirectory() as tmp:
        headers = Path(tmp)/"headers"
        raw = subprocess.check_output([
            "curl","--fail","--silent","--show-error","--retry","2",
            "--max-time","120","--range",f"{offset}-{end}",
            "--max-filesize",str(size),"--dump-header",str(headers),URL])
        lines = headers.read_text().lower().strip().split("\n\n")[-1].splitlines()
        assert lines[0].split()[1]=="206" and len(raw)==size
        assert f"content-range: bytes {offset}-{end}/656208638" in lines
        return raw


def check(path, n, crc):
    assert zlib.crc32(path.read_bytes())==crc
    fs = 48000 if n%2 else 192000
    with wave.open(str(path),"rb") as f:
        assert (f.getnchannels(),f.getsampwidth(),f.getframerate(),f.getnframes())==(1,2,fs,55*fs)
        assert f.getcomptype()=="NONE" and len(f.readframes(55*fs))==110*fs


def fetch(root):
    root.mkdir(exist_ok=True,parents=True)
    for n,stamp,offset,size,crc in entries:
        name = f"B_D{n:02}"
        filename = f"{name}_{stamp}.WAV"
        path = root/filename
        if not path.exists():
            raw = read_range(offset,size+512)
            magic,_,flags,method,_,_,checksum,packed,original,nlen,elen = struct.unpack_from("<4s5H3I2H",raw)
            assert magic==b"PK\x03\x04" and (flags,method,checksum,packed)==(0,8,crc,size)
            expected = f"Physeter_macrocephalus/3-complete-WAV/deployment-{name}/{filename}"
            assert raw[30:30+nlen].decode()==expected
            start = 30+nlen+elen
            assert start<=512 and original==(5280488 if n%2 else 21120488)
            block = zlib.decompress(raw[start:start+size],-15)
            assert len(block)==original and zlib.crc32(block)==crc
            path.write_bytes(block)
        check(path,n,crc)
        print(filename,sha256(path.read_bytes()).hexdigest(),flush=True)


if __name__=="__main__":
    fetch(Path(sys.argv[1]))
