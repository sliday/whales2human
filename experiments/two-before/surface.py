"""Post hoc flat-surface exclusion using only prior pressure."""

import runpy
import sys
from decimal import Decimal as D
from itertools import product
from math import isfinite
from pathlib import Path

from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
AUDIT = runpy.run_path(str(HERE / "audit.py"))
TAG = "S06/sw15_061bprh10.mat"


def compare(u, v, error, pressure):
    u, v = sorted((u, v))
    k = int(10 * (u - error - D(".005")))
    if not 0 <= k < len(pressure) or not isfinite(pressure[k]):
        return None
    depth = max(0, float(pressure[k]))
    elapsed = float(u + error + D(".005") - D(k) / 10) / 0.9999
    upper = depth + 2 + 15 * elapsed
    required = max(0, float(v - u - D(".010"))) * 1385 / 2.0002
    return required - upper, float(v - u) * 1000, k, required, upper


def main(root):
    runpy.run_path(str(HERE.parent / "check_inputs.py"))["verify"](TAG, root / TAG)
    data = loadmat(root / TAG, squeeze_me=True, variable_names=["fs", "p"])
    assert data["fs"] == 10
    _, marks, _ = AUDIT["read"](root)
    for error in (D(".1"), D(1)):
        print(
            "alignment",
            error,
            "line excluded total missing then tightest margin m, gap ms, k, required m, upper m",
        )
        complete = 0
        for i in AUDIT["CASES"]:
            t = marks[i + 2][0][0]
            a, b = [[s for s, _ in marks[j] if s + D(".010") < t] for j in (i, i + 1)]
            values = [compare(u, v, error, data["p"]) for u, v in product(a, b)]
            known = [v for v in values if v is not None]
            excluded = sum(v[0] > 0 for v in known)
            complete += bool(values) and excluded == len(values)
            print(
                i,
                excluded,
                len(values),
                len(values) - len(known),
                *(round(x, 5) for x in min(known, default=())),
            )
        print("every cross-pair excluded", complete, "of", len(AUDIT["CASES"]))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
