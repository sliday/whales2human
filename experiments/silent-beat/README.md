# T-1833 · Does a hunting whale keep the beat through a silence?

[Result](../../theories/failed/silent-beat.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, pandas and SciPy. Inputs: `clall.txt` and `ListOfTagsUsed.txt` of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), and a folder with `sw17_196a_data.mat` of [S1767C](../../SOURCES.md#s1767c-click-times-outside-s429c).

```sh
python3 -I experiments/silent-beat/score.py clall.txt SW17 --real     # also --planted
python3 -I experiments/silent-beat/check.py clall.txt
python3 -I experiments/silent-beat/grid.py clall.txt ListOfTagsUsed.txt
python3 -I experiments/silent-beat/shuffle.py clall.txt               # after review: the trace is made by the method
python3 -I experiments/silent-beat/power.py clall.txt                 # after review: the power under the vote's own conditions
```

`results/planted.txt` (23 December 2026) is kept as a record. It overstates the power, `results/power.txt` replaces it.

Expect a mean cosine of +0.001 (error 0.012) over 3,553 pauses, and 50.2% against 50.1% in the second program.
