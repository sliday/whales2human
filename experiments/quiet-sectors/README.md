# Reproduce T-2121 · Earlier clicks in an apparently quiet direction

[Question and result](../../theories/failed/quiet-sectors.md) ·
[Original plan](plan.md) · [Dated decisions](decisions.md) ·
[Researcher and data credit](../../SOURCES.md#s2121q-quiet-sectors)

Run from the repository root. The three short replays need only
Python and NumPy. They check arithmetic on derived data. The longer
replay starts from five pinned files from
[T-2069](https://github.com/abarsegov/whales2human/tree/3d66ba7b632cdf8edec0ebebfaef5a85e1ab4c07/experiments/start-stop)
and all the original sound behind the selected pairs. It checks the
published event centers, without attempting to recreate the upstream
selection of 59,833 recordings.

## Replay the tables

```sh
E=experiments/quiet-sectors
python3 -IB "$E/summary.py"
python3 -IB "$E/summary.py" --implants
python3 -IB "$E/summary.py" --steered
```

Expect [1/52 against 0.14286](results.txt),
[0/171 quiet implants recovered](implants.txt) and
[5/52 against 0.95202 with joint steering](steering.txt).
The latter two analyses followed the primary score.

## Full audio replay

We used Python 3.12.14 on macOS arm64 with the wheels below. Allow
about 4 GB of free space and several minutes of computation after
the download. The data stay outside the checkout. Use a new empty
directory. Save its printed name to reuse the download.

```sh
set -e
E=experiments/quiet-sectors
R=$(mktemp -d)
echo "$R"
python3.12 -m venv "$R/env"
P="$R/env/bin/python"
"$P" -Im pip install --only-binary=:all: numpy==1.26.4 scipy==1.15.3 numba==0.61.2 llvmlite==0.44.0 soundfile==0.13.1 cffi==2.1.1 pycparser==3.12
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export NUMBA_CACHE_DIR="$R/jit" MPLCONFIGDIR="$R/mpl"
"$P" -IB "$E/test.py"
"$P" -IB "$E/fetch.py" "$R"
"$P" -IB "$E/run.py" "$R" > "$R/results.txt"
"$P" -IB "$E/check.py" "$R"
cmp "$R/cases.csv" "$E/cases.csv"
cmp "$R/results.txt" "$E/results.txt"
```

* [fetch.py](fetch.py) downloads [five inputs](inputs.sha256) from
  @abarsegov's commit and [90 NOAA objects](audio.csv) by object
  generation (2,962,170,541 audio bytes). It verifies SHA-256 before
  renaming each download. If a transfer is interrupted, set aside
  the incomplete `.part` file and rerun with the same directory.
  Investigate any digest mismatch before continuing.
* [extract.py](extract.py) additionally checks the archive inventory,
  names, bytes, channel layouts and the in-tree [detector](../adeon/lander.py).
  It writes local `arrivals/` arrays. Expect 72 recordings, 235,370
  strong arrivals and 382,197 relaxed arrivals. See [recordings.csv](recordings.csv)
  for dates, sample rates and exact coverage from sample zero through
  the recorded frames. The numbers of channels per file are 4 or 1.
  The latter come in sets numbered 1–4. We assume they share a clock.
* [run.py](run.py) writes the decisions and the first qualifying
  quartets to `$R/cases.csv` and `$R/witnesses.csv`. The `--reuse`
  flag is for an unchanged cache from the same run only.
  [check.py](check.py) rereads `hunts.csv` and the localized arrivals
  without importing the scorer. It enumerates unordered event pairs,
  assigns the two roles, checks the windows, tests every rotation and
  compares the first surviving peaks. Expect **86** verified,
  **52** matched forwards and **3/182** net. This checks the scoring
  logic. Both paths depend on the same localization.
* [test.py](test.py) runs eight synthetic checks, including angle
  wraparound, bin and search boundaries, echo vetoes and the signs
  of array delays. No subjective labeling is required.

## Follow-up checks

Continue in the same shell. The commands use the original score
without changing it. [plant.py](plant.py) adds in-memory signals to
the recordings and [steer.py](steer.py) runs a second localization.
[delays.py](delays.py) independently fits delays at fixed times on
the original waveforms. The last two commands are optional for the
[figure](bearings.png).

```sh
"$P" -IB "$E/delays.py" "$R" > "$R/delays.txt"
"$P" -IB "$E/plant.py" "$R" > "$R/implants.txt"
"$P" -IB "$E/steer.py" "$R" > "$R/steering.txt"
"$P" -IB "$E/delays.py" "$R" --steered > "$R/agreement.txt"
for file in delays.txt implants.txt steering.txt steered.csv sensitivity.csv agreement.txt
do
    cmp "$R/$file" "$E/$file"
done
"$P" -Im pip install --only-binary=:all: matplotlib==3.10.6 numpy==1.26.4
"$P" -IB "$E/plot.py" "$R"
```

Check [delay estimates](delays.txt), [agreement on the 13 matched
hits](agreement.txt) and the generated `$R/bearings.png`. Expected
early and first strong median azimuths relative to B are +5.02° and
−4.74° on line 1092, +4.59° and −5.19° on line 1248. Small numeric
differences can arise across libraries. Inspect any changed decision.
The two primary runs with NumPy 1.26.4 and 2.2.6 agreed on every vote.

## Read a row

* [cases.csv](cases.csv) identifies each pair by the one-based source
  line including the header, local direction IDs A and B, and seconds
  p and q from recording start. Positive lag means B starts later.
  `prior`, `earlier`, `no_veto`, `outside` are binary. `rotated` holds
  those same four bits for each 15° step from +15° to +345°.
  A dash marks an ineligible control. `vetoes` counts rejected
  quartets at B. `lead_s` is p minus the last time of the first hit.
  `noise_dB` is gap median minus the mean of both flank medians.
* [steered.csv](steered.csv) uses one bit per eligible control.
  `first_s` gives the four steered times. Both lists retain all misses.
* [sensitivity.csv](sensitivity.csv) has six trials per forward pair.
  `placement` is seconds after p−70. `visible` means a strong mark
  appeared in B during the search. `flagged` includes any hit,
  `recovered` and `steered` require the four actual planted times
  within 4 ms. `picked` and `usable` count planted times matched
  at two successive detector stages. `fits` checks the original
  angles before scaling. `error_dB` is the largest absolute
  deviation of added signal power from the target at a planted peak.

## Reuse and timing of decisions

Every row in [recordings.csv](recordings.csv) shares an entire file
with T-2069. The `other_file_lists` column marks exact matches to
three prior **checksum lists**, as specified in the [plan](plan.md).
We found additional reuse in the wider screening lists while preparing
the report.

* All 12 rows with deployment 2022, 2023 or 2024 occur in the
  [T-2038 seasonal recording tables](https://github.com/abarsegov/whales2human/tree/aed1dc507a9bf656c0f03425b56cc0e24f6ffbe7/experiments/slow-listeners)
  also used by [T-2105](https://github.com/DenisSergeevitch/whales2human/pull/2105).
  [#2122](https://github.com/DenisSergeevitch/whales2human/pull/2122)
  also draws on this pool. Only lines 772 and 1379 appear in the
  T-2038 audio checksum list. Neither supplied a T-2105 primary
  comparison. The first is in its separate 2023 season, the second
  has its only slow bout at 486.35 s in 533 s, inside the excluded
  last minute. See [the earlier rules](https://github.com/karasunokami/whales2human/blob/ca58d5b1696fa11e5cfe256eab08f27fe6ef2970/experiments/slow-continuation/score.py).
* Line 1880 is also in the [shared-depth pairs](../adeon/first-pairs.csv).
  The [T-1524 runs](../adeon-run-types/runs.csv) include line 4153.
  Overlap of filenames need not imply the same clicks were scored.
  Additional shared animals and encounters across days are unknown.

The [first plan](https://github.com/karasunokami/whales2human/commit/327956d6df41b452ca6ec663b4aeafc95f2cd9ce)
and [primary code](https://github.com/karasunokami/whales2human/commit/9ba61f197e8474b63487ded847c48db682aec8f1)
preceded the score. [The first score](https://github.com/karasunokami/whales2human/commit/8aa7e4d598d835967ed7752d07b6bdadbb49b117)
preceded all implant and steering results. All recordings were
already used. No fresh encounter was reserved.
