# T02 · Does another start delay the tag wearer?

2026-12-20 · @sliday with Codex · exploratory

We expect a whale to postpone its next coda if another whale starts shortly before the expected beat.
The rival explanation is that both follow a common pace and we select an overdue return.
We know [W03](../discoveries/paired-starts.md), the [overlap test](../theories/failed/overlap.md)
and the shortage of starts after calls in [#124](https://github.com/DenisSergeevitch/whales2human/pull/124).
We read [#108](https://github.com/DenisSergeevitch/whales2human/pull/108) on early starts
and [#19](https://github.com/DenisSergeevitch/whales2human/pull/19) on time since entry.
We will test a delay beyond the projected beat on the wearer's own recorder.
We know prior T01 results, role and pulse coverage, and candidate counts for a different three-call test.
We have not scored this rule. The older catalogue lacks start times.

## Before the return

- Use the [S19A](../SOURCES.md#s19a-retagged-deployment) annotations and [S06](../SOURCES.md#s06-depth-and-posture) movement.
  Select one tag per date. Use the seven development tags from the spectral test
  (106a, 114b, 119b, 061b, 078a, 085a, 090a).
  Check 091a, 097a, 100b, 103a, 115b, 133a, 134a separately with the frozen rule.
  These dates include the spent S01 dates. They cannot confirm discovery.
- Within each tag and REC sort by start, then CSV row with header as row one.
  B is the wearer (Focal 1 and Whale 1). A is any explicit nonwearer (Focal 0 and Whale other than 1).
  Use the previous and current consecutive B starts, even if other roles intervene.
  Never bridge a disputed B. Reject equal-length wearer credits on different tags of the same date
  with all gaps within 2 ms, including equality. Require valid complete positive gaps on both B calls.
  Reject tied starts on them. Do not select the outcome by its rhythm.
- Let P be the latest interval between B starts. Require 2–8 s inclusive.
  Project beat E = current B start + P. Decide at D = E − 0.5 s.
  Require both B calls to end before D. Exclude a B return at or before D as already underway.
  Reject ambiguous roles or tied starts between the previous B and D inclusive.
  Count an A start in (E − 2 s, D] as a cue. No later click of A is needed.
  No cue means no such mark in this table. It cannot establish silence.
- Condition on the next B start in the same REC within eight seconds after D.
  Count missing follow-up by cue. Reject a disputed or tied target. Do not skip ahead.
  Count a delay if this return is at least 0.5 s after E. Score one forecast per return.
  Report exclusions, raw delay counts and source rows, including misses.

## Prediction and challenge

Train a logistic baseline on all other development dates for each held-out date.
For later dates train once on the seven development dates.
Use an intercept and these continuous inputs in seconds or original sensor units.

- P, P squared, current B duration and click count, previous B duration.
- Number of B and A starts in (E − 12 s, E − 2 s] within this REC.
  Include the age at E − 2 s of the most recent A there, or 10 s if absent.
- Depth, pitch and their two-second changes at the last sensor sample at or before E − 2 s.
  Use the tag frequency, the spectral test release limits and complete finite windows.

Standardize by the training mean and population SD. Replace zero SD with one.
Use the sum of logistic losses plus 2.5 times the sum of squared slopes.
For the update double the baseline odds of a delay on a cue. Keep all other probabilities fixed.
Use mean squared probability error (Brier score) within each date and give each scored date equal weight.
Compare with the training delay fraction as a basic check.

Require at least 30 cued forecasts across at least five cued dates for a decision on each set.
With that support retire the update if the mean saving is nonpositive.
Require savings of at least .005, positive savings after any date omission,
and a one-sided whole-date sign reversal fraction at most .05 to retain a candidate.
For a timing control rotate the cues in order inside each tag and REC, keeping predictions fixed.
Use every possible cyclic offset per group to compute expected savings.
Require more saving than this control. Treat weak gains or missing support as inconclusive.
Report a development refit without the busiest date.

Check source attribution separately. Take the last cue per forecast.
Use the median of at least three pulse intervals within the first five clicks, excluding missing,
nonpositive and sentinel 65535 values. Require three readings within 0.10 ms of that median.
Require A and current B to differ by more than 0.20 ms. Require the returning B within 0.10 ms of current B.
Treat this as a retrospective sensitivity check. These thresholds do not identify a whale.
Report whether any saving survives this check. Do not infer receipt, causation or communication.

Run `.venv/bin/python -I experiments/late_return.py "$D" --details` with the versioned inputs.
Inspect the date scores and compare individual cases against a separate implementation.
Keep the later outcomes separate from development. Change no threshold after scoring.

## Development result and further checks

We saved the rule at `0ca0cdc`. On 460 returns we got 15/79 late after a cue and 105/381 otherwise.
Doubling the odds raised mean error from .215689 to .221626. Each of six cued dates lost.
The training fraction (.208964) beat the baseline. We lacked follow-up on 13 cued occasions.
We have not used later scores to choose this analysis.

We will keep the primary score and diagnose two risks before we interpret it.
These checks are exploratory and do not rescue the original rule.

1. **Overcorrection.** At a cue, move the baseline probability p a fraction w toward one.
   For all w in (0,1], the mean saving is 2w times the mean of (y − p)(1 − p)
   minus w² times the mean of (1 − p)². Set both terms to zero without a cue.
   Average within date first. Report both coefficients for the baseline and the training fraction.
   A nonpositive linear term rules out any gain for this family on this sample.
2. **Missing follow-up.** Keep the original fits. Add the unscored decisions after the sensor check,
   including disputed returns, to the evaluation denominator. Set each missing cued outcome to zero,
   then to one. These bound the saving from doubling the odds on these decisions.
   A missing uncued outcome cannot change the paired loss difference.
   This cannot address unmarked calls that change the history itself.

Report the later check in its own column. Keep pulse checks retrospective.

## Can we verify the apparent replies on another tag?

The development saving ranged from −.006014 to −.002609 across the missing-return extremes.
The later saving was −.000561. Only seven later cues on three dates qualified.
Two cases passed the pulse screen, both late on 091a.
A separate feasibility check found reciprocal labels on a few sequences of three disjoint calls,
including 090a and 091a. We do not know the overlap with our eligible cases.

Test the source interpretation of **all** scored cues with a companion tag, including development.
This is a retrospective audit. Do not select by the error or use these data to refit.

- Use the full time series per tag on that date. Compare starts in integer nanoseconds.
  Remove primary marks from the previous B through the target B inclusive before estimating the offset.
  Bin all remaining companion minus primary start differences to nearest second, ties to even.
  Count pairs unique at both ends within each bin. Require a unique maximum with at least five pairs.
  Use the median difference in that bin as the offset. Report failures.
- Restore the omitted rows. Require a unique start in both directions within 200 ms after alignment.
  Require nonwearer, wearer, nonwearer on the companion for current B, last A and returning B.
  Check the previous B separately. Count each forecast once even with two possible companions.
  Use no click gaps, pulse widths or role numbers to match times.
- For reciprocal triples compare click counts and all gaps (within 2 ms) as a check on the match.
  Report the difference between the two tag offsets at each B and the offset at A.
  With direct paths and nearby tags, B should arrive relatively earlier on its own tag.
  A reversal challenges this interpretation. Clock drift and motion can also change the difference.
  Do not equate compatible times with proof of direction or hearing.

## Follow the pulse discrepancy

Both reciprocal triples fell below the delay threshold. Neither passed the pulse screen.
We saw unstable pulse readings on 3608 and 2688, and stable readings on the companion.
We also know about the two late pulse cases on 091a.

Keep the original screen and scores. Trace the five pulse readings at each reciprocal cue.
For a separate diagnostic, check the tag that credits its own wearer at each of the three starts.
Use the median pulse estimate above. Compare each value with the median on that tag's other recordings.
Use one value per eligible, undisputed wearer call. Exclude the entire REC under examination.
Require five reference calls and flag differences over 0.10 ms. Report absent references.
Show the same check for any other uniquely matched cue with wearer credit on the second tag.
These checks use later observations. They cannot change an earlier forecast or prove a caller label.
