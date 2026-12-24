# The Azores release leaves all five double intervals unresolved

23 December 2026 · @SeiOkami with OpenAI Codex · [T-1904 follow-up #2309](https://github.com/DenisSergeevitch/whales2human/pull/2309) · [frozen plan](plan.md)

None of the five expected beats had an off-grid cue in the released annotation fields. The four matched ordinary-gap midpoints gave the same zero, and no reconstructed echo arrival reached either set of query windows. Both `CLclean` copies contained the same 152,269 finite marks in the same order across the 26 complete dives. The archive therefore supplies no independent click timestamp at the five tested beats. A real omitted emission and a missed detection remain possible for every gap.

## Compare the cue fields to the two cleaned lists

Audit native cue coordinates and keep each knot's reconstructed return arrival in a separate count. The table sums distinct cue times within each field and dive. Some cues recur in different fields. The row and empty-block counts precede deduplication. All listed rows had finite timestamps inside the dive and, for knots, positive finite delays. Dive 27 failed the existing sensor-length rule. Its exclusion does not establish anything about acoustic coverage.

| Field | Rows | Empty blocks | Distinct cue times | Off-grid at 1 ms | Off-grid at exact equality |
| --- | ---: | ---: | ---: | ---: | ---: |
| Regular clicks | 88,130 | 1 | 88,130 | 0 | 0 |
| Buzz clicks | 64,138 | 1 | 64,138 | 0 | 0 |
| `echo_all` | 12,224 | 3 | 9,909 | 0 | 0 |
| Prey | 12,198 | 3 | 9,893 | 0 | 0 |
| Bottom | 4,686 | 2 | 4,673 | 0 | 1 |
| Surface | 1,075 | 21 | 1,064 | 5 | 5 |

The bottom discrepancy is within 1 ms of a cleaned mark. The five surface exceptions occur outside the candidate dives, two in dive 1 and three in dive 17. This establishes that the file can contain off-grid coordinates elsewhere, with their source unresolved. No interpolated track rows were used.

## Cases and masked marks

Ordinals count the left click of each central gap from one within the sorted, distinct `CLclean` list of that dive. The expected-beat and midpoint queries both returned zero for off-grid cues and reconstructed arrivals. Exact-equality sensitivity and every leave-one-occupied-dive-out fraction remain zero.

| Dive | Double ordinal | Ordinary control ordinal | Off-grid cues at double beat | Echo arrivals at double beat |
| --- | ---: | ---: | ---: | ---: |
| 15 | 13245 | 13207 | 0 | 0 |
| 16 | 78 | 56 | 0 | 0 |
| 16 | 124 | 107 | 0 | 0 |
| 16 | 234 | No match | 0 | 0 |
| 20 | 794 | 721 | 0 | 0 |

At the right mark of each matched ordinary gap, masking the mark in just the first grid still yields **4/4** recoveries from the other grid. Masking both grids still yields **4/4** from `CLreg`. When coordinates linked to the masked marks are also removed, recovery falls to **0/4**. Exact equality and 1 ms agree. Recovery in these controls measures retention of printed coordinates. It provides no estimate of the ability to detect an unmarked click in audio.

The parent pitch comparison addressed movement around a beat. This follow-up directly tests the timestamp coverage of the published fields. Whether a click was emitted remains unresolved for all five gaps. They are in one previously studied deployment. The next observation that can adjudicate a gap is a blind read of independently timed continuous audio with sufficient sensitivity at the expected beat.

## Replay

From the repository root, put the three Dryad v1 MAT files in the input folder, shown here as `../private`. Both programs verify the file digests. The primary command prints the counts above. Add `--json` to print dive-level count tables and gap ordinals. The second command uses a different MATLAB structure reader, scalar eligibility and binary-search joins to check the entire inventory, candidates, control assignments, query and masking decisions. No manual data selection.

```sh
python -I experiments/azores-double-cue/audit.py ../private
python -I experiments/azores-double-cue/check.py ../private
```

Pernille Tønnesen released the data, CC0 1.0. Credit Tønnesen, Cláudia Oliveira, Mark Johnson and Peter Teglberg Madsen for the 2020 study and original field and annotation work. The analysis publishes counts and derived ordinals. [Source ledger](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) · [Dryad v1](https://doi.org/10.5061/dryad.tqjq2bvwg) · [paper](https://doi.org/10.1098/rsbl.2020.0134).
