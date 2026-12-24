# T-1963 · Does the tempo of a call change with the depth of the caller?

[Result](../../theories/failed/depth-gauge.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Inputs: the table of [S19A](../../SOURCES.md#s19a-retagged-deployment) and the files `sw*prh*.mat` of [S06](../../SOURCES.md#s06-depth-and-posture) in two folders. Each run takes a few seconds.

```sh
E=experiments/depth-gauge
python3 -I $E/score.py S19A.csv S06 S06_NEW --real      # also --planted
python3 -I $E/check.py S19A.csv S06 S06_NEW             # second program
```

Expect +0.8% for each 100 m, two-sided p .59, for 5R1 going down.
