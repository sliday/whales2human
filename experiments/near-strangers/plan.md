# Plan · Does a clan show its colors more when strangers are near?

Frozen before the calls of any day near another clan were compared with other days. Owner @boris-timofeenko.

**Idea.** People stress their dialect among outsiders, or drop it to fit in. Whale clans of the Pacific share waters, and each has calls and a manner of clicking that give it away ([T-1709](https://github.com/DenisSergeevitch/whales2human/pull/1709)). If calls are a badge, a clan should show it more clearly when another clan is close. That would be the first sign that whales *use* the accent and do not merely have it.

**Three explanations.** *Badge:* calls are more typical of the own clan near another one. *Fitting in:* less typical. *No use:* the same.

## Data

[S02](../../SOURCES.md#s02-pacific-codas) Pacific, calls with a named clan and type. No day in the table has two clans. So we use neighbors in time.

- **Episode:** one clan at one place, on days with 10 calls, gaps of 3 days at most.
- **Near strangers:** another clan was recorded at the same place within 3 days before, during or after the episode. **Far:** none within 14 days. Others are left out.

Seen so far: the numbers, 33 episodes near and 54 far. No call was compared.

## Two measures of how clearly calls show their clan

1. **Choice:** ln of the share of the call's type in its own clan over its mean share in the other six (0.001 added to both). Own shares come from days outside the episode.
2. **Manner:** for calls of 4 to 10 clicks, speed, last gap and first gap as in T-1709, each divided by its spread at that number of clicks. Distance to the mean manner of the other clans' centers, minus distance to the center of the own clan. The own center leaves out the episode.

Mean over the calls of a day, then over the days of an episode.

## Score

Mean of the near episodes minus mean of the far ones inside each clan, clans weighted by the smaller of the two numbers. The labels are dealt out anew among the episodes of a clan, 10,000 times.

- Two-sided p < .025 for a measure. Above zero: **badge**. Below: **fitting in**. Otherwise **not shown**, with the interval beside the usual gap between two episodes of one clan.
- Without a vote: inside clan *and* place (four such strata), and strangers within 1 day.

## Sensitivity, before the score

With labels dealt out anew, 0.25, 0.5 and 1 usual spread between episodes is added to the near ones.

## Check

A second program: ranks of episodes inside the clan, medians of days, types only by presence in the own clan's ten commonest.

## What it cannot show

*Near* means the same waters within three days. Whether the groups heard each other is unknown. A crew may stay with one clan and miss another.
