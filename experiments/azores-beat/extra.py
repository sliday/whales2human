"""Post hoc timing check. Also slide depth while matching the Azores cases."""
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import checked, match


def native(x, s):
    # Linear interpolation at integer or half-integer native sample indices.
    k = np.arange((len(x)-1)*2//5+1, dtype=int)
    a, b = 5*k//2+s, (5*k+1)//2+s
    ok = (a >= 0) & (b < len(x))
    y = np.full(len(k), np.nan)
    y[ok] = (x[a[ok]]+x[b[ok]])/2
    ref = np.interp(2.5*k+s, np.arange(len(x)), x, left=np.nan, right=np.nan)
    np.testing.assert_allclose(y, ref, rtol=0, atol=1e-10, equal_nan=True)
    return y


def main(folder):
    def read(name, key, pin):
        path = checked(folder / name, pin)
        return loadmat(path, squeeze_me=True, struct_as_record=False)[key]
    w = read("sw17_196a_data.mat", "whale", "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004")
    d = read("sw17_196a_dive.mat", "diving", "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6")
    for n, (x, y) in enumerate(zip(w[:26], d[:26]), 1):
        def valid(a, b):
            return a >= 30 and b < y.dive_end-y.dive_start-30
        q = [native(y.pitch_data, s) for s in (0, -1, 1)]
        cases = [match(str(n), x.CLclean-y.dive_start, valid, native(y.depth_data, s), q)
                 for s in (0, -1, 1)]
        if not cases[0] == cases[1] == cases[2]:
            raise ValueError(f"Changed pair indices for dive {n}")
    print("All 26 complete dives agree at every shifted depth lookup.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
