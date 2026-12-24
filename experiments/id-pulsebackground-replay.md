# Reproduce the fixed bilateral window comparison

[Input](id-pulsebackground-input.csv) contains all aligned competitive
queries from #2216 and their original center scores. The calculation
requires exact replay of all center ranks, nearest decisions and
top-one credits. Use Python 3.11, NumPy 2.3.5, SciPy 1.17.1 and
soundfile 0.13.1. From the repository root, recompute summaries from
[scores](id-pulsebackground-scores.csv) without audio.

```sh
python3 -IB experiments/id_pulsebackground.py --replay
git diff --exit-code -- experiments/id-pulsebackground-results.csv
```

For extraction credit the [UNH and JASCO ADEON archive](https://doi.org/10.25921/0ysj-0c90),
[Martin and Miksis-Olds](https://doi.org/10.6084/m9.figshare.16595684.v2),
the #1060 listener, #1600, #1615, #1622, #1631 and #2216.
Stamp is the AMAR384 time string in the [main](id-twoarrays.csv)
or [interior](id-lagtag-interior.csv) manifest. For stamps present
in the input supply both FLACs in ../inputs/dual-audio (28 files)
or ../inputs/dual-interior (90 files), respectively. Archive paths
are given by `bucket + path(name)` in [the helper](id_twoarrays_fetch.py).
Start with an empty cache. SHA-256 verification precedes extraction
on uncached files. Repeated runs reuse the cached cuts and flags.
The optional third argument sets the number of workers (default one).

```sh
python3 -IB experiments/id_pulsebackground.py ../inputs ../cache2223
```

To audit the input separately, place copies of
[original pairs](https://github.com/alitsvin/whales2human/blob/b3f9953079fab0594a0899737a50ddd6808a7261/experiments/id-crosspulse-pairs.csv)
and [interior pairs](https://github.com/alitsvin/whales2human/blob/b3f9953079fab0594a0899737a50ddd6808a7261/experiments/id-crosspulse-interior-pairs.csv)
in ../inputs/paired2216 and run the following. Both input digests
are verified before exporting.

```sh
python3 -IB experiments/id_pulsebackground.py --import ../inputs/paired2216
git diff --exit-code -- experiments/id-pulsebackground-input.csv
```

A and B sample positions are zero-based in the respective FLACs.
Flags a_before through b_after describe overlap with another detected
peak window, separately for both recordings. Rank is fraction beaten
with half ties. Near compares with the closest other matched B peak
in time, preferring the earlier alternative on ties. Top is fractional
credit for first place. A minus sign in scope omits that date.
