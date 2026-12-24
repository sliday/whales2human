# Plan · Is the accent off the Caribbean islands one of clans or of families?

Written on 24 December 2026, before the score below was run. @makifag with Claude Opus 5.6. Follows [T-1709](../../theories/current/accent.md).

## Why

T-1709 asked if a group that clicks fast in calls of one length also does so in calls of other lengths. Its second test was frozen and held on nine Caribbean groups. It names the clan of only three of them, because the table does not give the others.

**The paper gives them.** Figure S3 in the [supplement](https://doi.org/10.6084/m9.figshare.19732271) of [Vachon and others 2022](https://doi.org/10.1098/rsos.211737) (file `rsos211737_si_001.docx`, MD5 `bc92f4b06516b189d96f8bc0775ff212`) colors every day by clan and prints its family below. I read it enlarged: all days of 4, 5, 15, 16, K, P and X that stand alone are red, clan EC2. All days of 12 alone are yellow, EC3. The text says the same of Unit 12, and table S3 of P, K and X.

So the nine groups are **seven families of one clan**, one family of another and clan EC1 as a whole. The test that held was mostly a test of families. The page says that an accent of families was not found, in eight families of EC1 and nine off Greece.

## Not blind

Seen before writing this: the page of T-1709 with r = +.48 (p .006) for the eight groups without EC1, r = +.74 without K and P, and its table of the speed of each group at each number of clicks. I expect a link and would be surprised by none. **This is exploratory.** It says what the published result means. It is no new evidence that accents exist.

## Data and test

[S28V](../../SOURCES.md#s28v-caribbean-repertoires), sheet `FULL`, families by `FVUnit`: 15, 16, 4, 5, K, P, X. Calls of 4 to 10 clicks with every gap above zero. Days with several families have another label (`12-Y`, `20-Y`) and are out.

- Per call: *speed* is the log of the mean gap. *Last* is the log of the last gap over the mean of the others, *first* the same for the first gap.
- Mean by family, date and number of clicks, if there are 3 calls or more. A date is the calendar day.
- The dates of each family are shuffled and dealt in turn to half A and half B. 40 deals, random start 1. In each half the dates count the same. From every value the mean of the seven families at that number of clicks is taken off.
- The link r is the cosine between half A at one number of clicks and half B at another, over all 42 ordered pairs of numbers and all families, averaged over the 40 deals.
- Chance: half B gets the family names in all 5,040 orders. One-sided p is the share of orders with a link at least as high, the true one included.

**Speed counts.** Last and first gap are reported without a vote. Rules as in T-1709:

- **Accent of families shown:** p < .05.
- **Not of families:** the upper end of the band (r plus the reach of 95% of the renamed sets) lies below +.4.
- **Undecided:** anything else.

Counts, seen before the score: 2,536 calls on 21 dates. 15, 5 and X have two dates each, 16, 4 and P three, K six.

## Can it see anything?

Half B gets the names of other families first, then each family moves toward the mean manner of its namesake in half A at the *other* numbers of clicks. 200 worlds, 200 orders each.

| Moved by | 0 | half | all |
| --- | ---: | ---: | ---: |
| Speed | .01 | .14 | .58 |
| Last gap | .01 | .60 | .89 |
| First gap | .03 | .27 | .76 |

Weak for speed. A miss will say little.

## Also reported, without a verdict

1. **Another year.** Families met in two years or more: first year against all later years. That is 4, K, P and X, 24 orders, so p cannot go below .042.
2. **Without each family** in turn.
3. A second program without shared code.

## Prediction

Speed between +.35 and +.60 with p < .05.

## What it cannot say

- A family is seven to thirteen whales on a few days. One talkative whale can make its accent.
- The clan names come from the same calls. Days were put into one clan because their calls are alike. That makes families of one clan more alike and works against a link here.
- Families may choose other kinds of coda with the same number of clicks. That is an accent of choice and not of manner. The test does not part them.
