"""How the tag sat on the whale. Usage: lean.py FILE.mat OUT.lean.json   (a file of Zenodo 13308835 as it is)

`A` is the pull in the frame of the tag, `Aw` in that of the whale. The rotation between them, in twelve pieces of the record,
shows to which flank the tag leans. Each entry: lean in degrees (plus to the right flank), misfit, determinant.
"""
import json
import sys

import numpy as np
import scipy.io

m = scipy.io.loadmat(sys.argv[1], variable_names=["A", "Aw", "p", "fs"])
k = int(np.squeeze(m["fs"]) / 5)
a, w, z = np.nan_to_num(m["A"][::k]), np.nan_to_num(m["Aw"][::k]), np.nan_to_num(np.ravel(m["p"])[::k])
out = []
for q in np.array_split(np.flatnonzero(z > 1), 12):
    u, _, v = np.linalg.svd(a[q].T @ w[q])
    r = u @ v
    out.append([float(np.degrees(np.arctan2(r[2, 1], r[2, 2]))), float(np.linalg.norm(a[q] @ r - w[q]) / np.linalg.norm(w[q])), float(np.linalg.det(r))])
json.dump(out, open(sys.argv[2], "w"))
