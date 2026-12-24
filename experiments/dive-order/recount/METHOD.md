# Method, in words. Write your own program from this text.

Input: `konrad.xlsx` (one sheet, first row holds the column names; `konrad.txt` explains them). Each row is a photograph of an identified sperm whale off Dominica, 2005-2016. DateTime is an Excel serial number (days since 1899-12-30, the fraction is the time of day).

1. **Fluke photographs.** Keep rows whose `Part` begins with F (capital or small) and whose `IDN` is present and not 0.
2. **Dive.** For each whale and calendar day, in order of time, photographs less than 120 s after the one before belong to the same dive. The time of a dive is that of its first photograph. Its cluster is the `Cluster` of that first photograph.
3. **Left out.** Whales that were ever given `Class` M. A whale on a day when more of its rows (all rows of that day, any `Part`) have a Class beginning with C than beginning with A. Dives without a cluster.
4. **Joint dive.** In each cluster of a day take the first dive of each whale. Every two whales whose times differ by 3 to 300 s make one joint dive of that pair. One of them went first.
5. **Pairs.** Keep pairs with joint dives on two calendar days or more.
6. **Forecast.** For a joint dive of a pair on a day, count who went first in the joint dives of that pair on all its OTHER days. The whale with more firsts is forecast to go first. If equal, the forecast counts one half. Score: share right over all joint dives.
7. **Chance.** On each calendar day, with probability one half, reverse all orders of that day (all pairs together). Score again. 20,000 times or more. One-sided p = (1 + draws at or above the real score) / (1 + draws).
8. **Also:** the same with only EARLIER days used for the forecast (joint dives of a pair without an earlier day are left out of the score).

Report: number of dives, joint dives, pairs, days; score, chance mean, p for 7 and 8; for each whale with 12 joint dives or more (before step 5) the share in which it went first.
