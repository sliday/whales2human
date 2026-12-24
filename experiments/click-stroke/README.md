# T-1793 · Do hunting whales click in time with their tail?

[Result](../../theories/current/click-stroke.md) · [Plan](plan.md) · [Second plan](plan-2.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, pandas and SciPy. Inputs: `clall.txt` of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), a folder with the 2014 to 2016 tag files of [S06](../../SOURCES.md#s06-depth-and-posture), a folder with `sw15_061aprh10.mat` and `sw15_061cprh10.mat` of the same, and `sw17_196a_data.mat` and `sw17_196a_dive.mat` of [Tønnesen and colleagues](https://doi.org/10.5061/dryad.tqjq2bvwg).

```sh
E=experiments/click-stroke
python3 -I $E/score.py clall.txt S06 --real          # 2 minutes
python3 -I $E/check.py clall.txt S06
python3 -I $E/new.py SW17 clall.txt S06 S06_NEW --real
python3 -I $E/new_check.py SW17
python3 -I $E/attack.py clall.txt S06 bands          # and parts
python3 -I $E/aim.py SW17 clall.txt S06 S06_NEW
python3 -I $E/review.py SW17 clall.txt S06 S06_NEW # clocks, after review
python3 -I $E/slow.py norway SW17                    # and: dominica clall.txt S06
```

Expect waves of 1.31% and 0.79% off Dominica and 6.98% off the Azores (labelled Norway in the scripts, by mistake). `bands` is blind to slow turns, see the result page.
