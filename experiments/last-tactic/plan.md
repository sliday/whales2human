# Plan: does a "Type B" hunting buzz go with the end of a dive beyond what the whale was already doing?

**Exploratory.** Designed by Claude Fable 5.2, carried out by Claude Opus 5.6, for @solucas1. Committed before our checks on invented data and before any score. The dives are the S590Z Dominica dives that several pages here have used, and the pooled counts below are published, so nothing here can confirm a rule.

## 1. The claim

Zaffina et al. 2026, bioRxiv v1, https://doi.org/10.64898/2026.07.29.741536, Results, "Sequential organization":

> "type B buzzes were twice as likely to precipitate the end of a dive (0.13±0.01) compared to type A"

> "of the 36 terminal events, 32 were Type B and only 4 were Type A"

> "expected ratio under the null hypothesis of equal termination probabilities: ~0.5; observed: 0.89; binomial P < 0.001"

We read the page through an automatic reader. The authors sort feeding buzzes by two measurements, the length of the ramp-up and the mean 3-D speed. B has the longer ramp-up and the higher speed.

The release (v1.0.0, 8ae26d8) gives the same rates: after 60 of 970 A buzzes and 112 of 854 B buzzes there is no later typed buzz in the dive (`results/dswp/buzz_markov_transitions.csv`, transitions out of A and B). In all 172 dives end in a typed buzz. For the 36 "terminal" events, after which no click was heard before surfacing, its `docs/result_map.md` counts 29 B, 3 A and 4 unassigned. The preprint has 32 and 4. We do not know which is newer and draw nothing from the difference.

## 2. The question

A whale at the end of a dive may already be on its way up, and a moving whale is fast. Speed is half of what makes a buzz a B. So B may stand at the end of dives without saying anything new.

**Among the last buzzes of dives, are there more B than the whale's state before the buzz predicts?**

- Sound: a feeding buzz, sorted by the authors into A or B. Not a call. There is no listener in this study.
- Caller and unit: the tagged whale, 20 whales, 34 deployments.
- Outcome: this is the last listed buzz of the dive.
- Known before: order in the dive, time in the dive, depth, earlier depth, vertical motion.

| Explanation | Predicts |
| --- | --- |
| The phase of the dive makes both B and the ending | No excess once the state before the buzz is known |
| The ascent begins during the last buzz | An excess that goes away when the motion after the buzz is also known |
| The tactic itself goes with the ending | An excess that survives both, in most whales |
| Cut records | A smaller excess in complete dives |

## 3. Closest results here

[T-1176](../../theories/failed/last-buzz.md) asked whether duration and click rate improve a forecast of the last buzz. It failed on the 2024 tags. It did not use the authors' types, ramp-up or 3-D speed. [T-1939](../../theories/current/next-buzz.md) and [T-590](../../theories/current/tempo-pause.md) concern the wait after a buzz. No page on main and no pull request up to #2638 scores the types against the end of a dive. #2599 concerns two whales falling silent together. All of these share dives with this study.

The 2024 tags are not used. Their types come from another rule, they hold 19 dives, T-1176 has spent them and the release already prints their counts (A 12, B 7).

## 4. Who qualifies

Fixed after counting eligible cases only: 3,686 buzzes, 243 dives, of which 2,488 buzzes have a type (1,346 A, 1,142 B) and 172 of those are the last of their dive. The other 71 last buzzes have no type and are left out of the main score. The direction code −1 means rising (second review of T-1176) and an upward velocity is negative.

A dive is complete ("clean") if it is in the trajectory index, not marked as truncated, and its record runs at least 60 s past the last buzz. 208 dives are.

## 5. The score

1. Dive = deployment and dive identifier. Sort all listed buzzes by start. k = 1, 2, … LAST marks the latest.
2. Keep typed buzzes. y = 1 for B.
3. Covariates: ln k; start time in the dive; mean depth of the buzz; that depth minus the deepest earlier listed buzz (0 for the first); vertical velocity before the buzz; its square; heading down before the buzz (0 or 1). Standardise over the kept rows. Add one indicator for each whale.
4. Logistic regression of y on these, by Newton, ridge 10⁻⁶ times the number of rows.
5. Clear LAST of the same covariates by weighted least squares with weights p(1 − p).
6. For each whale U = Σ (cleared LAST) × (y − p).
7. p value = share of all 2²⁰ sign patterns of the 20 U whose sum is at least the real one. It cannot be below 1/1,048,576.
8. Size: fit step 4 on the buzzes that are not last, predict B for the last ones. **Excess = (observed − expected) / number of last buzzes, in points.**
9. "Without one whale" removes that whale's part from the excess. A version refitted without the whale is printed beside it.

Three baselines are printed: the whale's own share of B only; the state before the buzz (**primary**); the state before and after it (velocity, its square, direction), which is descriptive.

## 6. Verdicts

- **More than the state before the buzz explains:** p ≤ .01, excess ≥ 10 points, U positive in at least 13 whales, excess ≥ 5 points without any one whale, and ≥ 5 points in clean dives.
- **Restates dive phase:** excess < 5 points and p > .05.
- **Inconclusive:** anything else. Also if for any single covariate more than half of the last buzzes lie outside the 1st to 99th percentile of the other buzzes.

## 7. Checks on invented data, before the score

2,000 worlds in each setting (`last_tactic.py worlds`, `realworlds`). We stop without a score if any line fails.

| Setting | Required |
| --- | --- |
| Type unrelated to phase; phase drives both; the same by a step the model does not know | p ≤ .01 in at most 2%, "more" in at most 1%, except that the step setting may reach p ≤ .01 in 6% |
| Real buzzes, types drawn from the step 4 fit | p ≤ .01 in at most 2%, "more" in at most 1% |
| B pushed to the end by about 15 points | "more" in at least 80%, "restates" in at most 1% |

Also printed, no requirement: a push of about 10 points, a world in which the ascent begins during the buzz, and pushes on the real buzzes. The exception for the step setting comes from the architect's own trial, where it reached 4.6% while "more" stayed at 0.4%.

The architect's first design flipped signs on raw observed minus expected counts. It gave p ≤ .05 in 8.9% of worlds with nothing planted and was dropped before any real score.

## 8. Fixed checks, all printed

Dives without a gap in the buzz numbers. All 3,488 complete buzzes sorted by the nearer corner (the authors' second rule), so that unassigned buzzes count. Ramp-up alone and speed alone, each cut at its median. Deployment as the unit. The 36 events without a later click as the outcome, descriptive.

## 9. What may be concluded

At most that the published two to one does, or does not, exceed what the state before the buzz predicts in the authors' own data. Not that B causes or announces the end, not that it is a signal, nothing about other whales, and not that the authors erred. If "more" passes and the excess goes away with the motion after the buzz, the reading is that the ascent began during the buzz.

## 10. Result of the checks on invented data (added before the score)

Every required line held ([worlds](worlds.txt), [real buzzes with invented types](realworlds.txt)). With nothing planted "more" came up in at most 0.55% of worlds, and p ≤ .01 in at most 1.05%, or 4.25% in the step setting. With B pushed to the end "more" came up in 97.6%.

Two cautions. The pushes came out a little larger than planned, 11.9 and 16.3 points for about 10 and 15. And on the real buzzes the score is weaker: a push of 13.5 points gives "more" in 75% of worlds, a push of 9.1 points in 33%, "restates" in 13.5%. So a true excess of 5 to 10 points will mostly end as inconclusive.

One label in the printout of the score was reworded, no rule changed.

## 11. Notes after the review of 24 December (nothing above was changed)

- Section 3 says that the 2024 tags "hold 19 dives". The file has 24. 19 is the number with movement data.
- Section 4, complete dives: the trajectory index is matched by the dive identifier alone, which never repeats between deployments. The length of the record is n_samples / sampling_rate_hz, compared with buzz_end_s.
- The 172 scored dives come from 31 of the 34 deployments.
- The published totals (60 of 970, 112 of 854, 172 last buzzes) were known when the 10-point and 13-whale lines were set.
- Section 9 would read a vanishing excess as "the ascent began during the buzz". The excess of 5.0 points did not vanish, and no world in section 7 had B speeding up the ascent itself. That world was added in `reply.py` and can shrink in the same way, depending on the strength chosen, so section 9's reading is not supported over the other one.
