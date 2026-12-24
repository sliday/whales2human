# T02 · Does a fast opening predict a sixth click?

After the [attribution correction](#attribution-correction-after-review--2026-12-23), the adjustment still lost on 205 cases.

In the original run, at the fourth click of a role 1 series, a fast
opening from another role gave little reason to raise the forecast.
**4 of 43** reached six clicks after fast openings, compared with
**18 of 164** after slower ones. The fixed adjustment made forecasts
worse on four dates and better on three. Retire this adjustment.

This exploratory reanalysis by @dKosarevsky with Codex uses
[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues).
Unlike [T-11](overlap.md), it includes series ending at the forecast
click. The [plan](../../experiments/sixth-opening-plan.md) was frozen in
`c99a5b2`. No threshold changes or earlier scores.

## What was predictable?

Leave each date out. Find 15 similar prefixes on other dates using
the wearer's first three gaps and time since the other start.
Use their fraction reaching six, then raise it by ten percentage
points for an opening under 150 ms or lower it otherwise. The
rotation uses the previous cue in the recording, wrapping at the
start. It changes only 32 labels, so it is a weak control.
Mean squared probability error (Brier loss) is better when smaller.

| Date | Six or more / eligible | Baseline | Adjusted | Rotated |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 1/8 | .07222 | .08556 | .08556 |
| 2014-04-24 | 0/5 | .00356 | 0 | 0 |
| 2014-04-29 | 0/2 | .00889 | .00556 | .02722 |
| 2015-03-02 | 13/117 | .09212 | .10302 | .09684 |
| 2015-03-19 | 4/12 | .28704 | .28565 | .28565 |
| 2015-03-26 | 4/54 | .06140 | .06350 | .06029 |
| 2015-03-31 | 0/9 | .03111 | .05605 | .05802 |
| Equal dates | 22/207 | .07948 | .08562 | .08765 |

Omitting any date's score leaves an increase of .00301–.00776
(.00535 without March 2, keeping folds fixed). The .00204 gain
over rotation falls short of .005 and changes sign under omission.
These are sensitivity ranges. Seven reused dates cannot establish
independent replication. Removing 17 pairs with marks within 2 ms
and refitting gives .07215, .07921 and .08146 respectively.

Of 860 role-1 rows, one lacked four clicks, 598 lacked another
marked onset within the preceding second and 54 lacked an available
second click from the latest such onset. All scored rows have a
count label. There were 207 distinct cue rows in 38 recordings on
one tag per date. For example, CSV line 3148 opened at 104 ms.
The forecast for 3147 rose from .133 to .233, yet it ended at four.
A separate SQLite self-join ranked preceding starts by descending
time before filtering on click two and matched every B/A line and
outcome. This checks selection on the same annotations.

The outcome is the annotated length. Partial coverage, echoes,
disputed identities, movement and shared activity remain unresolved.
Local roles and recorder times cannot establish direct arrival or
hearing. B may already have decided its length. Test new synchronized
tags with independently attributed pulses and verified complete calls
before drawing conclusions about listeners.

## Attribution correction after review · 2026-12-23

The original single-view rule left two March 31 B rows also
credited to role 1 on a different tag. S01 lines 2379/2093 and
2547/2259 differ by at most 0.0265 and 0.0156 ms per gap respectively.
We cannot tell which tag wearer produced either series. The revised
analysis excludes both scored B rows before training, evaluation
and cue rotation. Alternate tags enter only the attribution screen.

One negative outcome leaves each group. The corrected rates are
**4/42 and 18/163** across 205 cases in 36 recordings. Refitting
the 15 neighbors in each fold changes March 2 and March 26 as well
as March 31. All three April dates and March 19 are unchanged.

| Refit | Six or more / eligible | Baseline | Adjusted | Rotated |
| --- | ---: | ---: | ---: | ---: |
| 2015-03-02 | 13/117 | .09219 | .10317 | .09684 |
| 2015-03-26 | 4/54 | .05893 | .06333 | .06062 |
| 2015-03-31 | 0/7 | .02921 | .05286 | .05540 |
| Equal dates | 22/205 | .07886 | .08516 | .08733 |

The adjustment still loses to baseline by .00630 (date omission
range .00341–.00794). The rebuilt rotation changes 32 cues. Both
disputed rows already failed the proximity screen, so its 190 cases
and scores remain unchanged. A separate decimal-time match and
distance calculation reproduced both exclusions and all three means.

## Replay

Download the linked S01 sperm-whale-dialogues.csv outside the checkout.
Run `python3 -I experiments/sixth_opening.py ../sperm-whale-dialogues.csv`.
The script verifies the hash. Each case prints recording, B and A
CSV lines (header is line 1), outcome and all three probabilities,
first for all pairs and then for the 2 ms check. After printing dual
credits the script repeats both fits without them. No manual scoring.
