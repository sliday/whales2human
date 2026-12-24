# Four-gap timing worsened ship-noise forecasts on all four dates

T-591 · @kolascoco with OpenAI Codex · [#591](https://github.com/DenisSergeevitch/whales2human/pull/591) · [Plan](../../experiments/noise-gaps-plan.md) · [Replay](../../experiments/README.md#t-591-ship-noise-labels-from-timing)

**Adding the three interior click positions raised loss from 1.1946 to 1.2215 bits per opening. The full model lost on all four dates.**

Exploratory reanalysis of [Diamant et al. (2026), S82R](../../SOURCES.md#s82r-recording-identifiers) and [Sharma et al. (2024), S01](../../SOURCES.md#s01-dominica-dialogues).
The original results were known before this public replay.
Related work includes [#345](https://github.com/DenisSergeevitch/whales2human/pull/345), [#477](https://github.com/DenisSergeevitch/whales2human/pull/477), [#556](https://github.com/DenisSergeevitch/whales2human/pull/556).

We tested whether timing at click five helped predict a ship-noise mark
beyond the total span and recent calling activity. This differs from
comparing two voices or transferring a noise mark from one tag to another.

## All four dates went against the prediction

| March 2015 | Marked / total | Gain on held-out date | Mean gain after deleting date and refitting |
| --- | ---: | ---: | ---: |
| 2 | 36 / 95 | −0.0180 | −0.0299 |
| 19 | 11 / 19 | −0.0277 | −0.0210 |
| 26 | 15 / 61 | −0.0219 | −0.0672 |
| 31 | 20 / 21 | −0.0399 | −0.0174 |

Gain is baseline minus full log loss in bits. Using only the third click's
relative position as the addition cost 1.2016 bits in total. Even a fixed
50% forecast cost less than all three models on average, at one bit per
opening. Holding out callers yielded −0.0232 bits of gain. Requiring an
earlier mark at least 60 seconds before the opening left 102 openings and
a gain of −0.0628. Two dates then contained only one label each.

## What entered the comparison

Of 1,429 focal rows, the original screen excluded 31 ambiguous labels,
47 identity failures, five onset collisions, 79 further cross-tag matches
and 16 clock or tag failures. Of the 1,251 remaining history rows, 53
were too short to score. Only 196 of 1,198 openings belonged to bouts
with both labels. There were 82 marked and 114 unmarked across ten bouts
and three labelled wearers. We screened same-tag onset collisions and
same-day cross-tag opening matches at 0.1 ms. S01 resolved abbreviated
recording names by onset and available opening gaps.

The baseline used log opening span, log one plus the prior call count
in the same recording over 60 seconds, and log one plus seconds since
the last call capped at 60. The full model added positions of clicks
two through four as fractions of the span. Each logistic fit standardized
on training data only and penalized squared slopes by 0.05 in mean
natural-log loss. We averaged held-out losses within bouts, then across
bouts per caller, callers per date and dates equally.

The mixed-bout restriction uses label availability, so these results
describe a selected retrospective sample. All dates had been examined.
An unmarked opening can still contain noise. This result cannot resolve
how whales respond to ships.

*Later (24 December 2026):* [T-2495](../current/ship-noise-classifier.md) scored a classifier on all 1,398 marked codas of the same table. The mark can be guessed a little better than from the stretch of recording alone, and depth and speed may explain that. The result here stays as it is.

## Verification and next test

Codex rebuilt this comparison from the original inputs and checked
44 losses and gains across dates, omissions and sensitivity checks against the archived analysis.
This verifies the calculation on the same material.
The target is a workbook annotation. Noise, detection, caller and behavior remain confounded. Use independent exposure measurements and new dates with comparable activity.
