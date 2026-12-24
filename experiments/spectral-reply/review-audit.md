# T-2662 review-triggered audit

**Added 2026-12-24, after the first score.** This audit responds to the methodological review on [PR #2662](https://github.com/DenisSergeevitch/whales2human/pull/2662). It does not replace the frozen plan or turn these post-score checks into preregistered tests.

## Call overlap and shared outcomes

The dated amendment used ambiguous wording about dropping pairs. Both scripts actually screen **individual cues** before rerunning the original greedy matcher on all surviving candidates. An annotated same-date, same-recording coda with `Focal = 0` and `Whale > 1` overlaps a cue when its start is strictly before the cue end and its end is strictly after the cue start. Ends for this screen are `TsTo + Duration`. Endpoint contact alone does not count. After rematching, drop pairs whose two triggers point to the identical S19A outcome row. Do not rematch a second time. This is a within-pair check and does not establish independence across pairs.

| Check | Result |
| --- | ---: |
| Frozen matched pairs | 51 across 7 dates |
| Pairs with at least one overlapping cue | 43 |
| Pairs whose two cues point to the same next annotated coda | 4 |
| Pairs after removing overlapping cues and rematching | 14 across 6 dates |
| Shared-outcome pairs among those 14 | 2 |
| Pairs after both exclusions | 12 |

Two post hoc checks clarify the distinction. Dropping whole overlapping pairs from the original 51 without rematching leaves eight, then six after dropping shared outcomes. Counting endpoint contact as overlap and rematching yields exactly the same 14 and 12 pair lists. The latter check used inclusive comparisons in the two overlap inequalities only.

The 12-pair sensitivity sample is below the frozen 30-pair floor. No latency effect is reported for it. The scoring scripts independently reproduce the counts and pair-list hashes.

## Date precision

The seven original date means have sample SD 0.167 log10 and standard error 0.063. A rough 80%-power, two-sided 5% t approximation gives an MDE of 0.208 log10 (ratio 1.615), assuming the observed date variability persists. The frozen 20% threshold is `log10(1.2) = 0.079`. This rough calculation is not exact sign-flip power and is highly uncertain with seven dates; a future plan should do its power calculation before scoring.

For a future sample, use at least five non-overlapping matched pairs per date and at least six dates as a minimum coverage rule, then determine the total number of new dates from a pre-score power calculation. These post-score recommendations do not change the frozen decision rule for the original comparison.

## Same-day tags

On 2015-03-31 the matched sample contains 11 pairs on sw090a and four on sw090b; on 2015-04-01 it contains two on sw091a and three on sw091b. Pair matching is restricted to the same `Tag × REC` stratum. Each same-day tag stream contributes only within its common date cluster, not as an independent date. Future work should keep date as the uncertainty unit and avoid cross-tag pairing.

## Prior-work correction

[T-58](../../theories/current/spectral-entry.md) is the closest test: the same manual spectral classes did not improve held-out prediction of which local role starts next. [T-189](../../theories/failed/identity-reply.md) is related timing work, but tested the other whale's next coda after a different coda cue; it is not this same cue and outcome.

## Interpretation

The original matched estimate was −0.135 log10, with an exact date sign-flip *p* of 0.078125. All four planned checks pass. The additional sign-flip threshold of 0.05 was chosen after scoring. The exploratory result remains inconclusive under this stricter reporting rule. The overlap and shared-outcome controls further show that these reused annotations cannot support a clean follow-up estimate at the planned sample floor.
