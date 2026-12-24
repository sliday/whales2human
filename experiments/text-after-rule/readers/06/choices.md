# Choices · packet 06 (one unresolved pair)

Written before any decision was counted. Looked at before: columns, panels, clips per date, channel and label, missing values, ties. The linked page `experiments__id-tailgate.md` prints the counts of the full roster without grouping ("Adjusted negatives with member check": 72 right, 11 wrong, 54 withheld, 66/137 masked, 0/16, 5/13). I had read these before writing. They are the start of this plan and not its result. **(!)** marks points I expect to move a count or a score.

1. **"Use #1802 profile costs on its all panel".** `tables/experiments__id-tailgate-costs.csv`, rows with panel `all` and method `profile`: 78 clips of 23 January 2005, 137 later clips of the four names, 16 of 5130, 13 on each of two channels in 2007. These match the plan's numbers, so the labels and clips are fixed.
2. **"take the unique lowest median cost".** The columns are the median costs to each name. Lowest among the names still in the roster. A tie gives no issue (none occurs among the four names).
3. **"the candidate's stored augmented member rank >.10".** `tables/experiments__id-tailgate-member.csv`, column of the candidate, strictly above .10. It depends only on the clip and the candidate, so it stays the same when other names are removed.
4. **(!) "<=.10 divided by remaining names".** Names, not output groups: 4 with all names, 3 with one removed, 2 with a pair removed. Other reading: a pair counts as one, so .10/3 for the full roster. I take names, since "Apply grouping only to the output, no new model" and "identical full-roster issues". The comparison is done in whole numbers, with equality allowed.
5. **"Calibration costs are Jan 23 clips of every other retained name to that candidate."** Column of the candidate, rows of 23 January whose label is another name still in the roster. The partner in the pair stays among them when nothing is removed.
6. **With two names left** the smallest rank that can be reached is 1/(1 + clips of the one other name): 1/17 for 5727 as the other name, above .05. So a candidate whose only rival is 5727 can never be issued. The plan does not mention this. I follow the rule as written and report it, since it lowers the masked rate by arithmetic alone.
7. **"No retry"**: if the lowest name fails a check, nothing is issued.
8. **"report 5560 or 5561 only as an unordered pair"**: an issue of either name becomes the pair suggestion {5560, 5561}. It is right if the true name is one of the two. Issues of 5703 or 5727 stay singletons.
9. **Which pair decides.** All six are shown. The vote is on 5560/5561, the only one named.
10. **"singleton precision"**: right singletons / all singletons on the 137 known clips. "Pair precision" likewise. An empty denominator fails.
11. **(!) "exact singleton hits per all known clips"**: right singletons / 137, all names in the denominator, also the paired ones. Other reading: only clips of unpaired names, or the average by name. "Per all known clips" speaks for 137.
12. **"Average ... by true name equally"**: rate per true name over its own later 2005 clips, mean over the four names. Paired names have exact coverage 0. The thresholds that say "pooled" or "per all" use pooled counts.
13. **"For each query remove its true group"**: known clips only. The whole decision is made again without the group, calibration rows included. Any issue counts as a masked issue.
14. **"natural outsider issues"**: 5130 with the full roster, any issue, singleton or pair. The same for each channel of 2007.
15. **(!) Two-partner control:** for a paired target t with partner p, the masked rate of the clips of t after removing t and p, against the mean of the two rates after removing t and each of the two names outside the pair. Then the mean over the two targets. "Lower" is strict.
16. **"after deleting each 2005 test date from evaluation while both target labels remain"**: leave out the clips of one later 2005 date at a time, no new calibration. Deletions after which one of the two targets has no clip left are skipped and named. Dates with no clip of a target change nothing and are still listed.
17. **(!) "Require"** means all conditions at once. The plan gives no word for the verdict. I write "requirements met" or "requirements not met" and list what failed.
18. The data folder holds nothing this plan needs beyond the two tables (S07 recordings are not there). `calc.py` takes it as an argument and does not read it.

## After the first count

Nothing was changed after the first count. The run without a pair gives 72 right, 11 wrong, 54 withheld, 66/137 masked, 0/16 and 5/13 twice, the same as the linked page of #1802 prints, so the decision rule is rebuilt as it was.
