# A minute can be a predictor one way and an outcome the other

[T-1962 · PR #1962](https://github.com/DenisSergeevitch/whales2human/pull/1962)
· @zelibobi4 with OpenAI Codex · 23 December 2026 · exploratory audit
· [Original plan](https://github.com/zelibobi4/whales2human/commit/b3512d52f79254f9864d577760635ae8dc94b985)
· [Frozen analysis](https://github.com/zelibobi4/whales2human/commit/880ac74367d058bb6fa9dfb254c505e520c2250b)
· [Replay](../../experiments/README.md#one-adjacent-exchange)

**One exchange can clear both performance thresholds.** We expected
none. Of 1,447 ways to move a marked minute to a neighboring zero
on one 2019 tag, 28 cleared both. Sixteen did so only when we also
rebuilt the reverse direction. A single exchange never erased the
small average gain. These are bounds on sensitivity to labeling.
We have no evidence that any of these labels should actually move.

## What was predictable in the released records?

A feeding buzz is a rapid series of clicks. B had a marked start
during the last minute after two minutes with no marked starts.
Would B start another in the next minute? After a marked A minute
ending 90 to under 150 seconds before the forecast, B repeated
37/66 times (56%). After an explicit zero it repeated 45/107 times
(42%). A zero can include a continuing buzz. B had already restarted.

[T-810](restart-repeat.md) allowed for both whales' prior movements,
buzz histories, depth difference, lag and a common effect of A's mark
in model M. Model F put extra weight on that mark at restarts.
Giving the four encounters equal weight, log loss fell from .681338
to .675155 nats, a **0.907%** saving. F did worse on 74 of 173
forecasts, and improved the mean on just two pairs. Its comparison
with the history and movement model without A's last mark was even
closer (.675155 vs .675462). The raw gap alone overstates the case.

We tested whether a single change of minute allocation could reach
both 1% saving over M and improvement on at least three pairs.
[T-1092](reciprocal-clocks.md) changed the clocks. Here we kept clocks
and fitted coefficients fixed. We swapped each baseline 01 or 10
once in isolation, including outside usable overlap. This preserves
the number of marked minutes. One mark can represent multiple starts.

| What changes | ≥1% saving | ≥3 improved pairs | Both |
| --- | ---: | ---: | ---: |
| Just the A cue in M and F | 25 | 11 | 11 |
| All A inputs, fixed B records | 30 | 29 | 14 |
| Both roles, including eligibility and outcomes | 56 | 47 | 28 |

Each row covers the same 1,447 exchanges. All met the
[planned support minima](../../experiments/buzz-boundary-plan.md).
Twelve of the 14 donor successes survived the full rebuild.
Two disappeared and 16 emerged. Over the 28 full exceptions the
restart count fell to 172 ten times, stayed at 173 twelve times and
rose to 174 six times. The fraction 28/1,447 is neither a probability
of annotation error nor a significance test.

| Pair edited | Original restarts | F worse on | Original M − F (nats) | Exchanges clearing both / tried | Range of four-pair savings |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241 | 92 | 43 | −.004818 | 1/471 | 0.652–1.162% |
| 244/245 | 28 | 10 | +.008081 | 0/466 | 0.432–1.359% |
| 255 | 27 | 8 | +.021503 | 0/185 | 0.556–1.036% |
| 259 | 26 | 13 | −.000033 | 27/325 | 0.457–1.820% |

The unadjusted repeat gap stayed positive throughout (11.25 to
16.70 percentage points). Omitting one encounter at a time at nominal
gave gains of .009850, .005550, .001076 and .008255 nats in table
order. The largest encounter hardly ever decided the threshold.
Pair 259 was almost tied, with opposite results by direction in
[T-810's controls](restart-repeat.md#challenges). Its two tags account
for 14 and 13 successful exchanges. Overlapping windows, reciprocal
forecasts and edits sharing minutes preclude treating them as trials.

## Two ways to cross the line

**Same target count, changed outcome.** On 241a exchange R rows
28572 and 28573 (01 to 10). As a cue, 28572 now predicts an observed
repeat on 241b row 29913. The gain there goes from −.048254 to
+.241302 nats. Changing just donor inputs gets to 1.022% but still
only two wins. In reverse, 28572 is itself the outcome predicted
from 241b row 29907. The two probabilities for that forecast stay
at .166931 and .224639. Changing the outcome from zero to one turns
a loss of .071788 into a gain of .296916. Together these changes give
three wins and 1.162% (.686194 to .678222). Even F's absolute loss
is now higher than on the original labels.

**Changed target set.** On 259a exchange rows 43690 and 43691
(10 to 01). The cue-only score is unchanged. Updating donor history
gets 0.944%. In reverse, two costly forecasts at 43691 and 43694
leave the restart sample and 43692 enters. With 172 restarts,
saving reaches its maximum 1.820% (.671757 to .659531). At the other
extreme exchanging 244a rows 33139 and 33140 leaves just one winning
pair and 0.432% saving. All row numbers refer to the original mtab.

## What the check settles

We retire the claim that a single exchange cannot clear both thresholds.
**Keep T-810 retired.** Its bound on changing the weight with unchanged
observations still holds. These two criteria were only necessary.
On the unchanged observations 592 of 1,999 shifts within direction
and UTC hour matched or beat the gain. No altered table qualifies as
new evidence. Shared prey, dive stage and the way minutes are marked
remain plausible explanations.

We rebuilt 531 training and 1,163 test decisions from the two
digest-checked releases. The [seven exclusion counts by group](restart-repeat.md#coverage-and-attribution)
matched, with no missing follow-up after the coverage screens.
[Tag dates and reuse](../../experiments/reciprocal-clocks-plan.md#tag-inventory)
include all 15 tags, both directions on each pair and overnight data.
Training uses [Saana Isojunno and the 2005 and 3S teams, S148M](../../SOURCES.md#s148m-norwegian-minute-records)
(CC BY 4.0). Testing uses [Wensveen et al. and the 3S-2019-OPS crews, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
(article CC BY 4.0, separate archive terms unclear). No data redistributed.

The main calculation indexes affected windows, including possible new
anchors. Full rescans checked the extremes and the 241 example.
A [second implementation](../../experiments/check_restart_exchange.py)
matched forward from A using T-810's separate reader, refit by BFGS
and recomputed the affected pair from scratch. Counts, pair wins and
decisions agreed on all 4,341 comparisons, with losses and relative
savings within 0.000001. The plan's replay filename was corrected
before scoring. No scoring rule changed.

We rely on the teams' wearer annotations and masks, with the
[same attachment and acoustic limits](reciprocal-clocks.md#recording-audit-and-scope).
Only 241 had sustained proximity evidence in [T-401](norway-pair-separation.md).
Minute summaries cannot verify competing sources, echoes, arrival
times or hearing. Next, independently time starts around the cited
boundaries before inspecting forecasts. To test a response, use new
pairs with verified direct arrivals on B and measurements of prey
and movement before the cue.
