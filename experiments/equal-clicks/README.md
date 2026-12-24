# T-1971 · Is the number of clicks in a hunt the same at every size of whale?

[Result](../../theories/failed/equal-clicks.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, pandas, SciPy and openpyxl. Inputs: `clall.txt` and `ListOfTagsUsed.txt` of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), and `data/ACCURATE_spermwhale_sizefromIPIs.xlsx` of the same [repository](https://github.com/TiagoAMarques/SpermWhaleCueRates/tree/f35af43d1978877a95bf832dc5c2b2725512b377), SHA-256 `a00c8f74515242db9990ea4440e5d9d50fef2cf1ee3915a2945f190f496567f4`. Each run takes up to a minute.

```sh
E=experiments/equal-clicks
python3 -I $E/score.py clall.txt ListOfTagsUsed.txt sizefromIPIs.xlsx --real      # also --planted
python3 -I $E/check.py clall.txt ListOfTagsUsed.txt sizefromIPIs.xlsx             # second program
python3 -I $E/usual.py clall.txt ListOfTagsUsed.txt sizefromIPIs.xlsx             # after the score: usual clicks alone
```

Expect "neither" from the vote. `score.py --planted --first-rule` gives the power with the limit of 0.5 that was dropped before the score.
