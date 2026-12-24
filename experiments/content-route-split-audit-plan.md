# T-2045 · Route and speaker-group split audit for the T-1533 human control

Owner: @SeiOkami with Codex. Exploratory structural audit of the reused HCRC Map Task v2.2 archive. It does not rerun T-1533’s transition test or establish a new positive control.

## Question and distinguishing observation

Can the released Map Task data be partitioned so no speaker group or map/landmark route appears on both sides, while keeping enough dialogues to compare first-word vocabulary overlap? T-1533’s documented group split already has all 16 map IDs represented on both sides (16/16); that is known before this plan and is not new evidence. The distinguishing observation is whether the group-by-map incidence graph has a balanced component partition with zero shared map IDs and landmark IDs, and whether any first-word run labels still recur across those route-disjoint sides. Zero map/landmark overlap with nonzero cue-word overlap would show that lexical overlap remains after route content is separated. It would not establish a response, meaning, or causal explanation.

Closest work is [T-1533](../theories/failed/content-test.md), especially its held-out Map Task positive control, and the earlier human-control checks in [T-1419](../theories/current/human-control.md). This audit reuses their 128 dialogues and first-word labels; all results are exploratory. It tests split feasibility and vocabulary overlap, not the frozen whale statistic.

## Input and rights

Use only HCRC Map Task annotations v2.2 from the pinned ZIP, SHA-256 `d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416`. The source ledger [S1533M](../SOURCES.md#s1533m-map-task-dialogues) records CC BY-SA 4.0. Read XML directly from the archive using Python standard-library `zipfile` and `xml.etree.ElementTree`; do not extract or publish source rows, words, IDs, names, audio, or local paths. Publish aggregate counts only. Check the ZIP digest before parsing and stop on mismatch.

## Known before this plan

A preliminary read-only XML schema check found 128 dialogue basenames, 256 speaker-side timed-unit/landmark-reference files, 16 T-1533 group prefixes, 16 map IDs, and 267 landmark IDs. Each group prefix is linked to four map IDs, and each map ID is linked to four group prefixes. The group-map graph has four connected components of four group prefixes each. Each of the 267 landmark IDs belongs to one map ID. These incidence counts are exploratory and already inspected. The T-1533 SHA-256 group partition is not route-disjoint: all 16 map IDs occur on both sides. No transition-test outcome is part of this audit.

**Pre-plan vocabulary exposure (23 December 2026).** Before this plan was committed, a quick read-only parser examined the text content of `<tu>` elements in all 256 timed-unit files. It lowercased text, retained letters and apostrophes, and joined successive units into a run when the next start minus the preceding end was `< 0.5 s`. This preliminary pass did not apply T-1533's 20-run-per-speaker-file inclusion rule or its full word-element exclusions, so these are exposure counts, not the planned replay's expected totals. It saw 152,700 nonempty token units and 24,897 runs; 2,411 normalized transcript token types, of which 1,304 appeared in at least two of the 16 group prefixes; and 800 normalized run-first-word types, of which 399 appeared in at least two group prefixes. The full observed recurrence distributions by number of group prefixes (frequency → number of types) were: transcript words `{1: 1107, 2: 276, 3: 168, 4: 231, 5: 71, 6: 55, 7: 38, 8: 65, 9: 42, 10: 30, 11: 35, 12: 42, 13: 34, 14: 24, 15: 33, 16: 160}`; run-first words `{1: 401, 2: 119, 3: 56, 4: 32, 5: 20, 6: 21, 7: 12, 8: 16, 9: 15, 10: 14, 11: 6, 12: 6, 13: 9, 14: 12, 15: 13, 16: 48}`. No token values were printed or retained in the plan. These aggregates can inform expectations and mean the vocabulary comparison is **not prospectively unseen**. The exact token-set intersections for the three balanced component partitions were not computed or inspected. Any such intersections remain uninspected, but because the same archive and all its dialogues were used by T-1533 and the vocabulary was already summarized here, they are exploratory descriptive checks, not independent confirmation.

## Frozen definitions and comparison

1. Dialogue key: transcript basename before the speaker suffix. Group key: the first four characters of the dialogue key, matching T-1533’s grouping. Keep both speaker-side files together. Report counts of dialogues, groups, route/map IDs, and landmark IDs.
2. For each group, collect all map IDs pointed to by its landmark-reference files. A map ID comes only from a reference pointer to the global map resource. Its landmark set is the set of landmark child IDs under that map entry. Connect two groups when they share at least one map ID. Report component sizes, group/map incidence, and shared-landmark incidence.
3. Enumerate every unique balanced split of the connected components into two sides (one of the four components fixed to side A to avoid counting complementary duplicates). For each, report groups and dialogue basenames per side, map IDs and landmark IDs per side, and the sizes of the exact intersections. A qualifying route-disjoint partition requires no group or map/landmark ID to cross sides and at least four groups and 32 dialogue basenames on each side. If none qualifies, conclude no such partition exists under these definitions.
4. Compare each balanced component partition with the original T-1533 eight/eight group split, reproduced exactly by sorting the 16 group keys by SHA-256 of the UTF-8 string `content-test` concatenated with the group key, taking the first eight as build and the remaining eight as confirmation. Report the same group/dialogue/map/landmark intersection counts for this split.
5. For vocabulary only, use T-1533’s run rule: lowercase each timed word, remove characters outside `[a-z']`, join consecutive words while the next start minus the previous end is strictly less than 0.5 seconds, and label each run by its first word. Use the same word parsing and 20-run-per-speaker-file inclusion rule as `experiments/content_data.py`; report included dialogue counts. For all words and run-first-word labels separately, report unique types per side, exact type intersection, union, and Jaccard (`intersection / union`). Also report how many types occur in 1 through 16 group prefixes. Do not print token values or per-dialogue rows.
6. Compare the structural overlap measures only. No p-values, test power, whale outcomes, significance thresholds, or transition-score calculation. No alternative split selection after viewing vocabulary counts: enumerate all three unique balanced component partitions and the fixed T-1533 split.

## Failure and limits

The audit fails its route-disjoint feasibility criterion if no balanced component partition has zero route/landmark overlap and at least four groups / 32 dialogues per side. Cue-type overlap is descriptive and may reflect ordinary English vocabulary. The archive has no independent speakers beyond its documented group structure, map tasks recur across speaker groups, annotations omit audio, and the T-1533 human-control outcomes have already been used. This cannot provide an untouched confirmation or resolve why the T-1533 statistic found Map Task speakers.

## Replay

After the Draft permits scoring/inspection, add a small script at `experiments/content_route_split_audit.py` that checks the ZIP digest, applies the definitions above, and prints only the aggregate tables. Exact command from the repository root:

```sh
python -I experiments/content_route_split_audit.py --archive "$MAPTASK_ZIP"
```

`MAPTASK_ZIP` is the caller-supplied path to the pinned archive; the command must not print it. The script must use only the Python standard library. Expected structural check before vocabulary output: 16 groups, 16 map IDs, 4 components of 4 groups, and original split route overlap 16/16. A mismatch stops the replay and is reported without changing the frozen rules.

## Revision

2026-12-23: After the Draft was registered as [#2045](https://github.com/DenisSergeevitch/whales2human/pull/2045), the provisional `[NEW]` title was replaced with `T-2045`. No rule, input, or comparison changed.
