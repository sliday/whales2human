# Can the May recordings separate shape from duration?

2026-12-23 · @ormeilu with OpenAI Codex · [T02](../../theories/current/shared-rhythm.md) · exploratory

Closest are [#1809](https://github.com/ormeilu/whales2human/blob/9e0b05c5ab052b1a83f43ce71d5d0f166ba21f7d/theories/failed/five-brackets.md)
and [#1801](https://github.com/ormeilu/whales2human/blob/308fbee6c50f9429e198c7c841c50fa7cc68372d/theories/current/keep-five.md)
(no dates shared with their 2014–16 tests). On **both** dates shared with
[#1741](../../theories/current/count-repeat-transfer.md) and [#1808](https://github.com/DenisSergeevitch/whales2human/pull/1808),
fewer count changes by B after compressed than ordinary five-click A
calls at the same interpolated duration within one clip would challenge
a locally linear duration explanation. Preserve that prediction despite
15/158 versus 1/53 changes and the failed graded contrast. Test the
binary distinction, without refitting or reversing the cue. Before any
return lookup, test whether the design can even distinguish them.

Read those studies, [#1647](../../theories/current/missing-codas.md),
the log, queue and #1062. Known returns include #1741 examples.
Checked hashes and headers only here. No reserve or training.
Both [groups](../../tools/encounters.csv) are spent, possibly one social
encounter three days apart. Keep all views, reannotations and alternate
tag results together. No other dates, partial dates or cross-clip joins.

## Fixed views and issues

Follow [#1741's inventory](../count-surprise/transfer-plan.md) on
[Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings).
Verify each XLS and mono 60 kHz FLAC against [inputs](../inputs.sha256)
and [audio](../may-audio.sha256) before parsing.

| Group | Primary clips | Separate design check only |
|---|---|---|
| 2018-05-20 dm140 | sw140b 11,12,13,14,25 | sw140a 2,3,15,16 |
| 2018-05-23 dm143 | sw143a 1–7,9 | none |

Omit the eight blank-role sheets, disputed 140b 27 and 143a 8 and
overlapping 140b 19,21,26. Use entire clip from zero to sample count
divided by rate. Sheet1 row 1 header. Column 1 size, 2 Focal (1 B,
0 A), nonblank times from 5 in seconds. Exclude a clip for any other
role, inconsistent size, fewer than two or non-increasing times.
Round each arrival to nearest microsecond, ties even. Sort by first
arrival then row. Duration = last minus first. No shifts. Local A pools
others. Same clip and role is an optimistic upper bound on same-caller
support. No evidence of attachment, direct paths, identity, hearing,
clock error, movement or complete coverage. Boundaries assumed given.
No aligned depth, no claim of transporting the fitted S06 model.

Adapt [#1801](https://github.com/ormeilu/whales2human/blob/308fbee6c50f9429e198c7c841c50fa7cc68372d/experiments/keep-five/plan.md).
For every five-click B mark P take earliest ending A starting strictly
after P starts and ending in (P end, P end +10 s]. Reject no A, tie,
then non-five. Issue at A end +250 ms strictly before clip end.
Reject any other B start from P start through issue or other A start
from A start through issue inclusive. Allow P/A overlap. Recheck with
later starts hidden and unfinished marks reduced to starts. Screen out
P matching a 140a B or A matching P (same count, corresponding gaps
within 2 ms inclusive regardless of time) for primary comparisons.
Print attrition before masks too. No duplicate P or A. The 140a
replacement is an upper bound before masks, never used for outcomes.

## Distinguishability audit, without outcomes

C if 5(t3−t1) ≥ 3(t5−t1), O otherwise. Within clip separately for
all five-click A, issues, and screened primary issues, count each class
and all C/O pairs. Report minimum C duration minus maximum O duration,
ties and inverted pairs (C shorter), mixed clips and dates. Cross-clip
pairs within tag are a pooling diagnostic only. Repeat after deleting
each date. Any separation in a mixed clip gives a duration threshold
reproducing the classes exactly there. A pure clip has no comparison.
Even perfect follow-up cannot undo that. Show the closest row pairs.

For fixed rows, if any click moves by at most e microseconds, the
classification margin 5t3−2t1−3t5 moves by at most 10e. A duration
difference moves by at most 4e. Report minimum absolute margin /10
and positive separation /4 as sufficient stability limits (strictly
below both). These are bounds, not estimates of actual errors.
Also check acoustic support of **all five** A marks using
[#1741's screen](../count-surprise/transfer-plan.md#post-hoc-acoustic-challenge).
Nearest original sample ties even. Maximum absolute amplitude within
±60 samples inclusive must be positive and ≥5 times RMS over offsets
[−1200,−300), windows in bounds. Count ≥.99 full scale separately.
Repeat 1800 samples later as decoy. Recheck support after requiring
all five peaks. No peak proves a source. Independently recount from XLS.

## Locked gate for looking up B returns

Within each screened primary clip sort issued A by duration then row.
Require equal-duration opposite classes or a middle issue strictly
between two of the other class in duration (any triple). Prefer pairs
then narrowest span, then lexicographic rows in duration order.
Take disjoint sets greedily in that order. Never replace a missing
control. If none anywhere, **stop before looking up returns**. Report
design failure and inconclusive behavior. Do not pool clips or move
the cutoff to produce a comparison.

Otherwise score only chosen sets. Take first B start in (issue,
issue +10 s], censor missing, tie, count outside 2–41, end at/after
clip end, matching 140a B or matching A by the same gap rule.
Drop incomplete sets. Y=1 if count differs from five, else zero.
Score O minus C on Y. A pair has unit weights. In a triple weight
the shorter outer call by (long−middle)/(long−short) in duration
and the longer by the remainder. Average sets then dates equally.
Positive favors keeping five after C. Zero or negative misses.
Report individual outcomes and misses, always-five accuracy, date
deletions, all within-clip circular shifts of Y in issue order on
complete sets (compare observed to mean), and restrict to sets with
all A peaks supported, A starting after P ended, X starting ≥500 ms
after A ended and same P class throughout. Mixed activity and B pace
remain rivals. Even unanimous signs on two independent dates would
give one-sided 1/4, below the five informative groups in #1809.
Any positive direction remains exploratory and inconclusive.

Replay with Python 3.11+, xlrd, NumPy and soundfile via
`python3 -I experiments/may-five/audit.py D/S04`. Report exclusions,
clip locators, date totals, timing limits and comparison counts.

## 2026-12-23 · After the support audit, still no return lookup

At `76a992392` no primary clip issued both classes. Twenty C/O inversions
among all 140b clip 25 five-click A marks vanished. Count distinct rows
on both sides and list every ordinary mark there with its strongest
remaining eligibility gate. Check whether a **different issue set**
could rescue this comparison, as the fixed-row margins alone cannot.

Use the same ±1 ms as the peak window for an adversarial timing check,
not a measured clock bound. Keep roles and counts fixed. Enumerate
backwards from each A five. Permit each timing comparison to move
independently in its favorable direction by 2 ms (one error per
arrival), even at a clip edge. A competing A blocks only if necessarily
in the P window and necessarily ending no later. A competing start
blocks only if necessarily inside the closed exclusion interval.
Ignore attribution masks. This gives an upper bound on possible
issues. Permit either class within 10 ms of zero margin in the linear
expression above. Also report the zero-error reconstruction and check
the audio counts with a separate scalar implementation. Count pairs
and brackets before linking any outcomes. No rescue by shifting a mark.

## 2026-12-23 · After the backward recount

On the separate 140a design check the shortest C exceeds the longest
issued O by 2630 µs (clip 3 rows 16 and 8). Test sharpness of the
fixed-row bound by moving both endpoints of row 16 inward and both
of row 8 outward by 657.5 µs each on the rounded clock. Recheck order,
classes and zero-slack issuance. This constructed timing example cannot
enter scoring. Print how many original peaks pass for each of those
two rows and 140b clip 25 row 49, which accounts for all 20 inversions.
