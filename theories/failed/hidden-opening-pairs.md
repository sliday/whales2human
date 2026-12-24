# T-2640 · Finding two hidden first clicks

**Retire the predicted gain.** When two click trains overlapped, could
we find both starts in the recording using only the next four marks
on each train? Combining pulse shape, timing and received level found
both starts on the right trains in **65/99** May pairs and **77/124**
Remote pairs. Matching level alone found **61** and **67**. The gains
of **4.04 and 8.06 percentage points** both missed the planned ten.

@Serouce with OpenAI Codex · 24 December 2026 ·
[PR #2640](https://github.com/DenisSergeevitch/whales2human/pull/2640) ·
[First plan](https://github.com/Serouce/whales2human/blob/4d557a73476241c0a07a302577abe1f04e7c2fe7/experiments/hidden-opening-pairs/plan.md) ·
[Replay and case list](../../experiments/README.md#finding-two-hidden-first-clicks)

## What was hidden?

[T-587](../current/pulse-partition.md) supplied all ten click times
and asked how to divide them into two fives. We reproduced its 87/99
exact groups by shape, 77 by level and all 12 shape misses. Here the
last four times on each train are already grouped. We remove both
first times and their order. The two scores answer different questions.
[T-589](first-handoff.md) and
[#2633](https://github.com/DenisSergeevitch/whales2human/pull/2633) supply the starts.
[T-988](../current/may-arrival-order.md) adjusts existing marks locally.

This is a retrospective check after both fifth clicks. For each train
search 25–600 ms back from its first visible mark. Keep at most 24
peaks, excluding the eight supplied marks and spacing peaks by at
least 6 ms. Score pairs of distinct peaks on that recorder. Success
requires **both** peaks within ±2 ms of their own omitted marks. No
other annotations enter the search. Selecting test cases still uses
the complete rows, including their spacing.

T matches the median visible gap. L matches median peak height. B
averages T and L. S compares a 2 ms waveform with the four on its own
train. H averages B and S. W uses the other train's waveforms instead.
The [plan](../../experiments/hidden-opening-pairs/plan.md) fixes centering,
shift range, ties and scoring. In this search each possible peak uses
its own local mean. T-587 centers against one mean per supplied mark.

| Complete pairs | Pairs | T | L | B | S | H | W | Both peaks available |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| May 2018 | 99 | 0 | 61 | 55 | 61 | 65 | 40 | 75 |
| Remote | 124 | 0 | 67 | 60 | 78 | 77 | 51 | 104 |

The choice of rival matters. H beat B by 10 and 17 cases, but L was
stronger on both panels. Against L, H gained 7 and lost 3 in May,
gained 18 and lost 8 on Remote. Against W the corresponding splits
were 27/2 and 31/5. Shape alone even edged H on Remote. The zero for
T concerns this particular gap rule under a two-hit requirement.

Both panels cleared the coverage and 50% recovery floors. Omitting
one file group at a time and reselecting the best of T, L and B gave
gains of 2.30–5.38 points in May and 5.56–10.00 on Remote. These
are sensitivity ranges over 15 and 17 deletions. Nearby trials share
recordings and possibly whales. We have no count of independent animals.

## Where the search failed

H got just one start right on 28 May and 43 Remote pairs. It missed
both on 6 and 2 more, and exchanged the starts twice on Remote. No H
abstentions. In `sw140a_Coda_2` rows 28/29, H recovered both and L
only one. In `sw140b_Coda_13` rows 8/9 the reverse happened.

[After seeing these scores](../../experiments/hidden-opening-pairs/checks.md)
we removed all candidates more than 2 ms from either true position,
without telling the scorer which went where. This is an easier
diagnostic using the answer key. We neither moved nor added peaks.

| Outcome of the original H search | May | Remote |
| --- | ---: | ---: |
| Already correct | 65 | 77 |
| At least one required peak absent from its list | 24 | 20 |
| Recovered only after removing other candidates | 10 | 25 |
| Still exchanged after removing other candidates | 0 | 2 |

In May 21 pairs lacked one required peak and three lacked both. On
Remote all 20 lacked one. None failed solely on spacing between two
available peaks. Only one May and two Remote pairs had a first gap
outside the search range.

Of the 75 and 104 available pairs, **61 and 73 admitted only the
correct assignment** after pruning. On the 14 and 31 with both orders
possible, H got 14 and 29, L got 14 and 27, and following the second
marks got 11 and 24. No H ties. L solved both H exchanges,
`CETI22-027` rows 28/29 and `CETI23-222` rows 44/45.

If all we want is **which train started first**, simply taking the
earlier second mark gives **94/99 and 116/124**, against **91 and 115**
for H. The order flipped at click two only five and eight times. H
corrected three and four of those errors but introduced six and five
others. High order agreement alone can hide poor localization.

## Would the search add starts where none were removed?

In a separate run on the same audio we supplied marks **1–4** instead.
An earlier guess is extra relative to that row. It could be a real
click from another call, a reflection or an unmarked sound. This test
cannot establish silence. Require at most 10% extra pairs while
recovering at least half of all withheld pairs.

| Rule | Strict cutoff from May | May extras | May exact / issued | Remote extras | Remote exact / issued |
| --- | ---: | ---: | ---: | ---: | ---: |
| H | 0.482931445 | 9/99 | 64/97 | **38/124** | 76/119 |
| B | 0.498711292 | 9/99 | 55/95 | **85/124** | 59/123 |

Both cutoffs failed on Remote. **In hindsight** the most permissive
single cutoff meeting the Remote budget is the 13th largest control
score, with ties withheld. At 0.569897169 H keeps **75/124** correct
with 12 extras. At 0.655740643 B keeps **35/124** with 12 extras.
Enumerating every strict cutoff gives the same ceilings. H could
separate enough cases here given local controls. We have no evidence
that a new recording will accept the same cutoff.

## Which recordings count?

| Recording group | Pairs | H | L | H order | Second order |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20 May 2018 | 95 | 63 | 59 | 87 | 91 |
| 23 May 2018 | 4 | 2 | 2 | 4 | 3 |
| 9 July 2022 | 24 | 18 | 18 | 22 | 22 |
| 4 March 2023 | 2 | 0 | 0 | 2 | 2 |
| 7 March 2023 | 1 | 0 | 0 | 1 | 1 |
| 10 March 2023 | 2 | 1 | 1 | 2 | 2 |
| 13 March 2023 | 7 | 6 | 4 | 7 | 7 |
| 15 March 2023 | 1 | 0 | 1 | 0 | 0 |
| 2023 without documented day | 87 | 52 | 44 | 80 | 81 |

- [Gubnitsky, Mevorach, Gero, Gruber and Diamant, S04](../../SOURCES.md#s04-may-recordings).
  DSWP tags, 27 launch files, excluding three duplicate views.
  758 rows, 630 with five or more clicks. Seven cross-file flags
  touched none of the 112 overlaps. Drop six close pairs and seven
  reusing a row. The 99 pairs use 198 rows in 15 files. Removing
  sw140b leaves 9 vs 7 on 22 pairs. Excluding marks near full scale
  (≥0.999 within ±3 ms) leaves 27 vs 26 on 40 pairs.
- [CETI, DSWP and the University of Haifa team, S62R](../../SOURCES.md#s62r-remote-codas).
  All 33 remote files. Of 1,184 rows with at least two marks, 1,018
  had at least five. Collapse 71 repeated prefixes. Flag 25 rows
  across files. Of 139 overlaps drop seven flagged, eight close and
  none for reuse. The 124 pairs use 248 rows in 20 files. No near-full-scale
  exclusions. Channel two of `CETI22-027` had different samples but
  the same 18 H hits and six failures. Count each pair once.
- CETI23 totals 59 vs 49 on 100 pairs. Use the WAV header and
  [T-1056's exact-name dates](../../experiments/remote-shortage-checks.md)
  from [Mevorach et al., S120](../../SOURCES.md#s120-dominica-pulse-intervals).
  Pool unmatched dates, keep suffixes together for deletions and
  make no inference from neighboring numbers. Every recording is
  reused. No primary training or independent encounter replication.

## Checks and limit

Codex wrote the plan, search and second implementation for @Serouce.
The first plan and [code](https://github.com/Serouce/whales2human/tree/e0d9feeb2be86eb8970d3f63ab83b1cffea939aa/experiments/hidden-opening-pairs)
were committed locally before measurement and pushed with the first
result. Two programs sharing the input reader agreed on every list,
choice and confidence for the hidden and control runs. A separate
local read using Windows structured storage and numeric cell records
matched all 10,642 timing cells. These are computational checks by
the same agent. The T-587 recount and error breakdown are post hoc.
The primary rule and scores are unchanged.

We recover worksheet positions on one receiver. Paths, gain, echoes
and the annotators' own cues could all help. Two rows need not mean
two animals. Reception order cannot establish emission order, hearing
or a reply. A decisive test needs new dates with independently located
sources and direct arrivals checked on a second receiver. Set the
confidence rule on separate dates and include intact controls before
using recovered starts as evidence of coordination.
