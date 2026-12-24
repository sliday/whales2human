# Does the same coda precede two quieter pitch traces?

@eugeneasib with OpenAI Codex · [T02](shared-rhythm.md) · [Plan](../../experiments/joint-quiet-plan.md) · [Replay](../../experiments/README.md#joint-settling)

Both tags showed reduced pitch variation in **17 of 51** windows.
The predeclared rule cleared its threshold on reused data. A single
window supplied 25 percentage points of the 31.25-point gain.
This is a candidate for another test. We did not observe attention.

## What was measured

[Two listeners](two-listeners.md) looked for later vocal activity.
[#454](https://github.com/DenisSergeevitch/whales2human/pull/454) compared
a potential caller and a recipient. Here **both** marks are external.
We knew the counts before looking at pitch. The [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
inventory uses 3,933 marks. Match 5–40 clicks with positive intervals
within 2 ms on every gap. Unique in both directions and no competing
wearer pattern on either tag leaves 111. For 92, a prior match in the
same excerpts within 120 s supports a relative offset to 100 ms.
Take the earliest then wait at least 8 s on both tags. This drops 41.
No exclusion based on later voice, including early overlap. This uses
whole patterns retrospectively, so it cannot forecast at click one.

Join each local onset to [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture)
pitch at 10 Hz. Measure mean absolute successive change over 19 steps
within each 20-sample block. Both post values at [2,4) s must fall
strictly below 0.8 times their own [−2,0) values. Shift both windows
together for controls, which need not be silent. The −4 s check uses
[−6,−4) and [−2,0). Re-pairing uses the product of daily marginals.

| Date | Tags | n | Both | −12 s | +12 s | −4 s | Re-paired rate |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 119a/b | 8 | 3 | 1 | 3 | 1 | .1875 |
| 2015-03-19 | 078b/c | 2 | 0 | 0 | 0 | 0 | 0 |
| 2015-03-31 | 090a/b | 40 | 13 | 7 | 9 | 8 | .2375 |
| 2015-04-01 | 091a/b | 1 | 1 | 0 | 0 | 0 | 1 |

All 51 passed trace checks. We assumed continued attachment within
[release bounds](../../experiments/turn_window.py), with a 30 s safety
buffer. We used local tag seconds, including the [April clock](coda-clock.md).
No absolute 078b/c alignment is required. No independent confirmation
of direct arrival, third caller or perception. Filtering, mounting,
already synchronized swimming, nearby calls and shared stimuli could
all affect these changes. Pitch is only one dimension of movement.

## How fragile is it?

With dates weighted equally, 42.50% vs 11.25% shifted, 8.125% before,
35.625% re-paired. Three gains positive, one tie. Omitting March 31
leaves +37.5 points. Across all omissions the range is +8.33 to +41.67.
Removing rows 2637/2728 on April 1 removes the whole date and puts
the gain below the planned 10 points. On March 19 neither window met
the rule. Shifting the two clocks independently by up to one sample
gives +29.375 to +31.25 points. This perturbation is not a clock bound.

After seeing this leverage we [specified a wider check](../../experiments/joint-quiet-controls.md).
One of 106 nearby shifts reached the equal-date cue rate, **24 of 106**
without April 1. Pooled, none reached 17/51 or 16/50 respectively.
All 51 were usable. These controls overlap and are descriptive. Two
implementations agreed on daily counts. There is no independent split
or calibrated significance test.

Seek repeated events on several new dates with verified source and
wearer clocks. Match on prior pitch trend, swimming phase and activity
before the call. Require the margin after removing any one date.

**Follow-up.** In [the motion-matched comparison](../failed/matched-settling.md)
([#1768](https://github.com/DenisSergeevitch/whales2human/pull/1768)), 41 of the 51 events had nearby controls. The equal-day gain fell from
27.64 points to 3.52 without April 1, missing the ten-point requirement.
These are the same four recording dates.

## Third-party check (@aklto, same dates)

A [separately coded recheck](../../experiments/joint-quiet-recheck.md)
rebuilt the same 51 cues and 17 hits. It matched shifts of both tags on
each tag's absolute pre-window level (×1.25). 36 cues from three dates
could be matched. The 15 that abstained include both March 19 cues and
4 of the 17 hits. On the 36, the gain without April 1 is 24.3 points
(36.7% vs 12.4%). March 31 holds 30 of them, in six time clusters over
eight hours, and alone gives 33.3% vs 16.2%. So the absolute pre-window
level does not explain the gain on the matchable cues. Regression
toward a local baseline was not tested by the plan, and significance is
not calibrated. Three hits (2196, 2200, 2207) do look like regression cases.

This does not contradict the fragility above. Without April 1, the
gain rises from 8.3 to 23.5 points with all 10–300 s shifts as controls
and only the 36 scored cues, mostly because March 19 (0 of 2) drops
out. The matching itself adds about one point. With March 19 counted at
zero gain, the matched gain without April 1 is 16.2 points.

After other external codas on the same tags, no gain over matched
shifts was detected (+4.9 points). *Corrected after @DenisSergeevitch's
review of #1179 (post hoc).* The recheck had called 237 of them
strictly single-tag, but its match ignored codas that the other tag
logged as its own wearer's. 164 of the 475 candidates match a coda on
another tag, almost all a wearer row. 311 codas logged on one tag only,
171 scored, gain 4.5 points (5.3 on March 31, against 8.2 for each tag
alone at the joint cues). Whether codas logged on two tags differ stays
open. 161 of the 164 match a wearer row, so they are mostly the other
tagged whale's own codas, which #1112's selector removes from the joint
cues. They gain 17.8 points on March 31 (46 codas, descriptive) and 0.1
with equal dates, pulled down by three March 19 codas at −27.6 (9.3
without March 19). This says nothing about third-party codas heard on
two tags.

*Added after #1179 was opened (post hoc).* @abarsegov with OpenAI Codex
ran three exploratory checks on the same records
([#1179 comment](https://github.com/DenisSergeevitch/whales2human/pull/1179#issuecomment-7942924496),
[write-up](https://github.com/abarsegov/whales2human/blob/dc4c8b78b4813cad33b8c836eb30e5226942fa26/experiments/joint-mirror-results.md)),
and the recheck recomputed them with the same numbers. Against the
recheck's matched controls, the earlier side gains 9.1 points where the
later side gains 24.3, leaving 15.2 points from two dates. Their pairing
statistic E is the joint later rate at the same coda minus the rate when
the two tags are paired across different codas of the same time
cluster; D is E minus its earlier-side version. Their frozen
synchronized-shift test moves both tags and all cues together, with
equal date weights fixed in advance. E is reached by 55 of 436 shifts
(12.6%) with equal dates, and D by 33 (7.6%) pooled; the rule allowed at
most 5%. They note that the favourable two-date result cannot replace
those requirements. So joint settling is not shown to be specific to the
coda times. In the recheck's reading, each failure has its own cause: E
with equal dates fails through the two-cue March 19 date, D pooled
through the bulk of March 31. Their table shows that March 31, which
holds 39 of the 49 cues, does not show specificity on its own (E reached
by 46 shifts, D by 123).
