# T02 · Do same-date alternatives defeat pulse-spacing matches?

2026-12-22 · @SeiOkami with OpenAI Codex · [#1734](https://github.com/DenisSergeevitch/whales2human/pull/1734)
· [Frozen plan](../../experiments/ipi-reference-date/plan.md)

The tag wearer's median interpulse interval (IPI) was closer to its
other deployment than to a different wearer's tag from the same
reference date in **11 of 11 comparisons**. A distance cutoff learned
without either test date and either test name accepted all 11 repeated
names and rejected all 11 alternatives in those triples. In a post hoc
check of every eligible cross-date pair, the same calibration protocol
accepted **7/8 same-name and 11/174 different-name pairs**. The cutoff
does not verify wearers. The matched ranking remains exploratory and
covers three returning names. Six of the matched comparisons reuse FORK.

The [#1050 retrieval diagnostic](../failed/caller-transfer.md) ranked
references across dates and used additional spectral and metadata
screens. Our reference alternatives share a date, so the calendar
separation from the query is identical. The matched score was 100%
against 50% for choosing between the references arbitrarily. When
allowing alternatives from any non-query date on the same query and
positive pairs, the weighted score was 96.06% (144 wins, one tie and
four losses in 149 comparisons). The replay lists these five nonwins.
[#1247](https://github.com/DenisSergeevitch/whales2human/pull/1247)
used IPI to assess wearer labels. Here the cutoff is assessed on
name pairs with the same calibration dates and, separately, without
either test name in calibration.

## Where the matches came from

Times are calendar dates on the tag release. Reference tag suffixes on
one date stay in the same group. The decision uses the full tagged
tracks after both dates. These ordered comparisons reuse tags in both
directions where the reference date has an eligible alternative.

| Query name and date | Reference date | Wins / comparisons |
| --- | --- | ---: |
| FORK, 2015-03-19 | 2015-03-31 | 1/1 |
| FORK, 2015-03-26 | 2015-03-19 and 2015-03-31 | 3/3 |
| FORK, 2015-03-31 | 2015-03-19 | 2/2 |
| TBB, 2014-04-29 | 2015-04-01 | 1/1 |
| TBB, 2015-04-01 | 2014-04-29 | 1/1 |
| TBB, 2015-04-07 | 2014-04-29 and 2015-04-01 | 2/2 |
| LAIUS, 2016-05-13 | 2015-04-10 | 1/1 |

The 11 triples span 14 tags, eight dates and seven unordered date
pairs. Both calibration rules yielded the same cutoff, 0.04583335 ms,
for all triples. Balanced accuracy was 100% for both rules versus 50%
for rejecting every pair. There were no threshold abstentions or
matched ranking ties. The subject unit is a deployment comparison,
so these counts should not be treated as independent trials.

All retained comparisons still ranked correctly when each date or name
was omitted and the analysis rebuilt. Six omissions reduced both
matched and calibrated support below three returning names. Omitting
FORK left 5/5 and four date pairs, and omitting TBB left 7/7 and four
date pairs. Omitting LAIUS, SOPH, 2015-04-10 or 2016-05-13 left 10/10
and six date pairs in each case. The other reductions in support were:

| Omission | Retained matched and calibrated comparisons | Returning names | Date pairs |
| --- | ---: | ---: | ---: |
| NALGENE, TWEAK (each) | 9 | 3 | 7 |
| PINCHY, SALLY, SAM (each) | 9 | 3 | 6 |
| 2014-04-29, 2015-03-26, 2015-04-01 (each) | 8 | 3 | 5 |
| 2015-03-19 | 6 | 3 | 5 |
| 2015-03-31 | 7 | 3 | 5 |
| 2015-04-07 | 9 | 3 | 5 |

The remaining deletions preserved support of 11 comparisons, three
returning names and seven date pairs. Both calibrations' matched
balanced accuracy ranged from 97.22% to 100% across omissions.
Omitting JOCASTA, 2014-04-24 or 2016-05-12 removed an influential
training pair. Both rules then rejected the same FORK positive
(sw085a versus sw078a) in two triples, a weighted loss of 2.78 points.
The full-sample scores met the frozen screening thresholds on these
reused records. The deletion results show how much the comparison
depends on the available names and dates. Removing sw106a, whose attribution is
disputed in [#1671](https://github.com/DenisSergeevitch/whales2human/pull/1671),
kept 11/11 in both matched checks and gave 95.81% over 140 unmatched
comparisons.

## Post hoc check across all eligible pairs

For each of the 182 unordered eligible tag pairs on different dates,
we fit the same balanced-accuracy cutoff on cross-date training pairs,
excluding every tag from either test date or either test name. Every
fit had both classes. The only rejected same-name pair was JOCASTA
(sw114b and sw133a), which had no matched triple. Among the 11
different-name accepts, ATWOOD (sw061b) and SAM (sw091b) had identical
medians of **3.0916667 ms**. FORK (sw078a) also fell within the cutoff
for SOPH (sw100b), as did LAIUS (sw100a and sw134a) for LADYO (sw115b)
and SALLY (sw119a). These overlaps limit what the threshold can establish
about catalogue name agreement and wearer identity.

## Coverage and replay

Assayag, Gero, Paradise and Diamant's
[S19A](../../SOURCES.md#s19a-retagged-deployment) comes from Dominica
Sperm Whale Project. The full pinned file has 3,933 rows on **23 tags**
and 14 spent dates. The first plan said 24 tags. This is a metadata
count correction, with scope still the full pinned file. Of 1,423
focal role-1 rows, two failed the click-count or complete-gap check,
109 were flagged for potential duplicate credits between tags,
47 had no usable name, six lacked eligible IPIs and one belonged to
a tag with fewer than five eligible series. The remaining 1,258
series form 20 eligible tag medians for 14 names on 13 dates. Four
names recur across dates. JOCASTA supplies no matched query because
neither of its reference dates has another eligible tag. S19A and
#1050's other exports share recording and annotation history.
Separate dataset terms remain unclear, so we link the original
release and share code, aggregate scores and deployment locators.

```sh
python -I experiments/ipi-reference-date/score.py PATH_TO_RETAGGED_CSV
python -I experiments/ipi-reference-date/all_pairs.py PATH_TO_RETAGGED_CSV
```

The first script verifies the input hash and reproduces the counts, all
matched comparisons, unmatched nonwins and date and name deletions.
The second reuses the same eligibility and lists the post hoc cutoff errors.
A separate rational-arithmetic implementation rebuilt the duplicate
screen, medians, all 11 matches, both verification results, the
sw106a and FORK omissions and the two JOCASTA-omission errors from
the original CSV. The same-tag medians are retrospective summaries
of annotated focal calls. No direct arrival check establishes the
emitter. Tag placement, body size, acoustic propagation and
source credit can help explain the separation. The next test needs
new synchronized deployments, independent wearer/caller assignment
and alternatives with similar body size and pulse spacing.
