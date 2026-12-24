# T-1947 · A type of call for the way down

[Result](../../theories/current/way-down.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas, Matplotlib for the figure. Inputs: the table of [S19A](../../SOURCES.md#s19a-retagged-deployment) and the files `sw*prh*.mat` of [S06](../../SOURCES.md#s06-depth-and-posture) in two folders. Each program takes less than a minute. Exploratory, there was no plan before the result.

```sh
E=experiments/way-down
python3 -I $E/score.py S19A.csv S06 S06_NEW           # types by the way of the caller, whale by whale, at one depth
python3 -I $E/check.py S19A.csv S06 S06_NEW           # second program, depth alone
python3 -I $E/company.py S19A.csv S06 S06_NEW         # calls of others, dives alone and in company
python3 -I $E/fast_opening.py S19A.csv S06 S06_NEW    # the fast start of W02 and the types
python3 -I $E/opener.py S19A.csv S06 S06_NEW          # does 5R1 open exchanges
python3 -I $E/steep.py S19A.csv S06 S06_NEW           # steep or gentle sinking
python3 -I $E/by_whale.py S19A.csv S06 S06_NEW        # after review: the two contrasts whale by whale
python3 -I $E/figure.py S19A.csv S06 S06_NEW calls.png
```

Expect 98% of 196 calls of 5R1 on the way down, and between 60 and 250 m 55% of the calls going down and none of 91 going up.
