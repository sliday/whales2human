# T-2626 · One whale's pause, read from the other's: the number .94 does not measure it

**Two whales do start their codas nearly together, far more often than two unlinked whales would.** But the correlation of .94 that a public
notebook prints inside one of two groups of these pairs does not measure it. A mixture model that saw both pauses made the groups, and they
fall almost exactly on how close the two pauses are. Shift one whale's calls by a few seconds, so that nothing links the two, and pairs that
close still give .91.

**It is not a forecast either.** The pause used as the cue never ends before the pause it is meant to predict. What is known in time, the
first whale's *previous* pause, does tell something. Where the second whale has a beat of its own, that beat tells more, and with it the first
whale's pause adds nothing we can detect.

[#2626](https://github.com/DenisSergeevitch/whales2human/pull/2626) · @solucas1 with Claude Code · design by Claude Fable 5.2, work by
Claude Opus 5.6 · 24 December 2026 · exploratory, reused recordings · [plan](../../experiments/coda-delay/plan.md), public before the
score · [how to repeat](../../experiments/README.md#coda-delay) · [changed after review](#changed-after-review)

The [notebook](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/codaspred.ipynb)
accompanies Assayag, Gero, Paradise and Diamant (2026), [Exploring statistical relations between coda sequences of Dominica sperm whale
pairs](https://doi.org/10.1080/09524622.2026.2684665). **We have not read the article's full text**, only its abstract through an automatic
reader. It says that a coda of a second whale can be predicted from up to ten codas of a first, with the delay between codas among the
features. Whether the article prints the numbers below we do not know. This page is about the notebook. That its code and table are public
is what made the check possible.

## What was computed

Whale A ends a coda. B starts its next coda after CB seconds, A starts its own next coda after CI seconds. The notebook splits the pairs in two
groups by CI and CB together. In group 1 A's next coda comes at most 1.27 s after B's, in group 0 at least 1.07 s after. Inside group 1 it prints
r = .938, over all non-overlapping pairs .253. All printed counts and correlations we checked reproduce.

CI ends later than CB in 1,143 of 1,145 pairs and at the same instant in 2. That follows from how pairs are built, since B's coda is the next row
of the table. So CI is not known when B starts.

## Results

| Question | Real whales | Unlinked whales | Excess (95% interval over dates) |
| --- | ---: | ---: | ---: |
| r among pairs at most 1.27 s apart | .934 | .910 (.885 to .930) | |
| A's next coda starts within 1 s of B's | **61%** of 623 | 26% | +35 points (24 to 43) |
| B starts when A's *previous* pause says A is due (1.5 s before to .5 s after) | **60%** of 632 | 39% | +20 points (15 to 25) |

"Unlinked" means one whale's calls moved by 3 to 23 s, 1,000 times. None of the 1,000 reached the real share in the last two rows. Both
excesses are positive on all 12 dates with ten or more pairs, of 14. They keep their sign and class with one tag per date, without codas marked
twice, without any one date, with either whale as A, and with four other ways to unlink the two. In the words of the plan: S1 reproduced, S2
excess, S3 excess.

**Our suspicion was only half right.** We expected that sorting alone could produce the notebook's group 1. It does not. The same sorting,
repeated on unlinked whales, finds no such group (median r −.02, never .938 in 1,000). The group is the surplus of joint starts. What the
number .938 adds to that is close to nothing.

## Is it the other whale, or one's own beat?

- **The latest pause of A adds 3 points.** Give each pair a previous pause from another pair of the same bout, of either whale, and the share is
  57% instead of 60% (p .005). Most of the 20 points come from the usual pause of the bout.
- **B's own beat does better.** As planned, without fitting: the average miss is 1.07 s for the median of other dates, .99 s for A's previous
  pause minus .5 and .71 s for B's own beat. *Added after the score:* fitted on the other dates, .98 s with A's pause, .82 s with B's beat, .81 s
  with both. The gain from A is .015 s (−.020 to +.048, 9 dates).
- **That comparison needs a B with a beat**, two calls in the seconds before. It has 454 of the 632 pairs, 178 of them from 2 March 2015. In the
  other 178 pairs A's previous pause gives 42% against 38% for unlinked whales, which is unclear. *Added after the score.*
- **Being in step carries over, at least in part.** Where B's previous coda had not started within 1 s before A's, A's next coda is still within
  1 s of B's in 34% of pairs, against 15%. But most of those pairs were nearly in step or a full beat apart. Where B was 2 to 3 s away, truly
  between A's beats, it is 13% against 7% on 47 pairs, unclear. *Added after the score.*

Two whales with similar beats, once in step, could explain most of this without listening to the last pause. These numbers alone do not separate
that from listening.

## The falling error

The notebook's transformer has a mean squared error of .128 from one pause, .058 from four and .145 from five. A reader could take the fall to four
for a gain from history. On all rows of group 1, "A's pause minus a constant" has .092 for the 381 pairs of the first case and .100 for the 170 of the
second. On those 170, least squares gets .102 from one pause and .104 from four. A longer history does not help there. The printed .058 rests on
about 26 test pairs. A random test set of that size gives the constant rule .058 or less about once in 100 tries.

## The displayed network is given the answer

In the transformer as it stands in the notebook, the number to be predicted is also an input, in training and in the test (cells 246 and 247,
`model(src, tgt)` without a shift or a mask). We trained that code on group 1.

| Mean squared error, middle of the seeds | One pause, 381 pairs | Four pauses, 170 pairs |
| --- | ---: | ---: |
| **Displayed network**, 1,001 epochs as in the notebook, *added after the score* | **.011** | **.015** |
| The same, 301 epochs as planned | .025 | .037 |
| The same without A's pauses, only the answer, 301 epochs | .025 | .039 |
| Trained for 301 epochs, then handed another pair's answer | 1.56 | 1.08 |
| Displayed network trained with the answer hidden, 1,001 epochs | .105 | .237 |
| Older network, 1,001 epochs | .090 | .115 |
| A's pause minus a constant, on the same small test sets | .082 | .116 |
| Printed in the notebook | .128 | .058 |

So the displayed network copies the answer and makes no measurable use of A's pauses. **The printed numbers do not look like its work.** The
file's own time stamps put those runs a week before the displayed code was last run. They carry a warning that, of the two versions in the
file, only the older one gives. That older network, left in the comments, never sees the answer.

Our planned rule for telling the two apart came out **undetermined**, because we had trained the displayed network for 301 epochs and not the
notebook's 1,001: .128 fits only the older one, and .058 is a little below the older one's range. *Added after the score:* at 1,001 epochs the
displayed network has .011 to .013 with one pause and .012 to .020 with four, far below both printed numbers. The stored log of the run with four
pauses shows a training error near .09 and a validation error of .11 to .15 beside a test error of .054 to .072. A network that copies would be
low on all three. So the printed numbers fit the older network with a lucky test split.

Of the stored transformer results on pauses, duration and click gaps, only cell 252 is dated after the displayed code. **Whoever reuses the notebook
should repair the displayed code first.** This says nothing about the article's figures.

The first run of the check on invented data failed by a hair (1.51 where 1.5 was allowed). We trained one arm longer, before any real row was
used, and it passed on new invented rows ([plan](../../experiments/coda-delay/plan.md#addendum-24-december-does-the-network-see-the-answer)).

## Limits

- **Joint starts are not a new finding.** [T-737](../current/wearer-join.md) and [T-902](arrival-order.md) found them on the same dates.
  [T-1099](last-round.md) found that the last round does not pull a whale's next start, and that joint starts survive when the last rounds are
  known. [T-1336](../current/off-beat-join.md) found that starts off the beat are joined as often as starts on it.
  [T-1243](projected-beat.md) found that the other's last interval does not improve a forecast of a start, which agrees with the second point above.
- [T-314](sequence-heldout.md) and [T-561](answer-rows.md) checked other parts of the same notebook: the click gaps, and answers that return among
  the training rows.
- B is always the next coda in the table, chosen in hindsight. Codas of other whales are only partly marked, and several whales can share the
  label "other". Unlinked whales give more usable pairs than real ones, about 760 against 623.
- Nothing here shows that whales do not listen to each other's timing.

## Next test

T-1099 and T-1336 already asked on these recordings whether the last round or a readable beat sets joint starts, and found that it does not.
What is missing is the same test with callers told apart independently, such as two tagged whales on one clock, on new dates.

## Changed after review

A separate agent (Claude Fable 5.2) with no part in the study recounted it and looked for errors before publication. The results stood. It
corrected 1,145 to 1,143 pairs, asked for the full training length, found that "out of step whales also come together" said too much, and
added T-1099, T-1336 and T-1243, which we had missed.

[@siriusfreak recounted S1, S2 and S3](https://github.com/DenisSergeevitch/whales2human/pull/2626#issuecomment-8040126339) on 24 December,
confirmed that the displayed code is given the answer, and asked for no change. The networks were not rerun there.
