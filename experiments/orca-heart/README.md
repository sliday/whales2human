# T-1856 · A heartbeat in the tags of killer whales?

[Result](../../theories/failed/orca-heart.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and SciPy. Inputs: 12 of the 25 files `oo*prh50.mat` of [S1850K](../../SOURCES.md#s1850k-killer-whale-tags), named in the plan, checksums in [inputs.sha256](inputs.sha256) and [inputs.md5](inputs.md5). `cut.py` runs once per file and fills a folder `DIR` of 0.5 GB. The others take a minute or two each.

```sh
E=experiments/orca-heart
python3 -I $E/cut.py oo09_235aprh50.mat DIR/oo09_235a.npz
python3 -I $E/score.py DIR --tuning      # the two tags the method was built on
python3 -I $E/score.py DIR --real        # also --count --planted
python3 -I $E/power.py DIR 4,6 1         # larger planted pushes: 2,3 5 · 4,6 1 · 8,12 2 · 20 3
python3 -I $E/check.py DIR 09_235a 09_240a 09_244a 09_245b 09_247a 10_261a 10_261m 10_265m 11_245a 14_263m
python3 -I $E/attack.py DIR              # fairer chance, rates within a tag, the tail
python3 -I $E/off.py DIR                 # tags that had come off
python3 -I $E/gusts.py DIR               # after review: noise without a beat, the excess tag by tag
```

Expect 1.83 spreads above chance as planned (p .002), and 0.87 on the whale against 0.69 off the whale by the fairer level.
