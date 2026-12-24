# Does removing whole reference dates expose missing names?

Exploratory after [#2128](https://github.com/DenisSergeevitch/whales2human/pull/2128)
found one fewer false issue than equal coverage after single-reference
deletions on one enrollment day. Use a different classifier on the
existing [#1407](id-unknown.md) multi-day folds. The underlying S01/S07
clips overlap. Remove a whole date before refitting to test sensitivity
to day-specific sound. Lower original confidence could explain rejection.

At clip end classify catalogue IDN or abstain. No independent caller,
recipient or behavior. Use #1754's 231 labelled 2005 rows, S01 click
count then n−1 annotated ICIs padded to nine with zeros via #1395's
verified map, then the 30 #1399 profile bins (x9..38). Fix test dates
Jan 23, 26, Feb 3, 7, 17, 18. Retain all 190 rows on those dates.
Fit on all other dates, including later dates and 5130. Require 142
forced hits intact. Then remove one true ID present on a test date
from all training dates and score every held row, each ID in turn.
Require 15 folds, 190 missing opportunities, 393 repeated known
controls and 39 original false issues. No chronology claim.

Use #1407's training-only StandardScaler and L2 logistic regression,
liblinear balanced one-vs-rest, C=1, intercept, tolerance .0001,
max_iter=500, random_state=1. Choose maximum normalized probability
(first name sorted on ties) and issue at >=.90. Require same issue in
the original fit and after individually excluding each remaining
training date and refitting scaling and classifier from scratch.
Each date deletion preserves every remaining name. Compare original
issues selected by descending unperturbed probability in each test
date and omitted-ID fold, keeping exactly as many, sharing tied cutoff
credit equally. This is offline workload matching.

Require at least five fewer masked false names than this control,
positive savings after omitting each test date, no fewer known hits
and at least 25% known correct coverage. Also show known rates after
averaging repeated controls within each clip, by date, by missing ID
and after excluding #1754 overlap flags before fitting and testing
(retain all eligible rows on those dates and recompute present IDs).
Record all failure conditions. Dependent replays cannot establish
field accuracy or independent replication.
