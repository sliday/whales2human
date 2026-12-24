"""Second calculation, no shared code. Usage: check.py S06_DIR  (NumPy, SciPy to read files)

A jolt here is a fast change of the pull on the tag: the difference of samples 0.1 s apart, no filter.
Ranks in place of means: for each rest, are its jolts later than its other seconds?
"""
import glob
import random
import sys

import numpy as np
import scipy.io

random.seed(4)
R = {"15_078a": "4039+1040 5667+986 7292+903", "14_114a": "6263+1028", "15_078b": "4506+1168 6366+1013 8561+603", "15_085a": "5839+929 7282+694 15190+579 16251+543",
     "15_090a": "13494+1130 15104+987 16542+964 18086+1127 19728+809", "15_090b": "12053+1104 13652+884 15099+959 16636+1126 18272+796",
     "15_100a": "4065+1176 5741+782 13440+1459 15487+1114 17188+1166 19070+1102", "15_100b": "10683+1472 12748+1170 14429+1131 16324+1084"}
found = []
for tag, text in R.items():
    m = scipy.io.loadmat(glob.glob(f"{sys.argv[1]}/sw{tag}prh*.mat")[0], variable_names=["Aw", "fs"])
    fs, A = float(m["fs"][0][0]), np.nan_to_num(m["Aw"])
    k = max(1, round(.1 * fs))
    for part in text.split():
        a, d = map(int, part.split("+"))
        x = A[round((a + 60) * fs):round((a + d - 60) * fs)]
        jerk = np.abs(x[k:] - x[:-k]).sum(1)
        n = int(len(jerk) / fs)
        top = np.array([jerk[int(i * fs):int((i + 1) * fs)].max() for i in range(n)])
        hot, last = [], -99
        for i in np.flatnonzero(top > 5 * np.median(top)):
            if i - last > 10:
                hot.append(int(i))
            last = i
        found.append((tag, n, hot))
every = [(h, n) for _, n, q in found for h in q]
place = sum(h / n for h, n in every) / len(every)
null = []
for _ in range(4000):
    s = 0
    for _, n, q in found:
        r = random.randrange(n)
        s += sum(((h + r) % n) / n for h in q)
    null.append(s / len(every))
near = sum(b - a < 45 for *_, q in found for a, b in zip(q, q[1:])) / max(1, sum(len(q) - 1 for *_, q in found if q))
print(f"jolts {len(every)} in {sum(bool(q) for *_, q in found)} of {len(found)} rests, place {place:.3f}, turned rests 97.5% {np.quantile(null, .975):.3f}, p {np.mean(np.array(null) >= place):.4f}; next one within 45 s {near:.2f}")
