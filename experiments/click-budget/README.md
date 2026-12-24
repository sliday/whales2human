# T-1926 · Does a hunt end by time or by the number of clicks?

[Result](../../theories/failed/click-budget.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and pandas. Inputs: `clall.txt` and `ListOfTagsUsed.txt` of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Each run takes less than a minute.

```sh
python3 -I experiments/click-budget/score.py clall.txt ListOfTagsUsed.txt --real      # also --count --planted
python3 -I experiments/click-budget/check.py clall.txt                                # second program
python3 -I experiments/click-budget/named.py clall.txt ListOfTagsUsed.txt             # after review: named tags alone, other silences
```

Expect −0.05 (−0.27 to +0.10) and −0.18 (−0.32 to −0.03). 0 is time, 1 is count.
