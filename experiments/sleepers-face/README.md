# T-1784 · Which way do sleeping whales face?

[Result](../../theories/failed/sleepers-face.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and, for `sun.py`, pandas. Input: a folder with the 2014 and 2015 tag files of [S06](../../SOURCES.md#s06-depth-and-posture), for `sun.py` also [S19A](../../SOURCES.md#s19a-retagged-deployment).

```sh
python3 -I experiments/sleepers-face/score.py "$D/S06" --real
python3 -I experiments/sleepers-face/check.py "$D/S06"
python3 -I experiments/sleepers-face/check.py "$D/S06" --awake
python3 -I experiments/sleepers-face/sun.py "$D/S06" "$D/S19A.csv"
python3 -I experiments/sleepers-face/posture.py "$D/S06"        # head down and head up apart
```

Expect .46 against .62 (p 0.9368) for the companion and .67 toward 350 degrees (p 0.0449) for the compass. `--planted` shows what the tests can find. Each takes a few seconds.
