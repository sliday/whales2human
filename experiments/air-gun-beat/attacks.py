"""Attacks on the test, through the whole comparison, on made-up recordings only.

  python3 attacks.py 700 'nothing' 'own rhythm' 'rise 0.46 dB' 'rise 1.5 dB' '20 ms' '50 ms' 'pause 25%'

The level of the click band is made directly, without sound, so a case takes about half a minute.
"""

import concurrent.futures
import pathlib
import sys
import tempfile
import zlib

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import air_gun_beat as a

SIZE = 262144
STEP = 64.32 / SIZE
T = (np.arange(SIZE) + 0.5) * STEP
RISE = {"rise 0.46 dB": 0.46, "rise 1.5 dB": 1.5}  # the click band is louder for 1.5 s after each shot
DELAY = {"50 ms": 0.05, "20 ms": 0.02}
PAUSE = {"pause 10%": 0.1, "pause 25%": 0.25}


def recording(job):
    """A scan record: a whale that may react, a whale without shots, or shots without a whale (a stage)."""
    kind, seed, case, folder = job
    rng = np.random.default_rng([11, seed, zlib.crc32((kind + case).encode())])
    guns, period = a.made_shots(rng)
    r = {"station": f"stn{13 + 2 * (seed % 4)}", "day": f"d{seed // 6:03d}", "file": f"{kind}-{seed}.flac", "clear": 0.2 if kind == "calm" else 0.85}
    r.update(least=0.8, rise=9.0, period=period, shots=list(guns), leak=0.2, loud=120.0, quiet=100.0)
    gain = np.zeros(SIZE)
    for s in guns if kind != "calm" else []:
        gain[(T >= s) & (T < s + 1.5)] = RISE.get(case, 0.0)
    env = np.sqrt(rng.exponential(size=(SIZE, 8)).mean(axis=1)) * 10 ** (gain / 20)
    if kind == "stage":
        if a.find_whale(*a.clicks(T, env), seed):
            return None
        np.savez_compressed(folder / f"{kind}-{seed}.npz", env=env.astype(np.float16), t=(STEP / 2, STEP))
        return r
    arrive = np.r_[guns[0] - 2 * period, guns[0] - period, guns] + rng.uniform(0, 8)
    here = kind == "real"
    tc = a.made_whale(rng, arrive, DELAY.get(case, 0.0) * here, PAUSE.get(case, 0.0) * here)
    if case == "own rhythm" and here:  # whales near ships swing their pace every ten seconds, whatever the shots do
        tc = tc + 0.04 * np.sin(2 * np.pi * tc / rng.uniform(9, 11) + rng.uniform(0, 6))
    env = a.lay(env, T, tc, rng.normal(rng.uniform(9, 20), 2.5, len(tc)).clip(3, 30))
    whale = a.find_whale(*a.clicks(T, env), seed)
    if whale:
        r.update(tc=list(whale[0]), q=list(whale[1]))
    return r


if __name__ == "__main__":
    n = int(sys.argv[1])
    for case in sys.argv[2:]:
        with tempfile.TemporaryDirectory() as tmp, concurrent.futures.ProcessPoolExecutor(5) as pool:
            folder = pathlib.Path(tmp)
            real, calm, stage = (
                list(pool.map(recording, [(k, i, case, folder) for i in range(m)], chunksize=8)) for k, m in (("real", n), ("calm", n), ("stage", n // 2))
            )
            print(f"## {case}", flush=True)
            a.compare(real, [(folder / (r["file"][:-5] + ".npz"), r) for r in stage if r], [r for r in calm if "tc" in r])
