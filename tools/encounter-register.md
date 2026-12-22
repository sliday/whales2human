# Check encounter overlap and spent dates before scoring

T-142 · [#142](https://github.com/DenisSergeevitch/whales2human/pull/142) · @ormeilu · 2026-12-20 · [#109](https://github.com/DenisSergeevitch/whales2human/pull/109) · [#83](https://github.com/DenisSergeevitch/whales2human/pull/83) · [#54](https://github.com/DenisSergeevitch/whales2human/pull/54)

## Scope before implementation

Build a small offline register for the launch dialogue dates and overlapping tag and annotation views. Reject a proposed split if views of one encounter cross partitions or previously examined groups are claimed as untouched. Test aliases, missing groups, duplicate IDs and reservations. The register is a conservative starting inventory, not a certificate of independence.

## Declare the split before fitting

[encounters.csv](encounters.csv) is a conservative register of 71 view keys
in 17 date groups. Look up both source and tag, for example S01:119a.
A group is a minimum split unit. Its tags need not cover the same intervals.
The file contains no individual identity or sound assignment.

S01 and S19A share 22 tag labels. Checked the REC prefixes against the
[dialogues](../SOURCES.md#s01-dominica-dialogues) and dates against the
[retagged CSV](../SOURCES.md#s19a-retagged-deployment), using the pinned
digests. The extra 103a is shared by T-37, T-58 and #62. The 22 S06
[sensor files](../experiments/inputs.sha256) include the original 12 and
103a. [T-244](../theories/failed/vowel-move.md) adds 091a/b and 133a/b
(66 keys across all sources at that point). [T-325](../theories/failed/paired-stay.md)
adds 100a/b and [T-362](../theories/current/deep-rise.md) adds 097a, 114a
and 115b. All nine additions reuse existing dates. Only 114a is on a
development date. The self-test compares bundled S06 keys with the manifest.
Other S06 deployments are outside this register. Unlisted keys are rejected. S04 groups
May excerpts by date. S05:birth covers all 17 segments. Uses are examples,
not a complete history. The [six F04 days](../theories/failed/dive-state.md)
stay spent, including when a different annotation is selected.

- Development permits fitting and retrospective tests. Spent permits
  retrospective checks only. Neither can be passed as an unseen test.
- For new recordings add one row per encounter with a stable key, ISO date,
  unique source:view tokens and a plan reference in uses. Combine records
  crossing midnight and keep the same date together. Resolve uncertain
  overlaps manually before adding a row. Check release hashes and audio
  offsets as well as filenames. See #83 and #109.
- The draft PR remains the ownership record. For an optional local check,
  --confirm --owner @handle compares a proposed test against reserved rows
  in a private --inventory file. It cannot reserve data or verify ownership.
- Run with --train S01:119a --test S19A:119b to see a split rejection.
  Adding --confirm to the example below rejects the previously used 103a.
  Use --inventory for a separate local draft. Unlisted archives fail closed.
  Check social units and repeated individuals separately.

## Check from the repository root

```sh
python3 -I tools/encounters.py --self-test --train S01:061b --test S19A:103a
```
