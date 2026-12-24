"""Low-frequency sound of the files in which whales were followed: power in six bands every 1,024 samples (0.105 s), hydrophone at 200 m.

    python3 noise.py SITE OUT [--jobs 4]       SITE as in whales-SITE.csv. Every file is fetched, read and deleted"""
import argparse, csv, os, sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.fft import rfft

HERE = Path(__file__).resolve().parent
FOLDER = {"canyon2018": "2018/boem_ngomexpam_shru_2018_canyon", "rest2018": "2018/boem_ngomexpam_shru_2018_canyon", "canyon2019": "2019/boem_ngomexpam_shru_2019_canyon", "slope2019": "2019/boem_ngomexpam_shru_2019_slope"}
URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/shru_"
N, EDGES = 1024, (20, 60, 120, 300, 600, 1000, 1800)      # samples in a frame, Hz


def one(a):
    site, name, out = a
    if (out / f"{name}.npz").exists():
        return name, "there"
    tmp = out / f"{name}.part"
    try:
        for _ in range(4):
            if os.system(f"curl -sSf --retry 3 -m 900 -o '{tmp}' '{URL}{FOLDER[site]}/audio/SHRU_{name}.flac'") == 0:
                break
        w = np.hanning(N).astype(np.float32)
        P = []
        with sf.SoundFile(str(tmp)) as f:
            fs = f.samplerate
            q = np.fft.rfftfreq(N, 1 / fs)
            M = np.array([(q >= lo) & (q < hi) for lo, hi in zip(EDGES, EDGES[1:])], np.float32)
            total = f.frames // N
        for k in range(0, total, 512):                    # a broken frame costs its minute, no more
            n = min(512, total - k)
            try:
                with sf.SoundFile(str(tmp)) as f:
                    f.seek(k * N)
                    x = f.read(n * N, dtype="float32", always_2d=True)[:, 1]
                x = x.reshape(n, N)
                P.append((abs(rfft((x - x.mean(1, keepdims=True)) * w, axis=1)) ** 2) @ M.T)
            except (sf.LibsndfileError, ValueError):
                P.append(np.full((n, len(M)), np.nan, np.float32))
        P = 10 * np.log10(np.concatenate(P) + 1e-20)
        np.savez_compressed(out / f"{name}.tmp.npz", p=P.astype(np.float16), step=N / fs)
        os.rename(out / f"{name}.tmp.npz", out / f"{name}.npz")
        return name, len(P)
    except Exception as e:
        return name, repr(e)[:200]
    finally:
        tmp.unlink(missing_ok=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("site"), p.add_argument("out"), p.add_argument("--jobs", type=int, default=4), p.add_argument("--tables", default=str(HERE))
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    F = sorted({r["file"] for r in csv.DictReader(open(f"{a.tables}/whales-{a.site}.csv"))})
    with Pool(a.jobs) as pool:
        for k, r in enumerate(pool.imap_unordered(one, [(a.site, f, out) for f in F])):
            print(k + 1, len(F), *r, flush=True)
