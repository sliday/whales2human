# T-1908 · Does a searching sperm whale click at another pace when it is belly up?

[Result](../../theories/failed/belly-up.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, pandas and SciPy. Inputs: `clall.txt` of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and the files `sw*prh*.mat` of [S06](../../SOURCES.md#s06-depth-and-posture) in two folders. Each program takes about a minute.

```sh
E=experiments/belly-up
python3 -I $E/score.py clall.txt S06 S06_NEW --real      # both votes, also --count --planted
python3 -I $E/check.py clall.txt S06 S06_NEW             # second program, neighbouring stretches
python3 -I $E/attack.py clall.txt S06 S06_NEW            # far from buzzes
python3 -I $E/tilt.py clall.txt S06 S06_NEW              # how the answer hangs on the tilt
python3 -I $E/match.py clall.txt S06 S06_NEW             # like with like
python3 -I $E/flex.py clall.txt S06 S06_NEW              # after review: the tilt in free steps
python3 -I $E/rolled.py clall.txt S06 S06_NEW            # after the second review: rolled against upright, the right clicks for sw16_134a
python3 -I $E/through_turning.py clall.txt S06 S06_NEW   # is it the turning?
```

Expect +6.0% in the first vote (p .001), and −1.4% (p .27) for like with like. With the tilt in steps the vote is +5.7%.
