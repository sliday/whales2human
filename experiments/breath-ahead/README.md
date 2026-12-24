# T-1862 · Does a sperm whale rest longer before a longer hunt?

[Result](../../theories/failed/breath-ahead.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, pandas and SciPy. Inputs: `clall.txt` and `ListOfTagsUsed.txt` of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), and the files `sw*prh*.mat` of [S06](../../SOURCES.md#s06-depth-and-posture). Each program takes about a minute.

```sh
E=experiments/breath-ahead
python3 -I $E/score.py clall.txt ListOfTagsUsed.txt --real      # also --count --planted
python3 -I $E/check.py clall.txt S06 S06_NEW                    # ranks, and the stay at the surface by depth
python3 -I $E/more.py clall.txt ListOfTagsUsed.txt              # other choices, the rest one hunt earlier
python3 -I $E/payment.py clall.txt                              # the rest after a longer hunt
```

`python3 -I $E/cutoff.py clall.txt` was added after review: the slope with other limits for the end of a hunt, from +0.17 (4 min) to −0.16 (9 min).

Expect a slope of -0.07 (-0.28 to +0.17), one-sided p .75, and a rest 4% shorter after a hunt twice as long.
