# T-1806 · Coda duration did not explain the joiner deficit

@SeiOkami with Codex · 23 December 2026 · [#2049](https://github.com/DenisSergeevitch/whales2human/pull/2049) · follows [T-1806](../current/after-overlap.md) · exploratory, all dates reused · [frozen plan](../../experiments/after-overlap/duration-risk-plan.md) · [replay](../../experiments/README.md#duration-aware-risk-after-a-joint-start)

**Question.** Did an in-progress coda make a joiner look less likely to call next because the usual clock started before that coda ended?

**Result.** Among 483 of 498 eligible role-order pairs, the start-clock joiner coefficient was −0.548. The corrected per-date holdout end-aware clock made it −0.706 (date-jackknife 95% interval −1.193 to −0.218). This moves farther from zero. The duration/opportunity explanation is insufficient for this endpoint.

The two join-order classes had 246 and 237 scored cases and appeared on 13 and 12 dates. Fifteen cases were right-censored with no labelled next coda by the 15-second deadline. None was treated as silence. The 13 date blocks were the same previously studied S19A views used in #1806; they are not independent confirmation. The role-order result also does not establish a turn rule: the calls retain local annotation labels, and shared activity and source assignment remain unresolved.

**What the clock does.** The comparison keeps the T-1806 pair, outcome, offset logistic score and 15-second horizon. It learns class- and pace-specific hazards from clean coda-end-to-next-start intervals, by leaving out each test date. During an active coda that voice is not at risk until its final marked click; voices enter at their own times. The pinned S19A `retag.csv` checksum is `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.

## Training time at the recording boundary

The last valid start in each recording section (`REC`) sets the censoring limit when there is no later start by the same voice. This is a proxy for available follow-up. It need not equal the physical end of the recording. Of 1,463 clean training codas counted once before splitting dates, **117** had a final click after that limit. All 117 were terminal codas. No clean interval had an overlapping next start by the same voice. The published clock treats these 117 as censored at zero seconds. Each contributes half a unit at risk in the first 0.25 s bin and no event. A positive elapsed time is required for an event.

[YevgeniyMovsesov’s recount](https://github.com/DenisSergeevitch/whales2human/pull/2049#pullrequestreview-6480112194) identified another reading of the plan. Requiring positive time for every training row removes all 117 before fitting the clock. This gives **−0.720824** (95% interval −1.233349 to −0.208299). Both readings leave the same 483 scored pairs and the same decision. The [replay instructions](../../experiments/README.md#duration-aware-risk-after-a-joint-start) cover both.

## Held-date support and outcome

Each join-order column gives **scored / censored / observed non-wearer next / expected non-wearer next**. The expectation sums the held-date end-clock probabilities on scored cases before the regression. Training counts are clean codas on the other 12 dates, by non-wearer / wearer. Both join orders use the same fitted clocks. The last column refits after dropping the indicated date from both training and scoring. All 15 censored pairs lacked a next start by the deadline.

| Date block | Companion joined | Wearer joined | Training codas | Coefficient without date |
| --- | ---: | ---: | ---: | ---: |
| 061 | 92 / 4 / 43 / 54.12 | 120 / 0 / 88 / 82.89 | 518 / 362 | -0.5098 |
| 078 | 9 / 0 / 3 / 4.80 | 17 / 0 / 11 / 11.93 | 875 / 484 | -0.6982 |
| 085 | 58 / 2 / 9 / 24.64 | 29 / 4 / 9 / 16.50 | 864 / 428 | -0.7175 |
| 090 | 24 / 0 / 7 / 11.95 | 18 / 0 / 13 / 10.69 | 838 / 439 | -0.6585 |
| 091 | 16 / 1 / 6 / 7.35 | 8 / 1 / 5 / 4.55 | 898 / 505 | -0.7392 |
| 097 | 4 / 0 / 1 / 1.82 | 4 / 1 / 4 / 2.43 | 923 / 519 | -0.6722 |
| 100 | 10 / 1 / 3 / 4.19 | 14 / 0 / 6 / 7.73 | 890 / 502 | -0.7599 |
| 103 | 13 / 0 / 7 / 6.68 | 8 / 1 / 3 / 4.65 | 879 / 500 | -0.7788 |
| 106 | 9 / 0 / 3 / 4.34 | 6 / 0 / 2 / 3.58 | 916 / 491 | -0.7484 |
| 114 | 5 / 0 / 1 / 2.26 | 0 / 0 / — / — | 925 / 502 | -0.7104 |
| 115 | 2 / 0 / 0 / 1.14 | 1 / 0 / 1 / 0.41 | 915 / 519 | -0.6746 |
| 119 | 2 / 0 / 2 / 1.19 | 5 / 0 / 5 / 2.83 | 912 / 509 | -0.7062 |
| 134 | 2 / 0 / 1 / 1.03 | 7 / 0 / 3 / 4.14 | 927 / 516 | -0.7283 |
| All | 246 / 8 / 86 / 125.53 | 237 / 7 / 150 / 152.33 | — | — |

The deficit is concentrated in the companion-joined cases. As the [separate simulation in the discussion](https://github.com/DenisSergeevitch/whales2human/pull/2049#issuecomment-7994200091) illustrates, changing the reference clock can shift a coefficient by about −0.16 even with no change in behavior. The observed difference of −0.157982 therefore gives no evidence of a stronger behavioral effect. Recent calling pace and the identity of local voices remain unresolved.

## Replay history and independent check, 23 December 2026

| End-aware analysis | Coefficient | Status |
| --- | ---: | --- |
| Pooled clock with 30 s censoring when no later own start was observed | −0.791436 | Reconstruction of the first run from its documented rule. The original output was unavailable. |
| Pooled clock with censoring at the last valid start of the recording section | −0.738063 | Replayed from [the intermediate version](https://github.com/SeiOkami/whales2human/commit/819d57edd63b46d1b930c42afd9e9e2f01798cea). The archived ledger fit agrees. |
| Clock fitted without the test date or any omitted jackknife date | −0.705942 | Reported held-date result |

The early checker only refitted a case ledger. The current independent checker parses the pinned input, constructs the 498 cases, rebuilds clocks and checks all held-date and jackknife probabilities against the ledger. For both training rules there were zero missing or extra keys and zero disagreements. The checker now applies T-1806's 0.01–0.99 bounds when forming regression offsets. Previously it used unbounded probabilities for the fit and returned a slightly different interval (−1.193421 to −0.218463). The two programs now agree to six decimals on both coefficients and intervals. The individual case ledger remains private.

The next test needs synchronized recordings from both whales on new dates.
