"""Write a copy of CUE/clicks.npz (the fast copy of clall.txt that experiments/thirty/common.py makes) without the 32 exposed tags.

npz_without.py D/CUE/clicks.npz NEW/CUE/clicks.npz      NEW then also needs S06 and S19A as in D
"""
import sys
from pathlib import Path

import numpy as np

exposed = set((Path(__file__).resolve().parent / "exposed.txt").read_text().split())
z = np.load(sys.argv[1])
keep = [n for n in z.files if n[2:] not in exposed]          # arrays are named t_<tag> and z_<tag>
Path(sys.argv[2]).parent.mkdir(parents=True, exist_ok=True)
np.savez(sys.argv[2], **{n: z[n] for n in keep})
print(f"{len(z.files) // 2} tags, {len(keep) // 2} kept")
