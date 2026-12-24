# T02 · How much of the previous pace survives a pause?

2026-12-22 · @Nafarion with OpenAI Codex · exploratory, frozen before scoring.
[#1727](https://github.com/DenisSergeevitch/whales2human/pull/1727) used
the same [registered](../../tools/encounters.csv) development and spent
S19A encounters dm106,114,119,061,078,085,090,091,097,100,103,115,133,134.
It compared references at different ages. Here an abrupt switch must beat
a smooth loss of recency on identical consecutive calls. [#1542](../../theories/failed/pace-bracket.md)
tested intervening openings, not retention of whole coda pace. No new
holdout, hearing or second-whale claim. A tag gap may hide missed series.

## Common panel

Use [#1572](../../theories/current/caller-depth.md) context joined by CSV
line including header. Start with all Whale=1 S19A rows sorted by TsTo
then CSV line per Tag. Never bridge a rejected wearer row. Eligible rows
have Focal starting with 1, motion ok, dual_credit 0, depth present, a
four-digit IDN except 0000/9999, one alphabetic Unit, nonempty guy_coda_type
without NOISE, nClicks 3–41 and first n−1 ICI all positive. Seconds, no
propagation corrections. Depth bands <20, 20 to <40 and >=40 m.
Pace x is natural log of mean ICI. Target immediately follows an eligible
wearer series of same ID, named type and count, with strictly positive
pause g from last click (onset + summed intervals) to target onset.
Other roles unrestricted. This is conditional on target identity, type,
count and detection, not an operational detector. No REC restriction in
main analysis. For a same-record sensitivity use REC, restoring sw061b00
by unique S01 sw061b REC characters 7–9 within .0001 s of onset as in
[#1723](https://github.com/DenisSergeevitch/whales2human/pull/1723).
Do not claim continuous monitoring even there.

## Predictions

1. At target onset, predict log pace from previous p and median m of
at least two earlier eligible same ID/type/count x within tag ending
strictly before the previous onset. Earlier references may span other
types. Compare p, m, constant mixture, hard reset and smooth decay. Each
predicts m + w(p−m). Fixed mixtures w in 0,.25,.5,.75,1. Hard w=1 for
g<t and 0 otherwise. Smooth w=2^(-g/t). Both t grids 2,5,10,20,30,60,
120,300,600,1800,3600 seconds. Choose each family's lowest equal-date
mean absolute log error over other dates (omit adjacent dates too, tie
first listed), then score excluded day. No parameter choice on target.
Show pause strata <5, [5,15), [15,60), [60,300), >=300 s. Require hard
to reduce error >=5% against each smooth, mixture and p and have at least
four dates with observations on both sides of the chosen cut within day.
Check same restored record and depth band for previous and target.
2. At onset compare arithmetic mean of last k log paces for k=1..5.
Require five uninterrupted eligible matching prior series each separated
by positive pause, including to target. Same targets for all k. Also use
weights 1,.5,.25,.125,.0625 from most recent, normalized. Compare absolute
error. Select among k on other nonadjacent dates as above. Require >=5%
reduction vs last only by selected k. Check same REC across all six.
3. At previous end predict a jump by factor >=1.15 either way at the
next matching consecutive wearer series. Same eligible cases as (1)
but require >=5 clicks. No target pause or depth as predictors. Brier
loss. Compare ridge linear probability scores clipped to [0,1]. Fit on
all nonadjacent other dates with each day total weight one. Unpenalized
intercept, slope penalty .5 times sum of squared slopes added to weighted
sum of squared errors. Standardize each predictor by training weighted
population mean and SD, zero SD uses 1. Baseline predictors p, p−m,
|p−m|, nClicks, previous depth band index 0/1/2 and indicators for
1+1+3 and 5R1. Add log(mean last two gaps / mean remaining gaps) and
its absolute deviation from the median of that contrast in the same
earlier series defining m. Require >=5% lower loss. Also report constant
training date-mean prevalence and same-REC scores. Timing from annotation
ends is retrospective. Last click recognition online is untested.

## Evaluation

First 10 eligible targets per tag per pause stratum for (1), first 20
per tag for (2) and (3) independent of outcome. Sensitivities restrict
these scored rows without tuning again. Equal weight per date. Require
>=4 test dates, positive gain after every single test-day deletion using
fixed predictions and upper fraction <=.025 for all date-wise gain sign
flips (inclusive, paired, descriptive only) for a lead. No support means
inconclusive. Repeated days and windows can share animals. Reproduce
with python3 -I run.py DIR > OUT and python3 -I check.py DIR OUT.
Independently reconstruct case keys, outcomes and score comparisons.

## Implementation note after reset scores and before memory/jump scores

The selected hard cutoff was 60 seconds in 12 folds yet lost overall.
For the ridge calculation treat SD below 1e−12 as numerical zero.
For jump end features, earlier contrasts use precisely the same earlier
completed calls as m. Report Brier loss against prevalence and baseline.
Also evaluate hard vs smooth and last in the prespecified >=60 s subset
with existing predictions to check whether the overall loss is masking
long-pause performance. Count how many cross REC boundaries. No refitting.

## After all three primary scores

The hard rule lost, every memory fold chose k=1 and only 7/279 marked
jumps remained. Check cap bias with all qualifying cases and full
refitting (same date weights). Also fit on main capped memory data an
alternative to averaging, p + b*(p−previous log pace), with b selected
from 0, −.5, −.25, .25, .5 by the same training rule. Positive values
extrapolate drift. As a post-score timing diagnostic compare last-only
errors over reset strata inside the same REC and depth using the original
cap. Keep strata fixed. No extra outcome thresholds or behavioral claims.

## After the same-record check

Last-only error rose across pause bins but the contributing days differed.
Use fixed primary cases to compare each longer stratum with <5 seconds,
only inside identical tag, restored REC, depth band, ID, type and count.
Both transitions must themselves stay within that REC and band. Average
absolute last-only error within stratum and cell, then differences equally
by cell within date and equally across dates. Report available cells and
days including zero, and whether deleting any date changes direction.
Descriptive support check only.

## After paired comparison

All eight days favored shorter gaps for the first contrast. Recount it
independently and repeat with no cap and with exactly one case per cell
and stratum (first eligible by onset). Check dependence on the dominant
named type by dropping 1+1+3, and sensitivity to unusually large errors
by clipping each absolute log error at log(1.15), the jump definition.
Use the same date and cell aggregation. No threshold search.

## Direction check after sensitivity

Rapid runs may simply have stable pace. On uninterrupted three-call windows
within one cell (same tag/REC/depth/ID/type/count for every mark), require
the latter two transitions to be eligible in the uncapped reset panel
and both pauses below 15 s. Take those with one gap <5 s and one >=5 s.
Compare absolute log changes across those two gaps within each triple.
Report both directions separately and pooled, equal means per cell then
per day. Also keep greedy non-overlapping triples in start order per tag.
A shorter-gap advantage confined to one order suggests run position.
As a check for mathematical coupling to the preceding duration, regroup
the uncapped two-call cases by start-to-start time instead of end-to-start
time, using the same boundaries, dropping intervals >=15 s.
