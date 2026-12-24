"""23 December 2026. Added after seeing zero exact hits. Only a sensitivity check."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import marks, panel, show


def main(root):
    data, rows = marks(root), []
    print("tag early late median_abs_error_m and fraction_within_1cm per rule")
    for tag, valid, (p,) in panel(root, ["p"]):
        t, z = np.array(data[tag]).T
        x = t*10
        j = np.floor(x).astype(int)
        mask = valid((j-1)/10, (j+1)/10) & np.isfinite(z)
        order = np.argsort(x[mask], kind="stable")
        j, x, z = (v[mask][order] for v in (j, x, z))
        select = np.isfinite(p[j-1]+p[j]+p[j+1]) & (abs(p[j+1]-p[j]) >= .01)
        j, x, z = j[select], x[select], z[select]
        k = len(x)//2
        if not k:
            continue
        grid = np.arange(len(p))
        result = []
        for pred in (np.interp(x, grid, p), p[j], p[j+(x-j >= .5)], np.interp(x-1, grid, p)):
            residual = z-pred
            error = abs(residual[k:]-np.median(residual[:k]))
            result.extend((np.median(error), np.mean(error <= .01)))
        print(tag, k, len(x)-k, *(f"{v:.6f}" for v in result))
        rows.append((tag, result))
    show(rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
