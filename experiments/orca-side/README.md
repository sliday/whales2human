# T-1850 · Do killer whales roll over by one side?

[Result](../../theories/current/orca-side.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and SciPy, Matplotlib for the figure. Inputs: the 25 files `oo*prh50.mat` of [S1850K](../../SOURCES.md#s1850k-killer-whale-tags), 2.1 GB, checksums in [inputs.sha256](inputs.sha256) and [inputs.md5](inputs.md5). The first two commands run once per file and fill a folder `DIR` of about 60 MB. The others take a minute or two each.

```sh
E=experiments/orca-side
python3 -I $E/reduce.py oo09_234aprh50.mat DIR/oo09_234aprh50.npz
python3 -I $E/lean.py oo09_234aprh50.mat DIR/oo09_234a.lean.json     # where the tag sat, mind the short name
python3 -I $E/score.py DIR --real        # also --count --planted
python3 -I $E/check.py DIR --real        # second program for the vote, counts repeated crossings too
python3 -I $E/own.py DIR                 # do tags differ, does a tag keep its side
python3 -I $E/own_check.py DIR           # the same with other code
python3 -I $E/attack.py DIR              # zero of the roll, full turns
python3 -I $E/drop.py DIR                # without tags of odd zero, one tag out in turn
python3 -I $E/place.py DIR               # lean of the tag against the side
python3 -I $E/dip.py DIR                 # are the axes sound
python3 -I $E/groups.py DIR              # after review: without the files in m
python3 -I $E/population.py DIR          # after review: Southern and Northern Residents
python3 -I $E/headings.py DIR            # after review: is a file mirrored?
python3 -I $E/shore.py DIR               # after review: does the side hang on the heading?
python3 -I $E/onwhale.py DIR             # after review: zero on the whale, bouts, start of the record
python3 -I $E/figure.py DIR side.png
```

Expect 46.3% by the left side (p .52), and a spread of the tags of 18.3 points against 12.8 by chance (p .005).
