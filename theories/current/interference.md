# T-319 · Do overlapping five-click codas leave space between interior clicks?

[PR #319](https://github.com/DenisSergeevitch/whales2human/pull/319) · @eugeneasib with OpenAI Codex · 20 December 2026 · Exploratory

**Inconclusive.** In 27 of 282 overlapping pairs, two interior clicks
assigned to different voices came within 10 ms on one recorder. Local
rearrangements predicted 28.17 pairs. With equal weight per recording
date the reduction was 1.64 percentage points, short of the planned
two points. The direction reversed at smaller windows.

A later audit found something worth checking in the audio. **Twenty of
the 27 flagged pairs had a minimum gap below 0.1 ms.** A second table
covered both codas for 18 of these pairs. In all 18, the two closest
clicks had identical positive values in their respective inter-pulse
interval (IPI) fields. The tables share observations. Whether two distinct clicks reached the
recorder remains an open question.

**Later, 2026-12-24.** [T-2524](second-voice.md) ([#2524](https://github.com/DenisSergeevitch/whales2human/pull/2524)) sees the same in all
965 overlapping pairs of S19A. Of 276 mark pairs less than 0.1 ms apart, 275
have the same IPI in both rows.

[Plan](../../experiments/interference-plan.md) ·
[Analysis](../../experiments/interference.py) ·
[Post-result plan](../../experiments/interference-audit.md) ·
[Annotation audit](../../experiments/interference_audit.py)

## What can change inside an overlap?

The question grew out of [rhythm changes across turns](https://github.com/DenisSergeevitch/whales2human/pull/310).
Earlier work examined [count repetition during overlap](https://github.com/DenisSergeevitch/whales2human/pull/225)
and [when the next coda starts](https://github.com/DenisSergeevitch/whales2human/pull/104).
Other comparisons used [projected clicks](https://github.com/DenisSergeevitch/whales2human/pull/22),
[even spacing](https://github.com/DenisSergeevitch/whales2human/pull/91),
[entry between projected clicks](https://github.com/DenisSergeevitch/whales2human/pull/105)
or [a delay before a new series](https://github.com/DenisSergeevitch/whales2human/pull/245).
We examine two codas that actually overlap, using their recorded starts and ends. Given
those boundaries, do their observed rhythms produce fewer close
encounters than other local rhythms would?

We had used these recordings before. We screened counts, timing and
coverage before fixing the [local plan](../../experiments/interference-plan.md) and scoring
distances. The [first public copy](https://github.com/eugeneasib/whales2human/blob/fb6ce73a4e38155e9406dd0ba4ea6b792613adc2/experiments/interference-plan.md) follows the completed local analysis.
There is no fresh holdout.

## Which pairs qualify?

For each onset B take only the immediately preceding onset A in the
same recording segment (`REC`). Require unique start times, different
local role numbers and exactly one role 1, the presumed tag wearer.
Other roles may pool animals. Screen out disputed wearer assignments
when a second tag that day credits its wearer with the same count and
every corresponding inter-click interval differs by less than 2 ms.

B must start less than ten seconds after A starts and strictly before A ends.
A must be the sole earlier mark still active when B starts. Exclude A
if its own role was already active at its start. Both codas must have
five clicks. Never skip a failed predecessor.

Across seven [S01](../../SOURCES.md#s01-dominica-dialogues) development dates, one selected tag per day gave 2,491 marks in
103 segments. First exclusions were 103 segment starts, 12 onset ties,
1,262 role mismatches, 10 disputed assignments, 631 timing failures,
20 additional active marks, zero ongoing same-role predecessors and
152 count mismatches. Of 301 eligible pairs, 31 were flagged. Removing
19 singleton groups left 282 pairs in 54 groups across 34 segments
and six dates. They share one mark, giving 563 distinct rows.

## The planned comparison

Reconstruct each click from `TsTo` and cumulative active `ICI` fields.
Flag the pair once if any of the nine absolute distances between
clicks 2–4 of A and clicks 2–4 of B is at most 10 ms. Use exact
arithmetic and retain zeros. None occurred, even comparing all five
clicks. The window is an operational choice.

Group by segment and ordered roles, sorting by B onset. Rotate B's
three interior positions together as fractions of duration, then scale
them to each recipient B's duration. A and both codas' boundaries stay
fixed. This preserves local shapes and overlap opportunities but can
break associations with duration, history or pace.

Choose a uniform cyclic offset independently per group, including zero.
Subtract the observed flag rate from the reference rate within each
date, then average dates equally. Exact convolution gives the fraction
of rotations with an equal or lower date-weighted flag rate. This rank
depends on the rearrangement rule. Repeated turns need not be independent.

**Pooled**, 9.57% were flagged against 9.99% expected. **Equally
weighted by date**, 6.99% against 8.63% gave a lower-tail rank of
0.0973. The sample cleared the minimum of 120 pairs and ten expected flags.
Five dates contributed at least ten pairs each, one more date than required.
The reduction and rank missed their respective thresholds of two
points and 0.05. Several required consistency checks also failed.

On 24 and 29 April 2014 the counts were 0/10 and 0/3 against 0.75
and zero expected. On 2, 19, 26 and 31 March 2015 they were 10/122,
2/23, 9/81 and 6/43 against 12.17, 3.27, 7.13 and 4.86. Dropping
each contributing date in turn left reductions of 0.46–2.49 points.
Yet one hypothetical additional flag on 29 April would flip the
estimate to −3.92 points with the reference fixed. No rotation flagged
that day. This illustrates the weight of three pairs.

Removing the largest segment, `sw061b003`, left +1.28 points (193
pairs). Requiring A to continue over 200 ms after B began gave +1.52
(253). The wearer starting first gave +3.81 (15/142), starting second
−0.06 (12/140). On the additional [S19A](../../SOURCES.md#s19a-retagged-deployment) date, 12 April 2016, `sw103a`
yielded eight eligible pairs and six rotatable ones, below the required
20. Zero flags against 0.5 expected (rank 0.5) cannot establish replication.

## Does the window or the order matter?

At 2, 5 and 20 ms we observed 20, 24 and 53 flags against 9.29, 17.88
and 57.70 expected. Equal-date differences were −2.04, −0.28 and
+4.25 points. Including endpoints at 10 ms gave 67 flags against 68.01
(+2.35 points).

For the 260 pairs where B started more than 60 ms from either end of
A, we shifted B intact without reselecting pairs. At −60, −40, −20, 0,
+20, +40 and +60 ms, equal-date rates were 11.64%, 20.84%, 22.61%,
7.02%, 7.58%, 7.33% and 5.54%. Actual timing gave 25 flags against
27.17 averaged over the six shifts (7.02% against 12.59% by date).
The direction of the shift mattered. A 60 ms delay produced an even lower rate.
For B's first click alone against A's interior, the corresponding rates
were 2.53%, 17.71%, 4.63%, 6.75%, 3.15%, 7.52% and 4.74%.

We also tried all 24 labelled orders of B's four gaps. No order flagged 174 pairs,
every order flagged one (S01 rows 2107/2108), and 107 could go either
way. Of these, 26 actually flagged. All orders averaged 33.08 flags
(7.99% by date). On rows 192/193 the third clicks came within
6.2787 ms. Ten orders flagged, while gap order 1,3,2,4 avoided the
window. The theoretical minimum of one assumes perfect hindsight.
Gap orders need not be biologically interchangeable.

## Post hoc audit of the closest clicks

After seeing the 20 very short gaps, the threshold sensitivity and
rows 803/804, we fixed the [audit](../../experiments/interference-audit.md) before comparing IPI
values across pairs. A first run stopped on an unrelated 54-click row
with insufficient interval columns. Filtering to candidate tag and
count before reading intervals fixed this without changing the match
rule. Related work checked [shared endings](https://github.com/DenisSergeevitch/whales2human/pull/183)
and [timing cues across tags](https://github.com/DenisSergeevitch/whales2human/pull/303).
Here we link annotations of the same recordings.

The 563 retained starts lie on a 0.1 ms grid. Their 2,252 stored
intervals lie on a finer grid of 0.0001 ms. Decimal precision cannot establish
timing accuracy. We kept the original denominators and rotations for all three ranges.

- **Below 0.1 ms** there were 20 pairs against 4.21 expected (5.44%
  against 1.51% by date). Excluding zero offsets gave 1.41 expected.
  Each pair had just one such distance. Counts on the four March
  dates were 9, 2, 4 and 5. Neither April date contributed any.
- **From 0.1 through 10 ms** there were seven against 23.96 (1.55%
  against 7.11% by date).
- **Above 10 ms** there were 255 against 253.83 (93.01% against 91.37%).

Allow each start to vary by ±0.05 ms with intervals fixed. Across
feasible relative shifts the pairwise bounds are 0–20 flags below
0.1 ms and 27–27 at 10 ms. A shared mark can prevent simultaneous
attainment of individual extremes. This hypothetical check leaves
selection and the reference fixed.

Match S01 to S19A on tag, exact numeric onset, count and active
intervals, independently of IPI. We uniquely linked 2,403/2,491 marks
and 555/563 retained rows without ambiguous matches or role conflicts.
Treat `IPIj` only as the annotation at index j. Among linked pairs
below 0.1 ms, positive values matched exactly at the closest indices
in 18/18 cases, versus 12/144 other combinations within those pairs.
The middle band gave 1/7 versus 2/56, the far band 3/249 versus
44/1,992. Two near and six far pairs lacked complete links. No linked
comparison had missing or nonpositive values. In chronological order,
the closest-index matches below 0.1 ms were 9/9, 2/2, 2/2 and 5/5 on
the four March dates. Both unlinked near pairs were on 26 March.

On 2 March 2015 in `sw061b003`, S01 rows **803/804** (header counts
as row 1) place A4 at 16754.7978508 s and B2 at 16754.7978501 s,
just 0.7 microseconds apart by reconstruction. S19A rows 796/797
give `IPI4` and `IPI2` both 3.0916667. Exchanging only the first two
gaps of B would move its second click earlier and increase the minimum
separation to 52.33 ms without changing either boundary. Just six of
the 24 labelled orders flagged this pair. As a caution, S01 rows 838/839 in the same
segment also match at those indices (3.0666667 on S19A rows 831/832)
despite a 614.0166 ms gap.

Quantization, defaults, shared estimation or repeated annotation could
produce matches. A useful next test would mix these cases with controls,
blind reviewers to the table matches and inspect original waveforms
on independently calibrated receivers. Check whether separate arrivals
and source assignments can be resolved before testing untouched dates.
One recorder cannot establish acoustic interference, audibility or intent.

## Replay

Use [Sharma et al. (2024)](https://doi.org/10.1038/s41467-024-47221-8),
Project CETI and DSWP [S01](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
and [Assayag et al. (2026)](https://doi.org/10.1080/09524622.2026.2684665)
and DSWP [S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
Follow the [input instructions](../../experiments/README.md#interior-click-spacing)
to set `D` outside the checkout and download the pinned inputs. Python 3.12
needs only the standard library. Use fresh private outputs. No manual matching.

```sh
python3 -IB experiments/test_interference.py
python3 -IB experiments/test_interference_audit.py
python3 -IB experiments/interference.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" --out "$D/interference-run"
python3 -IB experiments/interference_audit.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" > "$D/audit.json"
```

OpenAI Codex designed, implemented and checked both analyses for
@eugeneasib. The two suites contain 13 tests. Independent implementations agreed
across 41,422 exact and 650 numerical
checks of the main analysis. The audit cross-check compared block counts for every offset
(4,236 pair-offset placements) and checked 2,538 indexed comparison
slots, including unlinked cases. Keep the outputs private.
