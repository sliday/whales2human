# Plan: does a whale's own coda forecast its own turn? (caller-own-turn)

Owner: @aklto, with Claude Code (Opus 5.5). Written and committed **before** any
score in this study was computed. Lane: Stage 3, Caller.

## Progress check this study could pass

**Stage 3 (Caller), check "held"**, currently at level 1 (found only). It passes
only if the rule below, frozen on the development dates, beats the rival on the
held-out dates under every threshold in [Pass rule](#pass-rule). Any other
result leaves the bar unchanged. The held-out dates are reused in other studies
but were not used to choose this rule (see [Data already seen](#data-already-seen)),
so a pass would be "held" on unseen-for-this-rule dates, not "transferred".

## Question

When the tag wearer itself starts a coda, does it turn more (net heading change
over the next 10 s) than its own prior motion, posture, depth, calling history
and the bout's activity predict?

- **Acoustic distinction.** A coda credited to the wearer (S19A `Focal` = 1)
  starting in (t − 5, t]. Two candidate cues, chosen between on development
  dates only (below):
  - **C1** any own coda start in (t − 5, t];
  - **C2** an own coda in (t − 5, t] with a W02 fast opening (≥ 5 clicks and
    ICI1 + ICI2 + ICI3 + ICI4 < 0.5 s).
- **Caller = recipient of the forecast.** The wearer itself. Behaviour: net
  absolute heading change.
- **Prediction time** t, on a 5 s grid. **Horizon** 10 s.
- **Expected direction.** Positive: more turning after an own coda than the
  rival predicts. Reason given before scoring: sperm whales roll and turn during
  social, vocal periods at the surface, and [heard-call](../theories/current/heard-call.md)
  reported more body-axis swing around the wearer's own codas than at matched
  times (66.7% after, 68.4% before; all 14 dates). Because the "before" value is
  as high as the "after" one, the honest prior is that most of this is ongoing
  restlessness, which the rival already contains. The test is whether anything
  is left.
- **C2 reason.** W02 ties a fast opening to the caller's next long dive; a
  whale about to leave may reorient first.

## Data

- S19A retagged table (`retag.csv`, SHA-256 `17b37605…069856`, pinned in the
  script): `Tag`, `TsTo` (s since tag-on), `Focal`, `nClicks`, `ICI1–4`.
- S06 v2 prh files (Jacobs et al.): `head`, `pitch`, `roll`, `p`, `fs`, each
  SHA-256 pinned in the script (from `experiments/inputs.sha256`, plus
  `sw16_134aprh13.mat` `c325460e…c7741d`). Release cuts as in
  `experiments/heard_coda_surfacing.py` (30 s before the release flag on
  078a, 106a, 106b, 119a, 119b).
- Tags enter if they have ≥ 1 own coda and a unique prh file.

### Split (by date; every tag of a date stays in one split)

| Split | Dates | Tags |
| --- | --- | --- |
| Development | 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26, 2015-03-31 | 106a/b, 114a/b, 119a/b, 061b, 078a/b/c, 085a, 090a/b |
| Held out | 2015-04-01, 2015-04-07, 2015-04-10, 2016-04-12, 2016-04-24, 2016-05-12, 2016-05-13 | 091a/b, 097a, 100a/b, 103a, 115b, 133a/b, 134a |

The development dates are those of
[experiments/README](README.md#which-recordings-count). Whales may recur
across years (S19A `Name`); the script prints names per split, and a
sensitivity drops held-out tags whose `Name` appears on a development tag.

### Data already seen

All 14 dates have been used by other studies, including my own
`surface-opening-departure` (W02 own surface codas → departure), W02 later
dates, F04 and heard-call (own codas go with more swing, before and after,
pooled over all dates). No result of *this* rule (own coda → next-10 s net
heading change beyond the rival) has been computed on any date. The held-out
dates were not used to pick the cue, features, horizon or thresholds.

## Points (units)

- Coverage is causal: t qualifies if any S19A coda (any credit) starts in
  (t − 60, t] on that tag. Grid t = multiples of 5 s.
- Sensor data needed over (t − 20, t + 10]; skip t if any |pitch| > 60° there
  (heading undefined near vertical) or any value is missing.
- Heading at time u is the circular mean of `head` over (u − 1, u].
  Outcome **Y** = |wrap(h(t + 10) − h(t))| in degrees (0–180).
- Points overlap (10 s outcome, 5 s grid). The date is the scoring unit; the
  null moves whole own-coda trains within a tag.

## Rival model (fixed)

Ordinary least squares (ridge 1e-3, standardised on training rows) of Y on:
prior turn |wrap(h(t) − h(t − 10))|, earlier turn |wrap(h(t − 10) − h(t − 20))|,
depth at t, vertical speed over (t − 5, t], mean pitch over (t − 2, t], mean
|roll| over (t − 2, t], roll SD over (t − 10, t], activity (all coda starts in
(t − 60, t]), own calling history (own coda starts in (t − 60, t − 5]), and
log(1 + seconds since the first coda of the current bout, bouts split at
gaps > 60 s) as elapsed time. The cue model adds one binary cue column.

## Development selection (development dates only)

Leave-one-development-date-out MSE gain (rival MSE − cue MSE) for C1 and C2,
averaged over dates with ≥ 5 cue-positive points. Freeze the candidate with the
larger mean gain. If neither is positive, freeze C1 anyway (pre-declared
default) and report that the development data did not support it. The chosen
cue and the coefficients fitted on **all** development points are printed and
committed before the held-out run.

## Held-out test

Score the frozen development-fitted rival and rival + cue models, unchanged,
on each held-out date. Gain_d = MSE_rival − MSE_cue on date d. A date is scored
if it has ≥ 5 cue-positive points.

### Pass rule

**HELD** only if all hold:

1. at least 3 scored held-out dates;
2. equal-date mean gain > 0 and positive on ≥ 2/3 of scored dates;
3. rotation null p ≤ 0.05: 999 draws, each circularly rotates the tag's own
   coda starts (with their fast/slow labels) over that tag's covered time
   (union of bouts extended by 60 s), recomputes the cue, the own-history
   feature and the activity count, and rescores with the frozen models;
4. the gain does not come from turning that had already started: a future
   placebo cue (own coda starting in (t + 10, t + 15]) in place of the real one,
   fitted on development and scored on the same held points, gives less than
   half the real held gain.

**NOT HELD** if mean gain ≤ 0 or rotation p > 0.20. Otherwise
**INCONCLUSIVE**. Fewer than 3 scored dates → **INCONCLUSIVE (too few dates)**.

### Sensitivities (reported, do not change the verdict)

- Leave-one-held-date-out deletion of the mean gain.
- One tag per date (the tag with most points).
- Drop held-out tags whose whale `Name` appears in development.
- Disputed credits: drop points whose cue coda has a heard (`Focal` = 0) coda
  starting within 1 s on the same tag.

## Strongest competing explanation

Ongoing restless social bouts: a whale that is already rolling and turning is
also the one calling. Prior turning, roll SD, own calling history, activity and
elapsed time are in the rival for this reason, and the placebo checks whether
the "effect" precedes the call. Two others: (a) sound production shaking the
tag and corrupting heading, which the 1 s averaging and the end of the cue
window at t (most codas last < 1.5 s) only partly address; (b) wrong credits
(Focal = 1 for another whale), which dilute the cue.

## Closest open PRs (searched titles and bodies for heading, turn, roll, own coda, caller, ascent, Stage 3)

- #567 (T-567): fast three-click tempo → *receiver's* concurrent banking and
  turning over 4 s; inconclusive. Different whale (listener), different outcome.
- #1572 (T-1572): one coda → the caller's *current* depth state. A state read,
  not the caller's next move.
- #1590 (T-1590, same owner): wearer's surface fast opening → time to the next
  30 m dive; inconclusive. Diving outcome, excluded from this lane.
- #576 (T-576): buzz length → heading–pitch forecast (buzz lane).
- #79 (T-79): another whale's coda and the wearer's next turn (listener).
- #1454, #1163, #32: roll forecasts after incoming codas or buzzes (listener or calf).

None tests the wearer's own coda against its own next heading change with a
development/held-out date split.

## Abstentions

No forecast at t without coverage, full sensor data, or with |pitch| > 60°.
These counts are printed per date.
