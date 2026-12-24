"""Retrieve the pinned Norway and Dominica inputs for study 19.

Usage: python download19.py [directory]. About 840 MB. Existing files are
validated and never silently replaced. See inputs19.csv for every URL and hash.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen
import csv
import hashlib
import shutil
import sys
import time


def verify(path, row):
    with path.open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    if digest != row['sha256'] or path.stat().st_size != int(row['bytes']):
        raise ValueError(f"{row['filename']} differs from the pinned input")


def fetch(row):
    dst = folder / row['filename']
    if dst.exists():
        verify(dst, row)
        return dst.name
    for attempt in range(3):
        temp = None
        try:
            with NamedTemporaryFile(dir=folder, delete=False) as out:
                temp = Path(out.name)
                with urlopen(row['url'], timeout=120) as stream:
                    shutil.copyfileobj(stream, out)
            verify(temp, row)
            temp.rename(dst)
            return dst.name
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2**attempt)
        finally:
            if temp is not None:
                temp.unlink(missing_ok=True)


if __name__ == '__main__':
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('data')
    folder.mkdir(parents=True, exist_ok=True)
    with Path(__file__).with_name('inputs19.csv').open(encoding='utf-8') as f:
        with ThreadPoolExecutor(max_workers=3) as pool:
            for name in pool.map(fetch, csv.DictReader(f)):
                print('verified', name, flush=True)
