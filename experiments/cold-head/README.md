# T-1671 · Pulse interval, depth and the last deep dive

[Result](../../theories/current/cold-head.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Tested on 3.14.11, 2.5.5, 1.18.1 and 3.1.2. Inputs outside the checkout: the retagged table of [S19A](../../SOURCES.md#s19a-retagged-deployment) (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, checked by `score.py`) and a folder with the 2014 to 2016 tag files of [S06](../../SOURCES.md#s06-depth-and-posture).

```sh
python3 -I experiments/cold-head/score.py "$D/S19A.csv" "$D/S06" --planted
python3 -I experiments/cold-head/score.py "$D/S19A.csv" "$D/S06" --real
python3 -I experiments/cold-head/check.py "$D/S19A.csv" "$D/S06"
python3 -I experiments/cold-head/spread.py "$D/S19A.csv" "$D/S06"
python3 -I experiments/cold-head/flutter.py "$D/S19A.csv" "$D/S06"
```

Expect +0.10% per 100 m with p 0.6703 and +0.14% after a deep dive with p 0.6571. `spread.py` was written after the scores. With all readings it gives 0.75% inside and 0.69% between exchanges, and shifts above 2.5% on 3 of 17 tags. The ranks at the end of `check.py` were promised in the plan and added after review. `results/first/` holds the output before review, with codas credited to two wearers and an unnamed whale in the list of voices. Each takes less than half a minute.
