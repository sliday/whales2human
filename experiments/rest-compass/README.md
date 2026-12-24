# T-2474 · Do resting humpback whales lie along the magnetic field?

[Result](../../theories/failed/rest-compass.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Input: a folder with the files `mn*prh.mat` and `DiveInfo-mn*.csv` of [S2474H](../../SOURCES.md#s2474h-humpback-tags-of-the-antarctic-peninsula), nine whales.

```sh
python3 -I experiments/rest-compass/score.py DIR --real      # also --count and --planted
```

Expect +0.28 and p = .14 for rest.

```sh
python3 -I experiments/rest-compass/without.py DIR           # not planned: the nose of each whale, and the votes without mn10_132a
```

Expect a nose 59 to 72 degrees up at the surface for `mn10_132a`, and +0.20 with p = .23 for rest without it.
