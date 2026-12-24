# Before and after a large whale

[Result](../../theories/failed/gulf-males.md) · [Plan](plan.md) · [Program](score.py) · [Counts](count.txt) · [Planted changes](planted.txt) · [Moved records](moved.txt) · [Rehearsal](rehearsal.txt) · [Output](output.txt) · [After the score](after.txt) · [Recount](recount/README.md)

Python 3.12 or newer with NumPy. `gulf.zip` is dataset R4.x267.180:0012 of GRIIDC ([S397G](../../SOURCES.md#s397g-gulf-click-classes), 680 MB, CC0). Keep it outside the repository. The site turns programs away, a browser gets the file. The program checks it by SHA-256.

```sh
python3 -I experiments/gulf-males/score.py gulf.zip --count       # count.txt
python3 -I experiments/gulf-males/score.py gulf.zip --planted     # planted.txt, a minute on eight cores
python3 -I experiments/gulf-males/score.py gulf.zip --moved       # moved.txt, half a minute
python3 -I experiments/gulf-males/score.py gulf.zip --rehearse    # rehearsal.txt, no real answer in it
python3 -I experiments/gulf-males/score.py gulf.zip --score       # output.txt
python3 -I experiments/gulf-males/after.py gulf.zip               # after.txt, looked at after the score
python3 -I experiments/gulf-males/rhythm.py gulf.zip GOM_2010-2021.zip   # rhythm.txt, needs h5py too, a minute on eight cores
```

`GOM_2010-2021.zip` is [S2164F](../../SOURCES.md#s2164f-gulf-clicks-one-by-one), 1.9 GB, CC0, from Dryad with a login. The program reads only the deployments up to May 2017. [Recount of it](recount-rhythm/README.md).

Expect a ratio of 1.06, p .495, on 168 cases in 122 weeks. The answer was opened on 23 December 2026 at 14:01:04 UTC, nine seconds after the draft PR with the plan.
