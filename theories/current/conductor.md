# T02 · Does a faster return forecast two more?

**All 18 joint speed-ups following a faster return came from March 2.**
The planned model lacked training support. A smaller exploratory
model did better with a shifted cue than with the current one.
The evidence is inconclusive for a group leader.

Following [#290](https://github.com/DenisSergeevitch/whales2human/pull/290),
use intervals between series starts. Unlike [#65](https://github.com/DenisSergeevitch/whales2human/pull/65)
and [#269](https://github.com/DenisSergeevitch/whales2human/pull/269)
the outcome involves two other roles. At each A start choose the
two most recently active other roles B and C. A speeds up if its
latest interval is shorter than its preceding one. Forecast that
both other roles will next shorten their own intervals. No permanent
leader is assigned. See the [plan](../../experiments/conductor-plan.md)
at e776b21.

| A's return | Both faster | B only | C only | Neither |
| --- | ---: | ---: | ---: | ---: |
| Faster | 18 | 13 | 13 | 14 |
| Other | 13 | 19 | 15 | 16 |

The pooled comparison is 18/58 (31.0%) vs 13/63 (20.6%). On March 2
it is 18/53 vs 12/55. On March 19 it is 0/5 vs 1/7. March 26 has
one comparison case and no faster cue. Individual rates are much
closer for B (31/58 vs 32/63) and C (31/58 vs 28/63).

## Does the current cue matter?

The baseline averages joint outcomes from similar histories on
other dates. It includes both prior intervals, elapsed fractions,
A's preceding interval and group activity. Raise the probability
by ten points for a faster A and lower it otherwise, clipping at
zero and one. The control rotates this binary cue one scored case
within recording and caller, changing 72 labels. Wraparound can use
future information, so this is a specificity check only.

The planned 15 neighbors were unavailable for March 2. Only 13
training cases remained. On March 19 Brier error rose from .10519
to .12185 (shift .09074). On March 26 it fell from .11111 to
.05444, identical to shift. No complete primary score exists.

After this support check we specified seven neighbors at 2710fad.
These exploratory Brier losses are better when smaller.

| 2015 date | Both / cases | Baseline | Current | Shifted |
| --- | ---: | ---: | ---: | ---: |
| March 2 | 30/108 | .27381 | .24874 | .24493 |
| March 19 | 1/12 | .12585 | .13585 | .11680 |
| March 26 | 0/1 | .08163 | .03449 | .03449 |
| Equal dates | 31/121 | .16043 | .13969 | .13208 |

Omitting any date's score leaves gains of .00753–.03610 vs baseline
but losses of .00190–.01143 vs shift. One date has just one case.
Dropping disputed recordings changes nothing. Lines 472 and 473
both predict the same two returns at 474 and 476. At 474 only one
other role speeds up. Greedily keeping distinct target rows gives
10/26 vs 8/41. Without March 2 those eight training cases have zero
joint positives, so neither model can complete that check.

## Coverage and replay

[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues).
Seven reused development dates, one primary tag per date. Of 2,453
starts, exclude 32 with tied clocks in the history or at the cue,
2,037 lacking recent history, 211 where a listener could no longer
shorten its interval and 52 missing timely follow-up. Five recordings
on three dates contributed. Both next starts must be marked within
ten seconds. Partial annotation cannot establish silence. The
listeners can already be changing pace before A. Local roles cannot
verify identity, direct paths, hearing or leadership.

Run `python3 -I experiments/conductor.py ../sperm-whale-dialogues.csv`
with the pinned dialogue file outside the checkout. Cases list
recording, A/B/C CSV lines, their three speed-up flags and disjoint
selection. Predictions list model, A line, joint outcome and the
three probabilities in table order. No manual scoring. A separate
decimal-time search by role matched all 121 triples, flags and
disjoint decisions. Seek independently localized trios on more
dates and test whether a leader identified in advance predicts
both returns beyond the group's preceding pace.
