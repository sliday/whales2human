# The 29 weak May agreements survive early clock corrections

[Post hoc plan](id-weakclock-plan.md) · [Early calibrations](id-weakclock-calibration.csv) · [Residuals](id-weakclock-residuals.csv) · [Distributions](id-weakclock-distributions.csv) · [Counts and omissions](id-weakclock-counts.csv)

All 29 weak May agreements from [#2323](https://github.com/alitsvin/whales2human/blob/4892515dedab290a13ac065e969af61b1a21d01a/experiments/id-hydroblindweak.md)
remain within ±144 samples after each correction. Every correction
adds the same 09:28 query at sample 1,556,438. No June winner
among 218 fell within even ±1,440 samples at any tested clock.
The choices were frozen before timing checks. This is a timing
audit of previously observed peaks with no independent event labels.

## All queries before conditioning on success

Across 420 May winners the fixed clock gave 29 within ±3 ms and
eight more out to ±30 ms. All 37 came from the 334 below-cutoff
queries. The outer band covers 2,592 integer offsets compared with
289 in the center. At that outer density the central count would
be 0.89. This is a descriptive comparison with a nearby band,
not a fitted chance model. Omitting each file leaves 14–28 central
cases, always above the outer-band density. All four fixed shifts
(±250 and ±500 ms) gave zero central and one wide match each in
May. June had one shifted wide match at +250 ms and no central
matches. No tested clock produced shifted central matches.

## Comparison with strong links

Subtract the original deployment correction. Entries give signed
median residual in 48 kHz samples, with positive values later on B.
The strong and original weak sets are selected inside ±144 samples.

| UTC window | Early strong | Later strong | Original weak | Weak count | Weak after linear shift |
|---|---:|---:|---:|---:|---:|
| May 09:28 | −36 | −36 | −51 | 7 | 48 |
| May 09:32 | −19 | −40 | −58 | 1 | −26 |
| May 09:57 | 44 | 25 | 23.5 | 6 | −3.5 |
| May 10:05 | 50 | 35 | 31 | 15 | 0 |
| June 12:58 | 51 | 44 | unavailable | 0 | unavailable |
| June 13:04 | −30 | −33 | unavailable | 0 | unavailable |

The sign of the fixed median follows the receiver pair within May.
Median absolute residuals for weak versus strong May links were
31 versus 33.5 samples fixed, 23 versus 15.5 with #2322 local
correction, 23 versus 15 with early median, and 19 versus 14 with
linear extrapolation. The early two-half millisecond drift repeats
the local correction. Linear extrapolation worsens some windows.
Its slope can reflect propagation, movement or changing peak
selection. These results cannot isolate hardware drift or a source.

Use only the first 20 s to estimate the sample-level corrections.
All six files contained 5–22 eligible strong early pairs spanning
over ten seconds. Linear offsets use the median pairwise slope and
median joint intercept. Neither waveform alignment nor test residuals
alter the expected time. The prior 29 are reused observations.

## Replay

Jankauskaite et al. [HydroMoth data](https://doi.org/10.5281/zenodo.17282717),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use the twelve
#2154 WAV files with Python 3.11, NumPy 2.3.5 and SciPy 1.17.1.
Verified hashes, independent SciPy slope calculation and scalar
recounts of the central and wide bands.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/62e4d7da35025cb3c269661dae8e297282b1cfe9/experiments/id-hydrohold-hashes.txt" -o "$tmp/hashes.txt"
curl -fsSL "$base/3607f401ea9f53b741fc44c4936f704b5b22ab96/experiments/id-hydropool-trace.csv" -o "$tmp/trace.csv"
curl -fsSL "$base/4892515dedab290a13ac065e969af61b1a21d01a/experiments/id-hydroblindweak-proposals.csv" -o "$tmp/winners.csv"
python3 -IB experiments/id_weakclock.py ../inputs/externalpanel/wav "$tmp/hashes.txt" "$tmp/trace.csv" "$tmp/winners.csv"
python3 -IB experiments/id_weakclock_check.py
git diff --exit-code -- experiments/id-weakclock-*.csv
```
