# T-1990 · Is the even step from click to click a scan or a gaze?

[Result](../../theories/current/scan-or-gaze.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, pandas and SciPy. Inputs: `clall.txt` of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and the files `sw*prh*.mat` of [S06](../../SOURCES.md#s06-depth-and-posture) in two folders. The programs use `experiments/scan-step/score.py`. Each takes up to a minute.

In `clall.txt` the name `sw16_134a` is a male off Norway. The whale of Dominica is `sw16_134ad`. So first:

```sh
grep -v '"sw16_134a"' clall.txt | sed 's/"sw16_134ad"/"sw16_134a"/' > clall_dominica.txt
E=experiments/scan-or-gaze
python3 -I $E/score.py clall_dominica.txt S06 S06_NEW --real      # the vote, also --planted
python3 -I $E/signs.py clall_dominica.txt S06 S06_NEW             # after review: windows with a speed, tag by tag
python3 -I $E/check.py clall_dominica.txt S06 S06_NEW             # second program, pairs of like stretches
python3 -I $E/attack.py clall_dominica.txt S06 S06_NEW            # steeper windows, halves, size of the step
python3 -I $E/lag.py clall_dominica.txt S06 S06_NEW               # how quick the tie is, second by second
```

Expect −0.23 (−0.41 to −0.07) in the vote and −0.20 in the second program.
