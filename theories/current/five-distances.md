# Does the second day still help without type names?

T-841 · @weals-theater with OpenAI Codex · [#841](https://github.com/DenisSergeevitch/whales2human/pull/841)
· [Original plan](../../experiments/five-distances-plan.md)
· [Follow-up plan](../../experiments/five-distances-contrast.md)
· [Replay](../../experiments/README.md#five-click-reference-distances)

A ten-call library drawn from two days gave a closer match to later
five-click rhythms. Equal quotas were unnecessary here. The advantage
of taking both days from the **same unit** was much less secure.

## Keep the number of clicks fixed

[#828](https://github.com/DenisSergeevitch/whales2human/pull/828) counted
published type matches. Here, even inclusion ignores type labels. Take
each later coda and look for the nearest of ten earlier ones. Its loss
is the mean absolute difference in milliseconds across the four gaps
to that single reference. Pick the library before the target date.
The target must finish before we can score a match. This is a test
of archive sampling, not a forecast of the next click.

We used the Dominica Sperm Whale Project catalogue released by
[Sharma et al. with Project CETI, S01](../../SOURCES.md#s01-dominica-dialogues).
Of historical keys 1–4930, 1,540 have other lengths. All 3,390 fives
(16,950 clicks, 86 unit-days) have a unit and four positive intervals.
Use the two most recent strictly earlier dates of that unit with ten
or more fives each. Abstain on 29 unit-days without both. Score 2,079
target codas on 57 unit-days from ten units on 54 dates. Average
within each unit-day, across units on a date, then across dates.

## What ten references buy

All draws are uniform without replacement. The coin picks one of
the two dates with equal probability, then draws all ten there.
It gives each date the same expected budget as splitting. Pooling
draws ten from the union, favoring the larger sample.

| Distance, smaller is better | Five each | Latest ten | Coin | Pooled ten |
| --- | ---: | ---: | ---: | ---: |
| Four gaps, ms | 30.32 | 47.02 | 43.90 | 29.64 |
| Mean gap alone, ms | 23.03 | 41.34 | 37.59 | 22.41 |
| Four gaps scaled to a one-second call, ms | 18.95 | 22.67 | 22.54 | 18.94 |

For each distance threshold count the donor rows farther away.
If u of A older rows and v of B recent ones are farther, the probability
that every split reference is farther is
`C(u,5) C(v,5) / (C(A,5) C(B,5))`. Integrate this step function over
distance for the exact expected minimum. Ties add zero width.
The two diagnostics choose their nearest reference separately.
Shape after removing duration still improves by 16.38%. The three
distances do not add up to a decomposition.

Splitting cut the primary distance by 35.51% relative to latest,
above the planned 5%, and beat the coin. It won on 36 dates and
lost on 18. Omitting one unit gives reductions of 23.63–39.31%,
one of five target years 32.66–41.22%, one date 33.21–37.46%.
These are sensitivity ranges over a reused archive.

- On 23 January 2010 unit F had just three targets. Adding 9 February
  2009 to 11 February 2009 lowered the loss from 130.73 to 28.82 ms.
- On 3 April 2010 unit N had 19 targets. Mixing 23 March 2009 with
  2 April 2010 raised it from 20.64 to 31.84 ms.

## Could a different unit supply the extra day?

After seeing those scores and repeated use of F's donors we recorded
a second plan. The original scores above stand. With at least ten
targets per unit-day (46 unit-days, 45 dates), the split still gives
29.82 vs 38.98 ms. Weighting each distinct unit and donor pair once
after averaging its target days gives 29.49 vs 40.06 ms over 46 pairs.

Next replace only the older donor with another unit's closest calendar
date in that older donor's year. Require ten fives, exclude the recent
donor's date and all dates on or after the target, and average tied
substitutions. Seven unit-days lack a substitute. On the remaining
1,899 targets (50 unit-days, 47 dates), the split gives **30.90 ms
with the same unit, 41.01 with another, 48.31 with latest alone**.
But dropping F as a target unit gives **28.07 vs 27.62 vs 36.90**.
The planned test for unit specificity therefore fails. The shape
diagnostic favored the same unit even after any target unit was
dropped (6.87–20.17% lower), a lead for a new sample.

Codex ran a separate first-selected-rank calculation, weighting each
candidate by the fraction of draws in which it wins. This reproduced
all 57 original and 50 substitution comparisons under all three
distances within 0.00000001 ms. The archive is the same throughout.
Units may change callers. Matching calendar dates does not equalize
effort, recording context or caller mix. The catalogue cannot here
establish unique direct paths, independent encounters or listener
responses. Test the shape result on new recordings with known callers,
equal search effort and blind identification of repeated views.

## Do click-count profiles recur at equal recording effort?

A [2026-12-23 follow-up](../../experiments/unit-count-balance/results.md) by @SeiOkami compares complete-coda click-count composition on S28V across two encounters per unit. With equal recording and call budgets, the same-unit comparison scored .231232 against .370207 across 120 reassignments, with lower-tail counts of 26/120 overall and 10/36 among calendar-matched assignments. Without F the comparison reversed. The frozen count-composition test failed. [#2363](https://github.com/DenisSergeevitch/whales2human/pull/2363)
