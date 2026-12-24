"""Read four synchronized S09 top channels outside the checkout."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import sys

import h5py
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lead_download import Archive

FILES = [
    "2023-12-07--08-22-00--01-15-10.hdf5",
    "2023-12-15--21-24-43--00-50-34.hdf5",
    "2023-12-29--17-12-53--01-55-12.hdf5",
    "2024-01-04--20-55-35--00-56-36.hdf5",
]


def fetch(name):
    start = 600 if "--replay" in sys.argv else 1800
    root = Path(sys.argv[1])
    path = root / name
    source = path if path.exists() else Archive(name)
    with h5py.File(source, "r") as f:
        pos = np.array([[f["recorders/Rec-"+b+"/track/"+axis][start:start+120]
                         for axis in "xyz"] for b in "BCDA"], dtype="<f8")
        print(name, pos.shape, np.isfinite(pos).all(), flush=True)
        np.save(root / (name[:10]+"-relative.npy"), pos-pos[0], allow_pickle=False)
        for b in "BCDA":
            group = f["recorders/Rec-"+b]
            ch = group["channels/Tetra-Top"]
            dest = root / (name[:10]+b+".npy")
            if dest.exists():
                continue
            print("reading", dest.name, flush=True)
            data = (ch[start*100000:(start+120)*100000] if path.exists()
                    else source.piece(ch, start, 120))
            with dest.open("xb") as stream:
                np.save(stream, np.asarray(data, dtype="<f4"), allow_pickle=False)
            print(hashlib.sha256(np.asarray(data, dtype="<f4").tobytes()).hexdigest(),
                  dest.name, flush=True)


if __name__ == "__main__":
    if "--replay" in sys.argv:
        FILES = FILES[1:2]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(fetch, FILES))
