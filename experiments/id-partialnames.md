# An unresolved pair leaves nine wrong single names

[T-2136](https://github.com/DenisSergeevitch/whales2human/pull/2136) · [Plan 632a3ee83 and diagnostic eefd4a8d7](id-partialnames-plan.md) · [Counts and omissions](id-partialnames-results.txt) · [Decisions](id-partialnames-decisions.csv)

**Reject the rule.** On eight later 2005 dates, keeping 5560 and 5561
unresolved covered both errors between them. The 39 pair suggestions
all included the catalogue label. Of 44 exact names only 35 were right
(79.55%, below 90%). All nine errors named 5703, eight on Feb 17.
All 28 correct 5703 calls came from Feb 18. Exact hits covered 35/137
clips (25.55%). The original 72/83 correct names became 74/83 sets
containing the label, costing 122 candidate checks instead of 83.
All six groupings use identical issued clips. Grouping 5560 with 5703
instead covered 80/83 labels at 140 checks but gave only 24 exact hits.

With the full gallery, outsider 5130 drew no suggestions in 16 trials.
Each 2007 channel drew five false exact names in 13 trials (four 5703,
one 5727), exceeding the one-error limit. Neither channel drew a pair.
These channels repeat events.

## Why one false acceptance in 137 is misleading

Removing the true output group for each query left one false issue,
down from 66 with individual deletion. Both 5560 and 5561 absent
gave 0/95. Deleting the true name and either unrelated name instead
gave 37.19% false issues averaged equally over targets and alternative
partners. The difference stayed positive (34.28–43.59 percentage
points) after omitting each test date.

In the two-name gallery the smallest negative rank for 5703 was 1/17,
above the .05 cutoff. Even its own 28 queries drew no answers. Only
7/14 known 5727 queries got through. Allowing each minimum attainable
rank post hoc restored all 28 correct 5703 calls **and nine false
5703 calls** on the excluded pair. The equal-target false rate was
7.97% against 70.41% for the matched deletion controls. Removing the
negative gate gave the same contrast. Some separation survives, but
the original zero depended on making an enrolled name impossible.

The pair was selected after prior results. Dates, clips and partly
acoustic labels are reused. These are catalogue checks without independent
source localization or evidence about listener behavior.

## Replay

Python 3.11 standard library with [#1802 tables](id-tailgate.md#replay)
from Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.

```sh
python3 -IB experiments/id_partialnames.py | cmp - experiments/id-partialnames-results.txt
git diff --exit-code -- experiments/id-partialnames-decisions.csv
```

[Separate check](id-partialnames-check.txt) rebuilds the choices on the
shared input tables using integer rank comparisons for each roster.

~~~sh
python3 -IB experiments/id_partialnames_check.py | cmp - experiments/id-partialnames-check.txt
~~~
