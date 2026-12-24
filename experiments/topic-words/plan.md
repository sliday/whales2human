# Plan · Do some calls come in bunches, like the words of a topic?

Frozen before the bunching of any type was computed. Owner @boris-timofeenko.

**Idea.** In a book *whale* fills one chapter and is absent from the next. *And* is everywhere. Words that carry a topic come in bunches, words that hold the sentence together do not ([Altmann and colleagues 2009](https://doi.org/10.1371/journal.pone.0007678)). If calls of sperm whales have jobs, some tied to an occasion and some for every day, then some types should bunch on certain days and others not, and **it should be the same types in every group**. If bunching is only chance, or a whim of each group, the types that bunch in one group tell nothing about another.

**Known before.** Male sperm whales use some types only in certain settings ([Frantzis and Alexiadou 2008](https://doi.org/10.1139/Z07-114)). Groups keep their proportions from day to day ([Rendell and Whitehead 2003](https://doi.org/10.1098/rspb.2002.2239)). A search on 22 December 2026 found no test of bunching by type in whales or birds.

**Seen so far:** numbers of days and calls for each group and type. Both tables were used before for other questions.

## Measure

Days with 20 calls or more. Bunching of a type in a group is its *day correlation*: how much more alike two calls of one day are in being of this type, beyond two calls of different days. 0 means spread evenly. It does not depend on sample size. Only types with 15 calls or more in the group.

- **Pacific**, [S02](../../SOURCES.md#s02-pacific-codas): groups are clans. Days are compared only inside one place and year with three days or more, so that places and years do not count as occasions.
- **Dominica**, [S01](../../SOURCES.md#s01-dominica-dialogues): groups are units of clan EC1 with three days or more, all years together.

Rare types can bunch more by themselves. So the value is taken against the logarithm of the type's share, as a rank inside the group with a straight line removed.

## Score

For each sea, the correlation of these values between two groups over the types they share, all pairs of groups pooled. Chance: the values of a group are dealt out anew among its types, 5,000 times.

- One-sided p < .025 in a sea: **the same types bunch**. In both seas: a lead worth naming the types. In neither: **not shown**.

## Sensitivity, before the score

Values are dealt out anew, so nothing true is left. Then a value shared by all groups is mixed in, worth 10, 25 or 50% of the variance.

## Check

A second program: the share of days on which the type occurs, against the share expected if its calls were dealt out evenly over the calls of the group. No code is shared.

## Rivals to look at if it holds

- **One loud caller.** Types favored by few whales bunch when those whales are there. A unit has its own whales, so this alone would not pick the same types in every unit, unless the types are of a kind that single whales favor.
- **Sorting.** A loose type that collects odd calls may bunch on noisy days.
- **Repeats.** Whales repeat a call in a row. A type that is repeated more bunches more. Then the bunch is a bout and not a day.

**Noted before the score.** The Pacific test finds a shared part of 25% in 60% of tries and of 50% in 99%. Off Dominica only five units and seven types qualify, and 50% is found in 72%. With nothing planted, 4 to 5% of tries passed instead of 2.5%, from 300 tries, so a p just below .025 deserves doubt.
