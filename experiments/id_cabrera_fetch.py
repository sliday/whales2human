"""Optional partial download of T-1543 inputs from Zenodo record 20702261."""
from pathlib import Path
import hashlib
import re
import struct
import subprocess
import sys
import time
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import id_cabrera_data as data

BASE = 'https://zenodo.org/api/records/20702261/files/'


def get(name, size, *args):
    return subprocess.check_output(['curl', '-fsSL', '--retry', '2', '--retry-delay', '6',
                                    '--max-time', '90', '--max-filesize', str(size),
                                    *args, BASE+name+'/content'])


def save(path, blob, sha):
    if hashlib.sha256(blob).hexdigest() != sha:
        raise ValueError(f'Unexpected SHA-256 for {path}')
    with path.open('xb') as f:
        f.write(blob)


def fetch(root):
    folder = root/'Cabrera'
    folder.mkdir(exist_ok=True, parents=True)
    table = root/'cabrera-table.txt'
    if not table.exists():
        save(table, get('2_CESCAB-annotation-table.txt', 319408), data.TABLE_SHA256)
    pins = data.pins()
    for row in data.select(root):
        k = row['id']
        dest = folder/f'{k}.flac'
        if not dest.exists():
            lo, hi = (int(pins[k][field]) for field in ('start_byte', 'end_byte'))
            raw = get('3_CESCAB-clips-flac.zip', hi-lo+1, '--range', f'{lo}-{hi}')
            if len(raw) != hi-lo+1 or raw[:4] != b'PK\x03\x04' or raw[8:10] != b'\x08\x00':
                raise ValueError(f'Expected a deflated ZIP member for {k}')
            n, extra = struct.unpack_from('<HH', raw, 26)
            if not re.search(f'sel_0*{k}_', raw[30:30+n].decode()):
                raise ValueError(f'Unexpected member for {k}')
            block = zlib.decompressobj(-15)
            blob = block.decompress(raw[30+n+extra:], data.MEMBERS[k][0]+1)
            if not block.eof:
                raise ValueError(f'Incomplete member for {k}')
            save(dest, blob, pins[k]['sha256'])
            time.sleep(1.05)
        data.read(root, row)
        print(k, 'verified', flush=True)


if __name__ == '__main__':
    fetch(Path(sys.argv[1]))
