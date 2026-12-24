# T-2561 · Loudness of a clicking whale after another whale's coda

[Result](../../theories/failed/coda-loudness.md) · [Plan](plan.md) · [Power](power.txt) · [Output](output.txt) · [Click tables](clicks/) · [Cases](cases.csv) · [Recount](recount.txt) · [Checks](checks.txt) · [Foreign clicks](foreign.txt) · [After review](after_review.txt)

Python 3.13 with NumPy 2.2.6 and SciPy 1.18.1. No manual step and no download: the four click tables are in [clicks](clicks/) as text, 371,109 clicks with time, delay between the ends of the array and level. `D` is a folder outside the checkout with that Python in `D/env`.

```sh
"$D/env/bin/python" -I experiments/coda-loudness/tables.py "$D/lev"      # each file must match tables.sha256
```

**Scores**, one to four minutes each on four cores:

```sh
P="$D/env/bin/python"; X=experiments/coda-loudness
"$P" -I $X/coda_loudness.py --selftest
"$P" -I $X/coda_loudness.py "$D/lev" --power             # power.txt
"$P" -I $X/coda_loudness.py "$D/lev" "$D/cases.csv"      # output.txt, cases.csv
"$P" -I $X/recount.py "$D/lev" 400                       # recount.txt
"$P" -I $X/checks.py "$D/lev"                            # checks.txt, after the score
"$P" -I $X/foreign.py "$D/lev"                           # foreign.txt, after the score; superseded, see below
for w in shares power literal floor; do "$P" -I $X/after_review.py "$D/lev" $w; done      # after_review.txt
```

Expect 132 codas, 375 listeners, +0.26 dB (−0.40 to +0.91), p 0.368, and `not shown` twice. The range is the observed value plus and minus the 97.5% distance of the moved worlds, not a confidence interval of an effect. `foreign.py` took 30% of the credited clicks for foreign, but 29% was a share of the clicks due. `after_review.py shares` measures both and replaces it. The faintest click in the tables is 7.78 dB, six times the noise, which is the detector's threshold. The minutes in `power.txt` run from the first to the last click and include holes: 31 July spans 284 minutes with 235 recorded, because 49 are missing after minute 141. The four encounters hold 899 recorded minutes. If a table differs from [tables.sha256](tables.sha256) the program says so and goes on.

[cases.csv](cases.csv) has one row per listener: encounter, start of the coda in seconds from the first minute, and the loudness index before and after. The forecast line and chance come from the tables.

Both indices are raw. Listeners are picked while they click steadily, so the later index is lower on average with or without a coda. The forecast line takes that out.

**The same tables from NOAA's audio**, to check the detector itself. This also needs the `flac` command. Prepare `D`, a folder outside the checkout, as in [Side by side](../README.md#side-by-side). 167 GB pass through and about 20 GB stay. Allow an hour.

```sh
mkdir -p "$D/t1090" "$D/S08C"
cp experiments/array_codas.py "$D/t1090/"      # SHA-256 e4101755..., checked by the program
"$D/env/bin/python" -I experiments/beat_clicks.py "$D" --fetch --procs 6
"$D/env/bin/python" -I experiments/coda-loudness/levels.py "$D"      # compare with tables.sha256
```
