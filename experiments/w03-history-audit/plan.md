# W03 · Do both calls change from regular openings in the retagged table?

22 December 2026 · @SeiOkami with OpenAI Codex · exploratory annotation audit

[W03](../../discoveries/paired-starts.md) links close starts with two
changes from regular five-click openings to split fives. If the prior
five clicks are part of longer rows in another annotation, the timing
bound on the current starts may survive while the evidence of a joint
change weakens. [#233](../../theories/failed/inside-opening.md) and
[#1224](../onset-order/advance.md#does-the-same-fifth-mark-survive-a-different-grouping)
already place S01 prior calls 1783 and 1916 inside longer S19A rows
1753 and 1883. They test timing against the prior beat or stretch.
This audit scores the original two-regular-history gate, and compares
the same W03 target pairs. No retagged gate or full counts were scored
for this plan. [#139](../source-replay.md) reproduced S01.

## Inputs and clock

Use the pinned [S01](../../SOURCES.md#s01-dominica-dialogues) and
[S19A](../../SOURCES.md#s19a-retagged-deployment) CSVs. Verify SHA-256
against [inputs.sha256](../inputs.sha256), S01 ending 15da2 and S19A
ending 69856. Link only. The fixed anchor list is the 13 numeric pairs in
[paired-starts.csv](../paired-starts.csv). Use both annotations of the
same four RECs only: sw078a001_688 (2015-03-19), sw085a002_9376 and
sw085a003_20590 (2015-03-26), sw090a001_587 (2015-03-31).
These are reused W03 development recordings, including both March 26
examples in #233 and #1224. Use the six saved 2018-05-20 pairs only as
an unchanged context line. No split, fit, independent data or acquired audio.

Rows are numbered from 2 after the header. Use exact REC equality and
compare only that recorder's arrivals. Parse TsTo and ICI1 through
ICI(nClicks-1) as decimal seconds, multiply by 1000, and reconstruct
last-mark time by summing the used ICIs. Use nClicks and Whale. Normalize
exact numeric integer labels and require a known positive role. Ignore
Duration, Focal and IDN. Unknown role or unusable mark gives no scored
call. Retain rows with a finite start in the chronology even if another
field is unusable. Used gaps must be finite and strictly positive.
Keep tied starts in ascending CSV row order and abstain for a target
or selected history with a tied start. A missing start in scope blocks
that REC because chronology would be incomplete.

Match current targets using onset and first gap, each within 1 ms, in
both directions within exact REC, with no preference for retained roles
or rhythm outcomes. Follow [#1187](../w01-overlap.md)'s unique-link idea,
using just the first gap because W03 admissions require two marks.
Missing and multiple links abstain. Keep every matched pair intact and
require the same order. An interior mark of a merged row cannot stand
for a matched current start. Report such candidates as diagnostic only.

## Frozen comparison

Copy the [W03 replay](../source_replay.py)'s rule. Adjacent marked
starts must have different local roles and lag in [0, 1500] ms.
A and B are the earlier and later current tracks. Fix the prior calls
at A1. For each role select its latest row in the chronological prefix
ending strictly before A1, even if that row cannot qualify. The selected
prior must end strictly before A1 and have started at most 16,000 ms
before its own role's target starts. Both targets need a second mark.
The first four gaps of each selected prior must span [360, 600] ms
and satisfy twice the largest <= three times the smallest. Extra
prior marks are permitted. If any earlier unknown-role row starts at
or after the earlier selected history's start through A1, abstain
on eligibility in the primary fixed-pair comparison. A known-role prior
with unusable marks also abstains. A missing prior under a fully
observed prefix, failed adjacency, identical roles or a valid prior
that fails the gate is an annotation eligibility loss. We infer no
silence from absent rows.

Read outcome only after eligibility is fixed. Each new row must have
exactly five marks for a joint split. Require both first gaps in
[200, 320] ms, both last gaps in [100, 200] ms, and five times the first
two gaps' sum >= seven times the last two gaps' sum. Near means lag
<=250 ms. Report joint/eligible near and far, signed lag minus A's
first gap for each matched pair and the fixed-pair eligibility losses,
abstentions and outcome changes. The forecast question concerns the
pattern by B5, conditional on the two marked starts, with no forecast
of a new start. Roles are local annotation tracks. A's first or second
click could be a cue to B only under independent paths and source
assignment. The same-recorder margin is a bound under the direct-path
assumptions in W03. We do not infer what any whale heard.

Require agreement with all 13 tagged S01 opportunities, lag, margin
and joint outcome as a guard. Primary is the same anchors on S19A
versus S01, by REC and date. Separately enumerate S19A-native opportunities
on the four RECs using the same rule to show gains that a fixed anchor
list cannot see. For each changed prior, look for its S01 first five
marks as a contiguous run anywhere in an S19A row on the same REC
within 0.1 ms on every mark (the #1224 tolerance), requiring one row
and start position. Report the paired row's role equality to its
target within each table, native prior selection and regularity of
the whole alternate row. A confirmed identical five-mark interior
run that switches the prior regular gate can distinguish a boundary
change from selection of a different marked sequence. If this
diagnostic is ambiguous give only the table-level comparison.

The concern is supported if at least one of the two decisive March 26
joint events loses W03 eligibility through its prior history on the
alternate annotation with both targets unambiguously linked. It fails
if both retain eligibility and joint split status. Any unresolved
decisive case blocks the latter verdict. Distinguish a history loss
from a change elsewhere in the rule. Report deletion of each date,
including March 26, and enumerate every disagreement. The archive
views can share click picks and role labels, so agreement cannot
independently validate the identities or call boundaries. Few dates
and overlapping histories make inferential precision inappropriate.

Run from the repository root with Python 3.11+ and the two pinned files.

```sh
python -I experiments/source_replay.py "$S01"
python -I experiments/w03-history-audit/score.py "$S01" "$S19A"
```

Verify each decisive comparison with an independent recalculation from
the CSV locators, checking the selected prior's onset, first four gaps
and end. Work after second starts remains retrospective.
