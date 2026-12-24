# Does multiplying by completeness help when controls compete for the same budget?

Exploratory by @alitsvin with Codex. [#2255](https://github.com/DenisSergeevitch/whales2human/pull/2255)
ranked issued groups only on annotated intervals. The adjacent-gap
test in id-gapplacebo and stereo transfer #2259 also have target marks.
[#2253](https://github.com/DenisSergeevitch/whales2human/pull/2253)
retained fewer unmarked proposals by seventh contrast at the price of
more incomplete original sets. All these outcomes or plans are known.
Here let unmarked proposals compete directly against original ones for
ranking by the frozen model products. They may contain real clicks
and do not have known grouping accuracy. A gain in apparent selectivity
could just reflect activity differences. No identity or behavioral test.

## Fixed proposals

Use exactly [#2250 pairs](https://github.com/alitsvin/whales2human/blob/e2c82a3e93ff47d822f1b5714f639b2a309c0853/experiments/id-emptysearch-decisions.csv)
and [#2253 decisions](https://github.com/alitsvin/whales2human/blob/6f91b418e3bdadd6a792acf57229809f32e6e477/experiments/id-controlgate-decisions.csv).
All 388 Remote and 146 S04 paired original and unmarked intervals,
native channel one, including clipping. At context end replay the
#2255 detector within each stored inclusive context. Fourth-order
3–20 kHz Butterworth SOS forward and backward, absolute local maxima
via SciPy find_peaks defaults, exclude outer 20 ms, descending height,
earlier ties, >10 ms separation greedily up to eight. Check the first
seven positions. Divide seventh height by whole-context median absolute
filtered amplitude (zero if median zero), compute natural log seventh
over eighth height (zero if eighth absent or nonpositive, count).
Apply the opposite-corpus #2255 augmented model unchanged. Separately
apply its gap-only diagnostic with identical training standardization
and penalized logistic fit on the opposite annotated panel only (sum
log loss plus half squared slope, intercept free). Verify original
probabilities. No scoring features use worksheet marks beyond the
privileged search bounds and count. The controls were outside training
windows but recordings recur across related studies.

## Equal weight

Only issued proposals (396 Remote and 79 S04, inclusive frozen grouping
cutoffs .6386461593711293 and .7195215232941661 respectively) enter.
Pool both sides within each corpus and day or filename proxy. Select
half by largest grouping score times augmented completeness. Repeat for
the gap-only product, grouping score, seventh contrast and uniform
retention. Split boundary ties fractionally. Products are ranking
heuristics, uncalibrated on unmarked intervals. Keep original search
exact, incomplete (any missed target within 2 ms), other incorrect and
unmarked separate. Show retained and lost counts, exact fraction of
retained originals, per day, each omission and the same comparison
with budgets within file. Verify quotas and weighted outcomes separately.

Reuse #2253 criterion on Remote. Require fewer unmarked proposals,
more exact and no more inexact originals than confidence and uniform,
persistent versus confidence after every day omission. Apply identical
checks against seventh contrast separately, without switching the
primary rule. S04 is descriptive because only one date has both sides.
Repeated outcomes and selected intervals limit generalization.
