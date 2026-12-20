# Does a fast opening predict more movement by the tag wearer?

Exploratory plan · @DenisSamilton with OpenAI Codex · 2026-12-20

Follow [W02](../discoveries/dive.md) and [F02](../theories/failed/descent-command.md).
A fast opening might mark a coordinated burst of activity. A rival is that the
animals are already active together, for example during a shared dive. Test
short-term fluctuations in acceleration, distinct from the depth and orientation
endpoints of [#1](https://github.com/DenisSergeevitch/whales2human/pull/1),
[#2](https://github.com/DenisSergeevitch/whales2human/pull/2),
[#13](https://github.com/DenisSergeevitch/whales2human/pull/13) and
[#14](https://github.com/DenisSergeevitch/whales2human/pull/14).
The dates overlap. Before this commit I saw launch results, related PRs,
dialogue counts including overlap and approximate cue support after thinning,
and tag field names and shapes. I have not scored acceleration outcomes.

## Freeze the sample

- Use [S01](../SOURCES.md#s01-dominica-dialogues) and
  [S06 v2](../SOURCES.md#s06-depth-and-posture), pinned in
  [inputs.sha256](inputs.sha256). Take the alphabetically first W02 tag on each
  development date (106a, 114b, 119a, 061b, 078a, 085a, 090a). One clock and
  one potential recipient per date. Omit all six spent dates. No new encounters.
- Follow S01's acoustic assignment, role 1 is the wearer. Forecast at the
  fifth arrival of an annotated other role (>1), regardless of later clicks.
  Fast means the first four positive intervals sum to **under 0.5 s**.
  Reject any competing mark within 5 ms of these clicks through click five,
  or an earlier possible copy on this tag (starts within 1 s, first four gaps
  all within 2 ms, both fifths available). Never infer silence or a named sender.
  Check a stricter subset with no other annotated clicks from 0.5 s before
  onset through click five. A recorder cannot verify hearing or direct paths.
- In fifth-arrival order (CSV row breaks ties), take the first clean cue then
  wait at least 12 s between accepted fifths to prevent shared outcome samples.
  Count missing coverage separately without replacing these cues. Use W02's
  release cuts and 10 Hz indices, floor seconds times ten. Require complete
  finite windows including ±0.5 s timing checks and positive variation.

## Two forecasts

Activity is the population standard deviation of the length of the three-axis
acceleration vector (`A`) over 100 samples. It can reflect waves or tag movement.
It cannot identify a fluke stroke. Predict its natural log in the ten seconds
starting one second after click five. Use half-open windows throughout.

1. Leave one date out. Fit ridge regression on all eligible openings on the
   remaining dates, equal weight per event, training means and population
   scales, unpenalized intercept, penalty 10 on standardized slopes in summed
   squared loss. Features ending one second before click one are log activity
   in each of the two preceding 10 s windows, mean depth and pitch in each
   of the last two 5 s windows, and counts of wearer and other annotated
   starts in the last 20 s. These represent movement, vertical trends and
   shared vocal activity. Sender motion is unknown.
2. On fast openings only, multiply that prediction on the original scale by
   **1.25**. This is a deliberately substantial test size, chosen here. Also
   check whether simply learning the fast coefficient (one extra standardized
   binary input, same ridge) helps. This diagnostic cannot rescue the fixed rule.

## Decision and attempts to disprove

Primary gain is baseline minus adjusted mean squared log error **on fast
openings**, averaged equally across dates with fast cues. Also show all-cue
error, the number helped and every fast miss by S01 row. Require ≥20 fast
cues across ≥4 dates and ≥20 slower cues. Below that, report insufficient
support. With support, zero or negative gain retires the fixed forecast here.
For a candidate require ≥0.01 gain, positive after dropping each date and
refitting, and a one-sided rotation tail ≤0.05. Otherwise a positive score is
inconclusive. Report all whole-date sign flips as a descriptive uncertainty
check, given few dates and shared training.

- Compare with 9,999 independent sets of circular shifts of fast labels among
  retained cues in each fixed 300 s tag-time block (including identity, seed
  20261220, add one to numerator and denominator). Keep ordinary sequences
  and local prevalence. Count movable cues.
- Check for activity already increasing. Rescore fixed predictions where
  recent pre-call activity was at most 1.25 times the previous window. Also
  shift all sensor windows ±5 samples and refit, and score the stricter
  attribution subset with the original forecasts. Require positive gain in
  all these checks for a candidate.
- Independently reconstruct the selection and key score from the originals.
  A reproducible failure here leaves smaller effects and other movements open.

Planned replay with NumPy and SciPy, using the [input layout](README.md).

```sh
python3 -I experiments/acceleration.py "$D" --events
```

## Pre-score annotation check

After [the original plan](https://github.com/DenisSamilton/whales2human/commit/ff2f2eb5e5f0255ab69c5a6fb05c47f8741c2bc2)
and before scoring, I found eight candidate openings with at least one
interval under 15 ms, including near-zero gaps in S01 rows 556 and 1671.
These could be duplicate marks or unresolved paths within a single row.
Keep the plan unchanged and also report the fixed forecast on retained
openings with all four gaps ≥15 ms, borrowing W01's lower bound. No replacements.

## After scoring · challenge the two positive subsets

The [first replay](https://github.com/DenisSamilton/whales2human/commit/a510861061b1e7542e90ba81921819a16ce1ea2d)
gave −0.029170 on 64 fast openings. The same rule gained +0.021266 on
48 isolated fast openings and +0.005529 on 42 without a prior rise over 25%.
Keep the negative primary verdict. On the **same data**, check each positive
subset for dependence on one date. Show its fast counts and gains by date,
omit each date in turn from training and evaluation, and repeat the planned
block rotations within each subset. Keep all available training rows on the
other dates and apply each restriction only at evaluation. A sign reversal
on deletion or a rotation tail above 0.05 would weaken the subset result.
This exploratory diagnostic cannot confirm a new rule.
