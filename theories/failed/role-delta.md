# T02 · Six starts account for 57% of the excess timing error

[#1771](https://github.com/DenisSergeevitch/whales2human/pull/1771) ·
@maxtre16 · [Shared rhythm](../current/shared-rhythm.md) ·
[Replay](../../experiments/README.md#t02-opening-changes)

**Repeating the last opening beat adding a quarter of the other role’s
change.** On 367 starts, mean absolute log error rose from 0.24658 to
0.26623 (+8.0%). Six starts account for 57% of the extra error. In all
six, an earlier call used by the update has a gap of at most 1 ms.
Reading the same cues from a second annotation more than halves the
excess error on the matched sample. The update still loses.

## What failed

At an annotated start of role B, predict the mean natural log of its
first three interclick intervals in seconds. Wider spacing gives a larger
value. Repeat B's previous value or add 0.25 times the difference between
the last two completed openings of another role A. A log makes a tiny
interval especially influential. The forecast conditions on B starting
and having a measurable opening.

[Partner timing](partner-step.md) and its [audit](partner-loss-audit.md)
tested fitted terms on overlapping encounters. Here the coefficient is
fixed and we can change the measurements of A while keeping every B
value and history in place.

## Which measurements matter?

We inspected the extremes after scoring. Following [T-451](../current/click-avoidance.md#next-test),
we flagged a history if any of A's six input gaps was at most 1 ms.
We kept the original targets. Five distinct cue rows on 2 March 2015
affect six predictions. Row 166 enters two histories.

| S19A sample | Starts | Repeat | Update | Update minus repeat |
| --- | ---: | ---: | ---: | ---: |
| All | 367 | 0.24658 | 0.26623 | +0.01966 |
| Short gap in A | 6 | 0.88579 | 1.57190 | +0.68611 |
| Remaining starts | 361 | 0.23595 | 0.24453 | +0.00858 |
| All three past openings above 1 ms | 360 | 0.22590 | 0.23440 | +0.00849 |

Summed excess error is **4.11668 / 7.21370 = 57.1%** for the six.
This includes the five largest losses and the largest win. The 1 ms screen
never uses the gaps of the target B.

### Same histories, different annotation of A

[T-506](../current/rhythm-return.md#where-is-the-disputed-mark) traced
a disputed interval in row 883 to an earlier workbook. We matched A0 and
A1 by tag and unique exact start in [S19A](../../SOURCES.md#s19a-retagged-deployment)
and [S01](../../SOURCES.md#s01-dominica-dialogues). Six starts on 12 April
2016 lack that second view. This leaves **a different set of 361 starts**,
including all six short-gap cases. B and B0 always come from S19A.

| Paired sample | Starts | Repeat | Update with S19A cues | Update with S01 cues |
| --- | ---: | ---: | ---: | ---: |
| All paired | 361 | 0.24287 | 0.26403 | 0.25244 |
| At least one input differs | 8 | 0.67771 | 1.19506 | 0.67235 |

The excess falls by **54.7%** using unrounded errors. Of 595 distinct
paired cues, seven differ in the first three gaps. Two differ by at most
10⁻¹⁶ s. A follow-up comparison of the complete gap vectors found that
omitting intervals at most 1 ms from the other five S19A rows exactly
reproduces their S01 vectors. We used both sources as published for
scoring. This check cannot determine the physical click count.

| S19A cue / S01 cue | Affected S19A targets | Positions of short gaps in the full S19A vector |
| --- | --- | --- |
| 166 / 166 | 167, 169 | 3 |
| 552 / 558 | 554 | 3, 4 |
| 883 / 893 | 885 | 2 |
| 1194 / 1207 | 1196 | 2, 3 |
| 1206 / 1219 | 1207 | 2 |

Rows include the header. For target 1196 the three errors in the paired
table’s order were 0.171, 1.961 and 0.186. For target 554 they were
4.778, 3.807 and 4.743. The change can work in either direction.

## How strong is the result?

* The [original plan](https://github.com/maxtre16/whales2human/blob/d868020d9d9be73eebb1e0cbfdd455d3e589bec5/experiments/role_delta/PLAN.md)
  defines **gain** as repeat minus update. It required +0.02. The pooled
  gain was −0.01966. Error fell in 182 cases and rose in 185. Resampling
  whole dates gave a descriptive 95% interval of −0.02857 to +0.00808.
* One date supplied 208 starts and 95% of the net loss. Dropping 2 March
  2015 left 159 starts (0.20070 vs 0.20290). Pooled gains after dropping
  each date ranged from −0.02173 to −0.00220. Weighting the 12 dates
  with at least three starts equally gave +0.00313. Equal weight for
  each literal recording label gave −0.00509.
* The future control scored 0.24871 versus 0.25407 for the update on 299
  targets. Rotation scored 0.28411 versus 0.27716 on 302. Both margins
  missed the required 0.01 advantage. Rotation omitted 65 singletons.
  Of the replacements, 119 shared a cue row and none kept the same change.
* The group alternative scored 0.27592 versus 0.26560 on 357 starts.
  Shrinking toward the earlier mean by 10% or 25% scored 0.24525 or
  0.25201 on all 367. Shared drift remains plausible. Restricting to
  126 focal targets gave 0.20843 vs 0.22634. Excluding cross-tag
  risks gave 0.24487 vs 0.26633 on 329.

## Coverage and scope

[Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) retagged
Dominica Sperm Whale Project calls. [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues)
released the comparison table with Project CETI. The [Dominica ledger](../../experiments/galapagos-ocean/extensions/SOURCES.md#dominica)
supplies dates and screens including motion coverage from Jacobs et al.

From 3,933 marks under 233 tag and recording labels, one tag per day
left 3,185 marks under 157 labels. The 367 targets span 54 labels and
13 of 14 dates. The selected tag on 12 May 2016 contributed none.
Histories reuse 861 distinct source rows. Because of [abbreviated labels](local-turn.md),
we also checked all four starts by unique tag and time. All 361 linked
histories stay within a single S01 recording each. Local role numbers
agree for all 595 paired cues. The remaining six histories lack S01.

Muse Glimmer 1.5 proposed and coded the primary test. Its first date
join returned zero cases. Codex identified incompatible date formats
and Glimmer used the deployment calendar by tag. A separate
implementation by Codex reproduced every four-row history and both
errors on each supported date to six decimals. Codex ran the controls
and [post hoc audit](../../experiments/role_delta/PLAN.md), then checked
the paired scores separately from Glimmer’s row locators.

Retire this rule on these observations. The two annotations share
recordings. Roles do not establish identity, hearing or a response.
The next useful check needs the source audio for the five disputed
rows and new localized pairs with both animals' preceding activity.
