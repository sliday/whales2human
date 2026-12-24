# Who dives first, and camera clocks for tag days

[Result](../../theories/current/dive-order.md) · [Plan](plan.md), not public before the score

Python 3.11 or newer with NumPy, and SciPy for `clocks.py`. Keep outside the repository:

- `Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx` of [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records), CC0. The programs check its SHA-256.
- for the clocks, the retagged table of [S19A](../../SOURCES.md#s19a-retagged-deployment) and the `prh` files of [S06](../../SOURCES.md#s06-depth-and-posture) in one folder

```sh
E=experiments/dive-order
python3 -I $E/order.py photographs.xlsx --planted          # planted.txt, a minute
python3 -I $E/order.py photographs.xlsx --score            # output.txt, ten seconds
python3 -I $E/clocks.py photographs.xlsx retagged.csv S06/ # clocks.txt, half a minute
python3 -I $E/depth_check.py photographs.xlsx retagged.csv S06/  # depth-check.txt, after a comment
python3 -I $E/two_cameras.py photographs.xlsx retagged.csv S06/  # two-cameras.txt, after a comment
```

Expect 63.7% right of 303 joint dives, p .0004, and 51.3% of 195 without Knife and without 2015.

[recount/](recount/) is the work of a second agent that saw only [METHOD.md](recount/METHOD.md). Put the table beside its programs as `konrad.xlsx` and run `real.py`, `brk.py`, `brk2.py` and `brk3.py` with that folder as argument. [output.txt](recount/output.txt) holds all of them.
