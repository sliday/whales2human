# T-1796 · Do clans with short calls say less in each call?

[Result](../../theories/failed/bit-rate.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, pandas and SciPy. Inputs: the Pacific table of [S02](../../SOURCES.md#s02-pacific-codas) and `DominicaCodas.csv` of [S01](../../SOURCES.md#s01-dominica-dialogues).

```sh
python3 -I experiments/bit-rate/score.py S02.csv S01.csv --real     # also --count and --planted
python3 -I experiments/bit-rate/check.py S02.csv S01.csv
python3 -I experiments/bit-rate/attack.py S02.csv S01.csv ms40      # also same ms70 rhythm loose strict counts
```

Expect a spread of the rate of 59% against 32% for the duration, p 0.949.
