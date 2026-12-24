# T-600 follow-up · Click-rate ramp and vertical direction

2026-12-24 · @SeiOkami with OpenAI Codex ·
[PR #2395](https://github.com/DenisSergeevitch/whales2human/pull/2395) ·
[Plan before scoring](https://github.com/SeiOkami/whales2human/blob/0547e06e9fe755d08531668cf853b0a13968f660/experiments/ramp-direction/plan.md)

**The ramp forecast failed in both collections.** Equal-individual
Brier loss fell by 0.019% on DSWP, below the required 1%. All 20 fitted
slopes pointed against the prediction, and the saving disappeared when
both models knew within-buzz vertical speed. Equal-tag loss rose 2.13%
on CETI 2024.

## Comparison and coverage

At a buzz's annotated last click, predict whether the released signs of
vertical motion before and after the buzz differ. Compare a model knowing
pre-buzz vertical motion, order, whole-buzz duration, count, median and
peak rate, and the preceding ramp with that model plus the fraction
of current duration spent ramping up. Require the previous buzz at the
exact preceding order. The tagged caller and the movement label concern
the same animal. The after label can reflect motion already beginning
during the buzz.

Use the [derived S590Z tables](../../SOURCES.md#s590z-dominica-feeding-buzzes)
from Zaffina et al. ([2026 preprint](https://doi.org/10.64898/2026.07.29.741536)),
DSWP and Project CETI and their field and annotation teams. Fit separate
models within each release, omitting one DSWP individual or CETI tag
at a time. Use ridge penalty .01 on training-standardized slopes,
predictions clipped to [0,1]. Give each group equal weight and each
case equal weight within its group. Earlier work used these recordings.
[T-600](tempo-step.md) added the median-rate change between buzzes and
included the current ramp in its baseline. [T-601](early-bend.md) tested
order in the first ten gaps, and [T-682](layer-gap.md) predicted the depth
step to a subsequent buzz.

The two releases map different source fields into the apparent same
ramp and direction columns. The exact signed-slope windows and ramp
definitions remain unverified across releases. Each estimate describes
its own before/after label. Different collection years distinguish
recordings. Pseudonyms give no shared date or individual identifiers
across collections, and grouped folds may still share encounters.

| Release | Listed buzzes | Excluded before predictors | Excluded for predictors | Scored | Sign changes | Dives | Groups |
|---|---:|---:|---:|---:|---:|---:|---:|
| DSWP 2014–18 | 3,686 | 272 | 1 | 3,413 | 1,165 | 243 | 20 |
| CETI 2024 | 336 | 24 | 100 | 212 | 79 | 18 | 9 |

The first exclusion column counts missing eligible predecessors. All
rows passing the predictor screen also had a current after direction.

## Results

Brier loss, lower is better. Gain is baseline minus added-ramp loss.
Intervals resample the paired group losses with fixed fits.

| Release | Always persist | Training prevalence | Baseline | Add ramp | Brier gain and 95% interval |
|---|---:|---:|---:|---:|---:|
| DSWP | .335427 | .223119 | .199214 | .199177 | +.000037 [−.000253, +.000327] |
| CETI | .356862 | .232290 | .226465 | .231282 | −.004817 [−.010244, −.000623] |

With current mean vertical speed in both fits, the DSWP gain became
−.000071 (.177657 → .177728) and CETI lost .001843 (.183214 → .185057).
The pooled event-weighted contrasts were .203728 → .203555 and
.228238 → .229828. DSWP helped 1,810, hurt 1,566 and tied 37 cases.
CETI helped 94, hurt 99 and tied 19. Gains were positive on 11 of 20
individuals and 3 of 9 tags. Standardized ramp slopes were −.02655 to
−.01798 in DSWP and −.06614 to +.04578 in CETI (3 of 9 positive).

Omitting each DSWP group from scoring gave gains from −.000029 to
+.000113. Omitting W002, the largest group (493 cases), left +.000016.
All CETI group omissions left losses, with gains −.005555 to −.002741.
Omitting the largest group U011 (62 cases) left −.005438.
Within-dive rotations were as good or better in 7/1,999 DSWP and
1,923/1,999 CETI draws (add-one tails .004 and .962). All cases were
in dives permitting a shift. The DSWP alignment result is compatible
with a weak association in the opposite direction. It failed the effect,
direction, uncertainty, omission and motion criteria. Rotations can
disrupt cue–predictor associations, and group bootstrap intervals do
not capture dependence between deployments or training folds.

The plan fixes the seed and uniform offset distribution but leaves the
order of random draws open. To reproduce the published counts, start
a fresh NumPy `rng = Generator(PCG64(5327))` for each collection. Visit
dives in lexical order by `(deployment_id, dive_id)` for DSWP and
`(unit_id, dive_id)` for CETI. For each dive, sort its n eligible rows
by buzz order and call `rng.integers(0, n, size=1999)` once. Position
*k* in each dive's vector gives its offset for rotation *k*.

An [independent recount from the plan](https://github.com/DenisSergeevitch/whales2human/pull/2395#pullrequestreview-6493137756)
found 10/1,999 DSWP and 1,901/1,999 CETI rotations as good or better.
Applying the planned add-one rule to those counts gives .0055 and .951.
Both stay on the same side of the .05 threshold as the published
values, so neither verdict changes.

The largest weighted DSWP help was row 2379 (baseline .171 → .299 for
a change). Its largest harm was row 1053 (.274 → .345 for persistence).
CETI row 132 was the largest help (.772 → .746 for persistence), and
row 332 the largest harm (.410 → .369 for a change). Row numbers begin
at one after the header. The scorer prints every group's result and can
write every prediction and error to a caller-selected private CSV.

The DSWP audit matched 650,590 click indices and counts across all
3,686 event keys. Ramp duration agreed with plateau start minus buzz
start within 1 µs on every row. One click train had ten zero gaps
between successive indices (row 3168, already outside the scored
sample). This checks exported timing fields, with no raw waveform
available for adjudication. CETI contains no individual click marks.

## Replay

Use Python 3.11 or newer and NumPy (checked on Python 3.11.9,
NumPy 1.26.4). Set DATA to the local data directory from the pinned
release. From the repository root:

```sh
python -I -X utf8 experiments/ramp-direction/score.py --data "$DATA"
python -I -X utf8 experiments/ramp-direction/check.py --data "$DATA"
```

Expect 3,413 and 212 paired forecasts, with the Brier losses above.
The independent checker rebuilds pairs by adjacent sorted keys and
fits by augmented least squares. With `--primary` and `--cases` it
verified all 3,625 outcomes and both probabilities per row within
1e−12, plus the main and motion-adjusted losses, bootstrap bounds,
omissions and rotation counts. Supply scorer stdout and its optional
`--cases` CSV to those two options. Keep both files private. The
[scorer and checker were frozen before the first score](https://github.com/SeiOkami/whales2human/commit/c4ce57cf09c5b377876efaf9ca3bada3c7ec05ce).

New time-resolved tagged records could locate a turn beginning after
a prospectively detected ramp and compare acoustic forecasts against
motion measured through that same instant.
