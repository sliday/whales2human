# T-1742 · Calls of a clan near and far from strangers

[Result](../../theories/current/near-strangers.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and pandas. `check.py` needs only the standard library. Input: [S02](../../SOURCES.md#s02-pacific-codas), SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`, checked by `score.py`.

```sh
curl -fLsS "https://osf.io/download/9hwmj/?version=2" -o "$D/S02.csv"
python3 -I experiments/near-strangers/score.py "$D/S02.csv" --planted
python3 -I experiments/near-strangers/score.py "$D/S02.csv" --real
python3 -I experiments/near-strangers/check.py "$D/S02.csv"
python3 -I experiments/near-strangers/after.py "$D/S02.csv"
```

Expect −0.33 usual spreads (p 0.1890) for choice and −0.60 (p 0.0067) for manner. `after.py` was written after the score, without shared code. It gives −0.60 for manner. Its line *call type held* (−0.11) compares averages over different calls and is replaced by `same_calls.py`: +0.20 (p 0.45) on the 10,538 calls with both distances, against −0.52 (p 0.024) with only the number of clicks held.

```sh
python3 -I experiments/near-strangers/same_calls.py "$D/S02.csv"
```
