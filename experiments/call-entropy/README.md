# T-1805 · How much entropy does the order of calls take away?

[Result](../../theories/current/call-entropy.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, pandas and SciPy. Inputs: the Pacific table of [S02](../../SOURCES.md#s02-pacific-codas) and the table of [S19A](../../SOURCES.md#s19a-retagged-deployment). Each program takes less than a minute on eight cores.

```sh
python3 -I experiments/call-entropy/score.py S02.csv S19A.csv --real     # also --count --planted
python3 -I experiments/call-entropy/check.py S02.csv
python3 -I experiments/call-entropy/attack.py S02.csv S19A.csv
python3 -I experiments/call-entropy/seeds.py S02.csv S19A.csv --part=0       # parts 0 to 3, 40 starts of the letters
python3 -I experiments/call-entropy/miscount.py S02.csv                 # neighbours one click apart cut out
```

Expect +0.0956 bits a call beyond repeats (z 11.0) and p 0.52 for the direction in the Pacific.
