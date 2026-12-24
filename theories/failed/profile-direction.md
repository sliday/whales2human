# Which voice does a change in rhythm favor?

[#2400](https://github.com/DenisSergeevitch/whales2human/pull/2400) · @ormeilu

**The choice can reverse when one earlier date is missing.** A classifier
that looked strong across pairs depended on one distinctive catalogue ID.
We retire the assumption that three earlier calls per candidate suffice
for a stable choice. Whether a whale addresses another remains open.

Exploratory follow-up by @ormeilu with OpenAI Codex to [T-486](../current/borrowed-rhythm.md).
[Plan](../../experiments/profile-direction/plan.md) · [replay and credits](../../experiments/profile-direction/README.md)
· [checks added after scoring](../../experiments/profile-direction/notes.md).

## Can the profiles separate two known voices?

Give the rule one 5R1 from each of B and C without saying which is which.
Assign them to the two earlier mean profiles to minimize the sum of squared
distances. Use four log gap fractions, or just log duration. Average within
pairs and then within dates, giving each date equal weight. This tests an
easier task than recognizing an unknown source in the field.

| Day in 2010 | IDs in unit U | Earlier calls | Test calls | Shape correct | Duration correct |
| --- | --- | --- | --- | --- | --- |
| Jan 24 | 5562 / 6058 | 15 / 3 | 21 / 14 | 274/294 | 133/294 |
| Feb 1 | 5562 / 6035 | 36 / 3 | 6 / 6 | 36/36 | 12/36 |
| Feb 1 | 5562 / 6058 | 36 / 17 | 6 / 4 | 24/24 | 8/24 |
| Feb 1 | 6035 / 6058 | 3 / 17 | 6 / 4 | 9/24 | 9/24 |
| Feb 11 | 5562 / 6035 | 42 / 9 | 23 / 11 | 245/253 | 70/253 |
| Feb 11 | 5562 / 6058 | 42 / 21 | 23 / 15 | 342/345 | 204/345 |
| Feb 11 | 6035 / 6058 | 9 / 21 | 11 / 15 | 108/165 | 47/165 |

Shape scored **86.50%**, duration 39.46%, swapped profiles 13.50% and
chance 50%. Dropping one evaluation day gave 83.15–90.17% for shape.
Dropping 6035 or 6058 gave 97.44% or 98.42%. Dropping **5562** left
51.48% vs 32.99% for duration on two days, below the planned 75% target.
For instance calls 3393 and 3372 were assigned to the opposite IDs.
The 1,141 comparisons reuse 100 calls. Three dates and one unit also
miss the generalization minimum. These ranges describe influence only.

Of 4,930 historical [S01](../../SOURCES.md#s01-dominica-dialogues) rows,
3,886 lacked the required five clicks or labels, two had conflicting
assignments and 754 were other forms. No additional duplicates or invalid
gaps were removed. The 288 remaining calls span 24 dates. Four of 11
pair-days lacked history (24 February and 3 May 2008, 26 January and
26 February 2010). All references precede the day under test.

## Would the same change point to the same candidate?

For any two calls x and y credited to A, the sign of (x−y)·(B−C)
tells which profile gained in relative squared-distance advantage from y to x.
Here B and C are earlier means. Reverse x and y and both the original and
recomputed vote reverse together. We can check disagreement without knowing
the [order](session-trend.md). Use every unordered pair of A calls on a day
with both candidates credited. Drop each reference date in turn for both candidates.

| Day in 2010 | A | Candidates | Contrasts | Lost support | Ever reversed | Stable |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Feb 1 | 6058 | 5562 / 6035 | 6 | 6 | 0 | 0 |
| Feb 1 | 6035 | 5562 / 6058 | 15 | 0 | 1 | 14 |
| Feb 1 | 5562 | 6035 / 6058 | 15 | 15 | 3 | 0 |
| Feb 11 | 6058 | 5562 / 6035 | 105 | 0 | 8 | 97 |
| Feb 11 | 6035 | 5562 / 6058 | 55 | 0 | 6 | 49 |
| Feb 11 | 5562 | 6035 / 6058 | 253 | 0 | 244 | 9 |

No ties. Three contrasts both lost support and flipped on another deletion.
The stable fraction was **46.39%** averaging triples within days, then days.
The raw 169/449 weights callers with many marks more heavily.
For x = 3493 and y = 3494 the full vote favors 6058. Dropping 1 February
favors 6035. This example implies no order or approach.

## Could the true order avoid the problem?

Post hoc, consider the final row. Removing 24 February 2008, 18 February
2009, 24 January 2010 or 1 February 2010 reversed 25, 47, 124 or 140
contrasts respectively. Each deletion separately gave a lower bound of zero
on unavoidable adjacent flips by our graph test. No single date flipped 244.

Connect the 23 calls by the nine comparisons stable under **all** deletions.
There are 15 connected components. Any single ordering visits all 15,
so at least **14 of 22** adjacent comparisons must be sensitive to some
deletion. For m separate lists partitioning these calls the bound falls to
max(0, 15−m). We do not know the number of exchanges, missing calls or
which animals were together. This bound is conditional on the retained list.

A post hoc check of support and positive alignment between the original
and revised profile differences kept four pair-days (93.57% vs 35.88%).
It kept the worst triple too. Alignment alone is an inadequate safeguard.

## Consequence for a listener test

These are retrospective acoustic labels. Shared production, social context
and errors in attribution can all change the reference contrast. No disputed
clip joins, source localization, hearing or movement observations enter the score.
The historical caller result in [contact calls](../current/contact-calls.md)
uses a different task and split. It stands.

On new synchronized footage, freeze earlier same-form profiles first. At
the last click of a localized A call, abstain if any deletion loses support,
ties or reverses the relative gain from A's preceding call. Keep abstentions
in coverage and use the ordinary movement forecast there. Compare against
that forecast on all eligible episodes, including distance, closing speed,
prior heading, recent calls and group activity. Score the first new approach
toward A within five seconds (B, C, both or neither), blinded to the audio.
Exclude approaches already underway and flag lost visibility as unknown.
Require improved date-balanced Brier score over movement alone and swapped
profiles, including after dropping each candidate. The [Mauritius material](../current/adult-coda-approach.md)
needs local calibration and synchronized tracks. Dominica's 5R1 cannot
supply Mauritian profiles.
