"""Click tables of whole deployments: every file is fetched, read minute by minute and deleted.

    python3 scan.py 2018 canyon OUT [--jobs 4]"""
import argparse, json, os, sys, urllib.parse, urllib.request
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import vla

BUCKET = "noaa-passive-bioacoustic"


def listing(year, site):
    p, out, token = f"boem/audio/boem_ngomexpam/shru_{year}/boem_ngomexpam_shru_{year}_{site}/audio/", [], ""
    while True:
        d = json.load(urllib.request.urlopen(f"https://storage.googleapis.com/storage/v1/b/{BUCKET}/o?maxResults=1000&fields=nextPageToken,items(name,size,md5Hash)&prefix={urllib.parse.quote(p)}&pageToken={token}", timeout=60))
        out += [(i["name"], int(i["size"]), i["md5Hash"]) for i in d["items"]]
        token = d.get("nextPageToken", "")
        if not token:
            return out


def one(a):
    name, out = a
    stem = Path(name).stem
    if (out / f"{stem}.npz").exists():
        return stem, "there"
    tmp = out / f"{stem}.part"
    try:
        for k in range(4):
            if os.system(f"curl -sSf --retry 3 -m 900 -o '{tmp}' 'https://storage.googleapis.com/{BUCKET}/{name}'") == 0:
                break
        with vla.sf.SoundFile(str(tmp)) as f:
            seconds, fs, ch = int(f.frames / f.samplerate), f.samplerate, f.channels
        D, N = [], []
        for t in range(0, seconds, 60):
            n = min(60, seconds - t)
            if n < 5:
                break
            d, noise = vla.clicks(vla.read(str(tmp), t, n))
            d[:, 0] += t
            D.append(d)
            N.append(noise)
        d = np.concatenate(D)
        np.savez_compressed(out / f"{stem}.tmp.npz", d=d.astype(np.float32), t=d[:, 0], noise=np.concatenate(N).astype(np.float32), seconds=seconds, fs=fs)
        os.rename(out / f"{stem}.tmp.npz", out / f"{stem}.npz")
        return stem, len(d)
    except Exception as e:
        return stem, repr(e)[:200]
    finally:
        if tmp.exists():
            tmp.unlink()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("year"); p.add_argument("site"); p.add_argument("out"); p.add_argument("--jobs", type=int, default=4)
    a = p.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    L = listing(a.year, a.site)
    json.dump(L, open(out / "files.json", "w"))
    order = np.random.default_rng(0).permutation(len(L))                       # so that a part of the deployment is a fair sample of it
    with Pool(a.jobs) as pool:
        for k, r in enumerate(pool.imap_unordered(one, [(L[i][0], out) for i in order])):
            print(k, *r, flush=True)
