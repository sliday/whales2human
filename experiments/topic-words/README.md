# T-1756 · Occasions of calls

[Result](../../theories/current/topic-words.md) · [First plan](plan.md) · [Second plan](plan-2.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, pandas and SciPy. `check.py` needs only the standard library. Inputs: [S02](../../SOURCES.md#s02-pacific-codas) and `DominicaCodas.csv` of [S01](../../SOURCES.md#s01-dominica-dialogues), checksums in `score.py`.

```sh
curl -fLsS "https://osf.io/download/9hwmj/?version=2" -o "$D/S02.csv"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/S01.csv"
python3 -I experiments/topic-words/score.py "$D/S02.csv" "$D/S01.csv" --real
python3 -I experiments/topic-words/check.py "$D/S02.csv" "$D/S01.csv"
python3 -I experiments/topic-words/map.py "$D/S02.csv" "$D/S01.csv" --real
python3 -I experiments/topic-words/map_check.py "$D/S02.csv"
```

`check.py` and `map_check.py` verify the digests of their inputs by themselves, print them and stop if a file is missing or differs.

Written after the scores: `why.py` and `which.py` (why the two programs of the first plan disagree), `repeat.py` (does the map of a clan repeat). All three take both files. `--planted` instead of `--real` shows what the tests can find. `mediterranean.py` with S782M and `--count` or `--planted` shows why that sea was not scored.

Expect r +0.01 (p 0.4317) and −0.03 (p 0.3887) for bunching, p 0.0023 and 0.4269 in the second program, and r +0.032 (p 0.2501) for the map.
