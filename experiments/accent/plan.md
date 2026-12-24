# Plan · Does the accent of a clan carry over from short calls to long ones?

Frozen before any clan was compared across numbers of clicks. Owner @boris-timofeenko.

**Idea.** An accent is a habit that shows in every word, also in words one has never heard from that speaker. [T-1685](https://github.com/DenisSergeevitch/whales2human/pull/1685) found that calls of one clan with the same number of clicks resemble each other. If that is an accent, it must carry over: a clan that is fast with four clicks should be fast with seven, and one that drags the last gap should drag it at any length. Then a listener could place a stranger by a call it has never heard. If each call is learned by itself, the calls of one length say nothing about those of another.

**Two explanations.** *Accent:* the way a clan makes calls of one length forecasts its calls of other lengths. *List:* it does not.

## Data

| Role | Source | Groups |
| --- | --- | --- |
| First test | [S02](../../SOURCES.md#s02-pacific-codas) Pacific | 7 named clans |
| Second test | [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`, clan EC1, without `NOISE` types | family units with 5 dates or more |

Seen so far: numbers of calls and dates of each clan and unit. Names of clans tell something of their rhythm (Plus-One drags the last gap, Regular is even), so the second question below is partly known for the Pacific. Speed is not.

## Measure

Calls of 4 to 10 clicks. For each call:

1. **Speed:** ln of the mean gap.
2. **Last gap:** ln of the last gap over the mean of the others.
3. **First gap:** ln of the first gap over the mean of the others.

- The dates of every group are split at random into two halves. A value is the mean over the dates of one half for one number of clicks, dates with 3 such calls, minus the mean of all groups for that half and number of clicks.
- **Score:** correlation of the values of half A at one number of clicks with those of half B at *another* number of clicks, over all groups and pairs of numbers. Mean over 40 splits.
- Halves share no date. So a slow day, or one whale met that day, cannot make the link.

**Comparison:** the groups of half B are given each other's names, all orders for up to 7 groups, else 5,000 random ones. The group is the unit, not the call.

## Verdict

- **P1.** Pacific: positive, one-sided p < .0167 for a measure.
- **P2.** The same measure off Dominica: positive, one-sided p < .05.
- **Accent supported:** P1 and P2 for at least one measure. **Lead:** one of them. **Not shown:** neither.
- The same correlation at the *same* number of clicks is reported as a ceiling.

## Sensitivity, before the real score

Values of half B are replaced by those of renamed groups, mixed with 0, 25, 50 and 100% of the true ones.

## Check

A second program: guess the group of half B at one number of clicks as the one with the nearest values at all *other* numbers in half A, with all three measures. Share right against chance.

## What a pass would not show

That whales use it. It would show that the sound holds the information.

**Not blind.** The text above was written first, but it was committed only after the planted sets had run, and those sets gave the answer away. Their last column, *100% of the true ones*, is the real data. It showed that the Pacific would pass for all three measures and Dominica for none. Nothing in the plan or the program was changed after that. Still, this counts as an exploratory test and not as a frozen one. The other columns say little, since they mix in true values too.

*Note of 23 December 2026, after review:* the third line of this plan, "Frozen before any clan was compared across numbers of clicks", is wrong for the reason given in the paragraph above. The outcome had been seen before the commit.
