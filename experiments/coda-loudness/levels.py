"""levels.py DATA: the click tables of beat_clicks.py (#1171) with the loudness kept.

DATA is prepared as for beat_clicks.py --fetch. Writes DATA/lev/DATE.npy: time since the first minute (10 us), delay between
the ends of the array (0.1 us) and level over the noise (dB). Prints the SHA-256 of each.
"""
import hashlib
import importlib.util
import multiprocessing
import sys
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("beat_clicks", Path(__file__).resolve().parent.parent / "beat_clicks.py")
bc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bc)


def one(job):
    data, date, start, stem, before, after = job
    ac = bc.detector(data)
    c, _ = ac.clicks(ac.audio(data, stem, before, after), bc.WIRING[date])
    t = c[:, 0] - ac.MARGIN
    k = (t >= 0) & (t < ac.MINUTE) & (c[:, 3] < ac.HIGH)
    return np.column_stack([np.rint((start + t[k]) * 1e5), np.rint(c[k, 2] * 1e4), c[k, 1].round(2)])


def main():
    data = Path(sys.argv[1])
    ac = bc.detector(data)
    (data / "lev").mkdir(exist_ok=True)
    with multiprocessing.get_context("fork").Pool() as pool:
        for date, rows in bc.manifest().items():
            stems = [r[0] for r in rows]
            jobs = [(data, date, (ac.when(x[0]) - ac.when(stems[0])).total_seconds(), *x)
                    for part in ac.segments(stems) for x in ac.neighbours(part)]
            c = np.concatenate(pool.map(one, jobs, chunksize=1))
            path = data / "lev" / f"{date}.npy"
            np.save(path, c[np.argsort(c[:, 0], kind="stable")])
            print(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}", flush=True)


if __name__ == "__main__":
    main()
