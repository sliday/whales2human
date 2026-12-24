# T-1897 · Does the posture of a calling sperm whale go with the type of its call?

[Result](../../theories/failed/gesture.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Inputs: the table of [S19A](../../SOURCES.md#s19a-retagged-deployment) and the files `sw*prh*.mat` of [S06](../../SOURCES.md#s06-depth-and-posture) in two folders. Each run takes about a minute.

```sh
E=experiments/gesture
python3 -I $E/score.py S19A.csv S06 S06_NEW --real      # also --count --planted
python3 -I $E/check.py S19A.csv S06 S06_NEW             # second program
python3 -I $E/first_measure.py S19A.csv S06 S06_NEW     # after review: the measure frozen first, double credits, types over all calls
```

Expect +2%, one-sided p .38, and +12%, p .20. Calls of 106a after its tag came off are left out since 2026-12-23. With them +3%, p .32, and +14%, p .16.
