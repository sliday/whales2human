# Does the other whale's change in feeding pace improve the next-start forecast?

T01 · @SeiOkami with OpenAI Codex · 23 December 2026 · exploratory

A feeding buzz is a rapid series of echolocation clicks associated with
a possible prey pursuit. Forecast whether wearer B starts a listed buzz
in the next 90 s, at a recorded minute boundary of separately tagged
wearer A. A buzz that followed a shorter wait than A's own recent
waits should raise B's immediate start probability. A longer wait should
lower it. Look for gain in both directions of the same pair. The rival
is ordinary persistence of each whale's own rhythm and common hunting
conditions, including deep dive stage, changes in depth and prey
availability. A phase-local reassignment tests whether the ordering of
A's innovations matters once broad hunting context is retained.

## Closest work and reuse

[T-127](../../theories/failed/search-time.md) adjusted B's forecast at
B's buzz end using the discrepancy between A's and B's prior waits.
Here the issue follows A, B's own wait is already running, and the
cue compares A's latest gap only with A's earlier gaps. Open
[#2003](https://github.com/DenisSergeevitch/whales2human/pull/2003)
concerns pace across depth-matched hunts. This study tests shorter
within-hunt departures from each animal's recent clock in both
directions. [#2066](https://github.com/DenisSergeevitch/whales2human/pull/2066)
tests buzz follow-up and [#2061](https://github.com/DenisSergeevitch/whales2human/pull/2061)
tests movement toward the companion's buzz depth.
[#1495](https://github.com/DenisSergeevitch/whales2human/pull/1495)
uses two-buzz spacing and partner persistence,
[#1914](https://github.com/DenisSergeevitch/whales2human/pull/1914)
compares lead and lag risk sets, and
[#1691](../../theories/failed/buzz-recipient-gate.md) tests a binary
partner cue gated by recent starts on B. Those designs and prior
results were known. No new scored rows have been inspected.
A signed update that beats its phase-local reassignment and the
joint history rival in both directions would distinguish this effect
from ordinary cue recency, own waiting time and broad shared stage
on these records.

Use the following spent groups. Include all ordered distinct-wearer
pairs within a group. Keep all tags and overnight records together.
Fit on the other two groups and score the omitted group once per
frozen setting. All three folds are exploratory. No fresh encounter
or inference to new pairs is claimed.

| Group | Clock dates | Tags |
| --- | --- | --- |
| 199 | 18–19 July 2005 | sw05_199a/b/c |
| 182 | 1–2 July 2017 | sw17_182a/b |
| 186 | 5–6 July 2017 | sw17_186a/b |

## Inputs, clocks and opportunity

Use the [S101B](../../SOURCES.md#s101b-buzz-tables) Data Sheet 1 ZIP
as buzz.zip (SHA-256
2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5).
Read only IsojunnoMiller_2018_btab.csv, with ind, sfromtot and
one-based data-row locators. Use all listed starts as wearer marks.
The article is CC BY and separate supplement terms are unclear.
Use [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
Manuscript_mtab_etab.Rd as mtab.Rd (SHA-256
966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb),
CC BY 4.0. Parse mtab as data, with no supplied code execution.
Use Tag_ID, Start_UTC, sfromtot, Session, depth_first, fl_rate,
nBUZZ and one-based source row position. Credit Isojunno, Miller,
the 3S teams and the authors of both source releases. Publish original
code and permitted aggregate derivatives, with raw inputs and case
rows kept private.

Round source seconds to integer ms with ties to even before subtraction
or addition. Use the sole inferred origin Start_UTC minus sfromtot
per tag, checking exact 60 s adjacent sorted minute boundaries and
agreement with the published T-127 origins (199a 11:05:47, 199b
12:43:15, 199c 14:57:12, 182a 16:55:53, 182b 17:17:16, 186a
17:03:51, 186b 23:08:58 on those tags' first listed calendar days).
Convert each start with its tag's origin. A missing or nonfinite
source start or unexpected minute grid or origin fails input validation.
Sort marks by time then source row. A minute is the half-open interval
[start, start + 60 s). A valid minute has Session equal to Baseline,
finite depth_first at least 20 m, finite nonnegative fl_rate, and an
explicit nonnegative integer nBUZZ equal to the count of exact marks
in that bin. Require all bins covering a specified interval to be
valid and contiguous. Tied marks are counted as separate rows and
any zero history gap fails the gap screen. A zero in a valid bin is
evidence of no listed start in the covered sample.

For each A-then-B direction, visit A's closing minute boundaries in
increasing order as potential issues t. At t use only A and B marks
strictly earlier than t. In each stream let q0 to q4 be the five
most recent marks, ordered from oldest to newest. Each of the four
consecutive gaps must be in (0,600] s. On A, age t − q4 must be
in [30,90) s. On B it must be in (0,600] s. On each tag require
valid coverage from q0 through the end of its most recent complete
minute at or before t, and at least three complete minutes contiguous
with that history. If q0 follows the third-latest complete minute
start, extend the coverage check backward to that start. Allow
q4 on B to be after the last completed B minute. B starts in that
partial minute before t enter the history as marks. On the same
tag the latest complete-minute boundary is at t or less than 60 s
before t. History uses complete-minute coverage only.

Select the first prefix-eligible issue per directed pair and q4
source-row key on B. No coverage or outcome after t enters selection.
Then require valid B minute coverage over [t,t+90 s) using every
B bin intersecting the horizon. If B q4 fell in the last partial
minute, this coverage check also checks its bin. Count all
post-issue exclusions separately by cue sign and direction. Do
not substitute another issue. Label 1 for at least one B start
in [t,t+90 s), otherwise 0. At the left edge a tied start is a
target and at the right edge it belongs outside the window.
Keep the first relevant B source-row key, using the earlier
source row for tied starts. A repeated B key with different A
donors in 199 stays in the same group. The opportunity is one
directed prefix and its 90 s window, not an independent trial.

## Fixed forecasts

Let d1..d4 be the four gaps in seconds between q0..q4. Each tag's
joint history features are log(median(d1,d2,d3)), log(1+age of
q4 in seconds), the number of pre-issue starts in [t−180 s,t),
the latest completed-minute first depth in metres, that depth
minus the previous completed-minute first depth, mean fl_rate
over the three latest complete minutes, and log(1 plus the
number of consecutive valid completed minutes through the latest
one). Extend each coverage screen above to include [t−180 s,t)
up to the end of each tag's latest completed minute, using only
complete bins before t. B's additional feature is log(B d4).
Use A's features then B's features then that additional feature,
with simple differences on the original scale and natural logs.
Depth, depth change, fluking and elapsed valid-deep time proxy
shared hunting stage. The rival C uses all these features.

Fit ridge-logistic C on the pooled opportunities in the other two
groups for each held-out-group score, using all available scored
opportunities in the setting as training rows. Training-only
standardize each column by its arithmetic mean and population
standard deviation, replacing a zero scale with 1. Minimize the
sum of natural-log Bernoulli losses plus 1/2 times the sum of
squared slopes, with an unpenalized intercept. Start coefficients
at zero and use Newton steps for at most 50 iterations, stopping
when maximum absolute step is below 1e-9. If a fit has one outcome
class or fails convergence, declare that fold inconclusive.
Use the same fitted C logits for the update and controls.

Let x = log(A d4 / median(A d1,d2,d3)). The fixed update F adds
−log(1.5) × clip(x / log(2), −1, 1) to C's log odds. Zero gives
no adjustment. The phase-local control D adds the same term
using the innovation of another opportunity. For control
assignment, within a scored group partition opportunities by
direction, valid-run start on each tag (run containing the
latest completed minute), and floor(t/1800 s) on the scenario's
Unix clock. Sort by t and then by A q4 and B q4 source-row keys.
In each bucket of n ≥ 4 rows assign row i the x from row
(i + floor(n/2)) modulo n with zero-based indices. In smaller
buckets leave D undefined. This after-the-fact control preserves
each bucket's x distribution without selecting on B outcomes.
Report C versus F on all eligible rows and C, F and D on the
same reassignment-supported rows. The control does not establish
that fine-scale prey encounters or state changes were identical.

## Checks and decision

Rebuild all joins, cases, fits and controls after shifting A's
minute and exact mark clocks together by −15 s and +15 s relative
to B in every directed pair, as two directional stress settings.
They are sensitivities, not estimates of clock error. Repeat nominal
and shifted comparisons on the common (A, B, B q4 row key) panel,
with the decoy rebuilt on that panel. A changed cue, issue or
outcome for a retained key is a timing sensitivity and is counted.
Test issue extraction for each nominal retained prefix with all
later marks hidden and completed-minute coverage fixed. Verify the
issue, history keys and features are identical. Report pre-issue
B ages, gaps and context by innovation sign to expose imbalance.
A second implementation recounts coverage, cue, labels and
losses from the source row keys and private predictions.

Mean loss within each group weights rows equally. The overall
score gives each group equal weight. Give number of cases and
F−C and F−D gains (loss of the comparison minus loss of F) by
group, direction, and after omitting each group. Report a one-sided
exact descriptive group sign-flip tail by enumerating every +/- sign
assignment and including equality. With three groups the minimum
tail is 1/8. No row-level independence is assumed.

Call a direction supported on the nominal D panel with at least
eight cases at each nonzero x sign and eight of each B outcome.
Require at least one reciprocal supported pair in each of at least
two groups, and positivity of both F gains in both directions of
at least one supported pair in each of two groups. Require nominal
equal-group gain of at least .005 nats over each comparison on
the D panel and positive nominal F gain over C on the full panel.
Both nominal D-panel gains must stay positive after dropping the
largest group and every other group in turn, and both must stay
positive on each of the three common D-panel clock settings,
each with at least two scored groups. Break largest-group ties
by lexical group key. With this support, if either nominal D-panel
gain is nonpositive, retire the fixed update for these records.
Otherwise a missed criterion leaves it inconclusive. Without
nominal support the result is inconclusive regardless of gain.
Report every case F hurts relative to C privately, keeping the
two probabilities, outcome, source keys and scenario. Report
coverage counts, largest-group deletion, and any change in verdict.

The credited teams assigned the sounds to the respective wearers.
The shared minute alignment does not calibrate drift or direct
arrivals, acoustic sample or path delays, competing sources,
echoes, masking or contemporaneous range. [T-401](../../theories/failed/norway-pair-separation.md)
reports only one Norwegian pair with sustained proximity evidence,
outside this exact mark source. Modelled 2017 separations can
correspond to travel times beyond the 30 s buffer. The 2005
overlap has one documented proximity sighting. These windows
estimate forecast skill between reported tag clocks only. The
next decisive observations would be independently synchronized
wearer and received starts, continuous separation and prey or
local hunting context on new close pairs.

Replay from the worktree with Python 3, NumPy and rdata.
Run `python -I experiments/signed-buzz-pace/score.py ../private --out ../private/pace`
and independently check with
`python -I ../private/check.py ../private ../private/pace`.
Outputs remain private except aggregate summaries.
