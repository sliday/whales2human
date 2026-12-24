# A few linked query peaks accompany most profile losses

Of 130 extra query picks in audioblindpulse, **23** fall within 88
samples of a different catalogue label on a common PCM clock under
every tied optimal alignment, without a competing match. These span
11 query clips and four dates. Of the prior 24 nearby picks, one
is ambiguous. Only **one** of the 23 has an exact center match.
Allowing any 441-sample window intersection gives 31 robust links.
Overlap establishes a shared measurement opportunity. It cannot
identify the emitter or distinguish a direct pulse from an echo.

| Extra picks at ≤88 samples | Robust other label | Ambiguous | Unlinked |
|---|---:|---:|---:|
| Queries |23|56|51|
| Earlier references |39|79|92|
| Unique clips in either role |49|79|102|
| Unmixed queries |0|20|12|

The 56 ambiguous query picks include 39 possible own-train matches,
16 possible different-label matches and five uncertain-label matches.
Categories overlap. Twelve additional aligned clips outside the
231-clip bank were checked without assigning names. Clips 171 and
190 cannot supply confirmed labels. An unlinked peak can be genuine.

## Query search on the screened panel

Changing from recovered-mark timing alone to all blind selections
isolates the composition step including interactions. Trials with
at least one robust link take priority, then ambiguous, then unlinked.

| Query class | Queries | Trials | Lag lost / gained | Profile lost / gained |
|---|---:|---:|---:|---:|
| Robust link |11|720|138.5 / 98.5|123 / 15|
| Ambiguous only or with unlinked |13|908|6 / 0|8 / 7|
| Unlinked only |15|807|5 / 38|25 / 39|
| Complete |4|221|0 / 0|0 / 0|

The linked class has 30.22% of date-balanced weight and accounts
for 123 of 156 raw profile losses. Its weighted contribution to
profile change is −5.63 percentage points. Several picks change
together. Search of references alone puts 1,340 trials in this
class with 392 profile losses and 51 gains. Searching all roles
gives 1,797 trials with 560 losses and 64 gains. These overlap.

## Restore one missing query mark

Replace one extra pick at a time with each missing original in turn.
Average over missing marks and over all extra picks per clip, keeping
complete cases unchanged. Contributions retain original trial weights.
Robust replacements contribute +2.54 points for lag and +1.87 for
profile. Unlinked replacements contribute +0.80 and +0.89 points,
ambiguous ones +0.96 and +0.06. February 7 alone contributes +1.89
points of the robust profile change. It nearly vanishes without that
day. No unique pairing of missing and selected peaks is known.
A new test needs independently marked interleaved trains on other
dates with confirmed recording clocks.

## Replay

[Plan](id-audioblindorigin-plan.md) · [Code](id_audioblindorigin.py) · [Peak positions by ordinal only](id-audioblindorigin-picks.csv) · [Coverage](id-audioblindorigin-coverage.csv) · [Decision changes](id-audioblindorigin-decisions.csv) · [Single-pick repairs](id-audioblindorigin-repairs.csv)

The replay verifies all blind scores, #2144 clock counts, optimal
sets in markambiguity 4db5d7aeb and aligned samples via pcmshort
99ebd0950. Inputs include audioblindpulse 55cb16dfe, the Dominica
Sperm Whale Project materials via Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues)
and Paradise et al. [S07](../SOURCES.md#s07-wham-clips). Pick order
is chronological within a crop. No sample positions are exported. Use the [main inputs](id-audiolink.md#scope-and-replay) and the [two pinned tables for PCM runs and alternative marks](id-audiosharedref.md) under `../inputs/`.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioblindorigin.py ../inputs
```
