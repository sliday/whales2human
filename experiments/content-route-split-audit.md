# T-2045 · Route and speaker-group overlap in the T-1533 Map Task control

@SeiOkami with Codex · [#2045](https://github.com/DenisSergeevitch/whales2human/pull/2045) · 23 December 2026 · Exploratory structural audit after [T-1533](../theories/failed/content-test.md) and [T-1419](../theories/current/human-control.md) · [Plan](content-route-split-audit-plan.md) · [Replay](README.md#t-2045-map-task-route-and-cue-overlap)

**Three balanced splits separate map instances and still share landmark names and cue vocabulary.** Each split gives eight groups and 64 dialogues per side. Landmark IDs encode the map they belong to, so zero shared IDs follows from splitting by map. The three splits share 18, 20 and 21 distinct landmark names. After removing every word occurring in a landmark name, they still share 283, 291 and 293 first-word-of-run cue types. This audits lexical overlap. Predicting another speaker’s next first word would require the transition test.

## Results

The archive checksum matched the pinned ledger version. It contains 128 dialogue basenames, 16 T-1533 group prefixes, 16 map sets, and 267 landmark IDs. The four connected components each contain four group prefixes. Every map ID is linked to four speaker groups, and each group prefix to four map IDs. Each of the 267 landmark IDs belongs to one map set.

| Split | Groups / dialogues each side | Map IDs each side / shared | Landmark IDs each side / shared | Transcript types shared / union | Cue types shared / union | Cue Jaccard |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| T-1533 SHA split | 8 / 64 | 16 / 16 | 267 / 267 | 1,143 / 2,411 | 328 / 799 | 0.411 |
| Component split 01 | 8 / 64 | 8 / 0 | 141 vs 126 / 0 | 948 / 2,411 | 306 / 799 | 0.383 |
| Component split 02 | 8 / 64 | 8 / 0 | 129 vs 138 / 0 | 941 / 2,411 | 312 / 799 | 0.390 |
| Component split 03 | 8 / 64 | 8 / 0 | 129 vs 138 / 0 | 941 / 2,411 | 313 / 799 | 0.392 |

The component pairs were enumerated, not selected by their vocabulary results. Cue types are the first normalized word in a run; runs join words when the next start is strictly less than 0.5 seconds after the preceding end. A speaker-side file enters the vocabulary comparison only when it has at least 20 such runs. The output reports type intersections only; it contains no word values or per-dialogue rows. Before the Draft gate, global word-type totals and recurrence by group had already been seen, as recorded in the plan. The split-specific intersections were not inspected then. They are still exploratory, not prospective confirmation, because the same people and archive were used by T-1533.

Under the planned 20-run inclusion rule, the number of transcript types occurring in exactly 1 through 16 groups was `1108, 275, 168, 231, 71, 55, 38, 66, 41, 30, 35, 42, 34, 24, 33, 160`. For first-word cue types it was `400, 119, 56, 32, 20, 21, 12, 16, 15, 14, 6, 6, 9, 12, 13, 48`. These counts sum to 2,411 transcript types and 799 cue types.

**Step 5 coverage (added in review).** Of the 256 speaker-side files, 255 passed the 20-run rule. A dialogue contributes vocabulary if either side passes. Both sides passed in 127 dialogues, and one side passed in the remaining dialogue. All 128 dialogues therefore contributed vocabulary, with 64 on each side of each split.

## Landmark names and cue types after scoring

The [2026-12-24 review](https://github.com/DenisSergeevitch/whales2human/pull/2045#pullrequestreview-6488419884) pointed out that zero shared landmark IDs is automatic here because the IDs are map-specific. We kept the frozen partitions and counted exact intersections of landmark `name` attributes from `maptask-landmarks.xml`. We also formed a single exclusion vocabulary from all landmark names in the archive. Lowercase each name and take its maximal sequences of letters `a`–`z` and apostrophes. Remove matching cue types from both sides after applying the original run and 20-run inclusion rules. These two comparisons were added after scoring.

| Split | Shared landmark names | Shared cue types after landmark-word exclusion / union |
| --- | ---: | ---: |
| T-1533 SHA split | 199 | 286 / 683 |
| Component split 01 | 18 | 283 / 683 |
| Component split 02 | 20 | 291 / 683 |
| Component split 03 | 21 | 293 / 683 |

Removing direct matches to landmark words leaves substantial cue overlap. The residual may still include route-related language, descriptions and shared task vocabulary. The filter tests literal word overlap, while the partitions separate annotated map instances.

## Limits and next step

This split-feasibility audit measures vocabulary recurrence across reused dialogues. Group prefixes follow T-1533’s group definition. Independent participant identities across prefixes remain unverified. Applying the frozen transition statistic to these map-disjoint groups would be exploratory. Independent replication requires new speakers and maps.

## Replay

```sh
python -I experiments/content_route_split_audit.py --archive "$MAPTASK_ZIP"
```

The archive must match SHA-256 `d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416`. The program uses only Python standard-library modules and prints aggregate counts only. The output marks the name and landmark-word counts as `post_score`. An independent XML DOM reconstruction matched the landmark-name intersections and the filtered and unfiltered cue intersections.
