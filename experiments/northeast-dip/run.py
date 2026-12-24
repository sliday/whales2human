"""Scan one deployment locally. The sensor file can be a path or stdin."""
import hashlib
import io
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import angles


# S1850K hashes from experiments/orca-side/inputs.sha256. Last pin from S06.
PINS = {
    "oo09_237cprh50.mat": "7c63f1337a576cce899e9a11e3e509f90973c1326dab88b12a8067c1c8aa726b",
    "oo09_245bprh50.mat": "87e467d0470884bd7dcad2fe7792d61903cb6552cae31d1fae86d1c648671540",
    "oo10_261aprh50.mat": "54dc083f954d120c61402cd1ca25688049a91561ed0d03d14f92332a9f61a51d",
    "oo10_265aprh50.mat": "456671515a8b7a1694812cb87174c2a5782eca06b6104010a4c91ee363db6b3f",
    "oo11_224bprh50.mat": "16230ccc5e1ef7d5cc24bca228587b7d797e937b32d5ba09e6c441bcf0cedc47",
    "oo11_244bprh50.mat": "29c7347c940579f51babcd3d78949a14424e50f54dd0b44c5d9e8b11357c59c1",
    "oo11_248aprh50.mat": "ad95efa79b2efc09417c63228b6bde1eee693f083374be64249c7e4806d0feec",
    "oo14_264mprh50.mat": "53d5c47a11d0dc7a750c381092feb5e4f368d6f3036f72ba289ff03c411d5ff1",
    "sw16_134aprh13.mat": "c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6",
}
LAGS = (0, -1, 1, -5, 5)


def deviation(a, m, lag):
    u, v = a[5:len(a)-5], m[5+lag:len(m)-5+lag]
    u = u / np.linalg.norm(u, axis=1)[:, None]
    v = v / np.linalg.norm(v, axis=1)[:, None]
    dip = np.degrees(np.arcsin(np.clip((u*v).sum(axis=1), -1, 1)))
    return np.median(abs(dip-np.median(dip)))


def scan(name, buf):
    if hashlib.sha256(buf).hexdigest() != PINS[name]:
        raise ValueError("Check source digest for "+name)
    data = loadmat(io.BytesIO(buf), variable_names=["A", "M", "p", "fs"], squeeze_me=True)
    adjacent = name.startswith("sw")
    if data["fs"] != (12.5 if adjacent else 50):
        raise ValueError("Unexpected sample rate")
    stride = 1 if adjacent else 5
    rate = data["fs"]/stride
    stop = 13164 if adjacent else len(data["p"])/data["fs"]-30
    a, m, p = [data[k][::stride] for k in ("A", "M", "p")]
    if a.shape != m.shape or a.shape != (len(p), 3):
        raise ValueError("Sensor dimensions")
    step = int(60*rate)
    valid, losses, verified = 0, [], []
    for i in range(0, len(p)-step+1, step):
        if i/rate < 30 or (i+step-1)/rate >= stop:
            continue
        u, v, z = [x[i:i+step] for x in (a, m, p)]
        if not np.isfinite(z).all() or not all(
                np.isfinite(x).all() and np.min(np.linalg.norm(x, axis=1)) > 0 for x in (u, v)):
            continue
        valid += 1
        if z.min() < (100 if adjacent else 5):
            continue
        row = [deviation(u, v, k) for k in LAGS]
        trial = [angles(u, v, k) for k in LAGS]
        np.testing.assert_allclose(row, trial, atol=1e-8, rtol=0)
        losses.append((float(z.min()), row))
        verified.append(trial)
    print(name, "complete", len(p)//step, "valid", valid, "checks", len(verified)*5)
    for depth in ([100] if adjacent else [100, 5]):
        accepted = [x for z, x in losses if z >= depth]
        if len(accepted) < (10 if depth == 100 else 1):
            print(name, depth, len(accepted), "abstain")
            continue
        scores = np.median(accepted, axis=0)
        wins = [int(scores[0] < min(scores[i:i+2])) for i in (1, 3)]
        print(name, depth, len(accepted), *(f"{x:.8f}" for x in scores), *wins)


if __name__ == "__main__":
    source, file = sys.argv[1:]
    scan(source, sys.stdin.buffer.read() if file == "-" else Path(file).read_bytes())
