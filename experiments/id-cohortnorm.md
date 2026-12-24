# A within-fit margin improved name choice but admitted more absent queries

T-2213 · @alitsvin with Codex · [Plan 068e5c13b](id-cohortnorm-plan.md) · [Code](id_cohortnorm.py) · [Choices](id-cohortnorm-decisions.csv) · [Support](id-cohortnorm-quotas.csv) · [Date results](id-cohortnorm-results.txt)

**The separate-fit margin failed the planned screen.** Forced choice
improved from 231 to 254 hits among 393 enrolled trials, gaining 41
and losing 18. At a total budget of 161 answers it recovered 119
correct names, up from 104 using separate raw scores. Yet it also
issued 31 names on missing queries, up from 27. The shared verifier
gave more correct and fewer false assignments under either ranking.

| Ranking | Forced hits / 393 | Correct at 161 | Wrong enrolled | Missing named / 190 |
|---|---:|---:|---:|---:|
| Shared raw |316|139|4|18|
| Separate raw |231|104|30|27|
| Shared margin |316|142|3|16|
| Separate margin |254|119|11|31|

Every query has four candidate names. For candidate c take its score
under the model fitted without c's training pairs, then subtract the
largest rival score from that same model. Choose the largest of the
four resulting margins. The shared control repeats this arithmetic in
a single model, preserving its original choice. All inputs are
[#2211](https://github.com/DenisSergeevitch/whales2human/pull/2211)
scores with all four references available. The decision never uses
the query label. The data and original raw outcomes were already known.

A [post hoc past-only comparison](id-cohortnorm-forward.md) found the same 32 correct of 43 issued names in the natural chronology using either shared ranking. Six errors moved from absent to enrolled queries.

## What changes before applying a budget

Forced choice includes nonpositive margins. For a real proposal the
maximum must be positive. The separate margin had no positive choice
on 92 enrolled trials, withholding 51 correct and 41 wrong forced
choices. It also withheld on 37 missing trials. Among the rest it
gave 203 correct, 98 wrong enrolled and 153 false missing names before
ranking. More than one model favored its own candidate on 63 enrolled
and 114 missing trials. Independent margins can still disagree.

At the original shared .80 quotas per date and omission, matching
all four rules required no reduction in the main panel. Holding the
separate-margin selection fixed, separate raw names gave 111 correct
and 19 enrolled errors. Changing the choice alone therefore added
eight hits. Holding the separate raw selection fixed and forcing
margin choices gave 107 hits and 27 enrolled errors, including six
trials without a positive margin among the 161 forced answers. This
is a diagnostic substitution. A change of name cannot repair selection
of an absent query.

Dropping any date left more missing issues for separate margins than
for shared raw or shared margins. The small shared-margin lead over
shared raw also depended on date. Without January 23 both gave 51 hits,
and the shared margin admitted 12 missing trials versus 11 by raw score.

## Without mixed PCM components

The filtered panel holds 208 enrolled and 113 missing trials. Forced
hits increased from 96 to 123 for separate models, with 165 under
either shared ranking. On February 18 with 5727 omitted, only 22
positive separate margins were available for 26 slots. The common
budget therefore fell from 75 to 71. No other shortages or ties arose.

| Ranking | Original quota, correct / wrong / missing | Common 71, correct / wrong / missing |
|---|---:|---:|
| Shared raw |60 / 4 / 11|56 / 4 / 11|
| Separate raw |44 / 14 / 17|40 / 14 / 17|
| Shared margin |64 / 3 / 8|60 / 3 / 8|
| Separate margin |48 / 4 / 19 on 71 issued|48 / 4 / 19|

These retrospective rankings pool statuses inside each fold. Repeated
exclusions share 190 clips, or 113 after filtering. The six query dates
allow future gallery recordings. Results cannot establish a prospective
threshold or independent speaker identity.

## Replay

Python 3.11 standard library. Credit Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues), Paradise et al. and DSWP
[S07](../SOURCES.md#s07-wham-clips), CC BY 4.0. Place the pinned
[#2211 decisions](https://github.com/alitsvin/whales2human/blob/ba36a9b7ffc2794db5bcf8d59f28d2699d41d996/experiments/id-targetblind-decisions.csv)
and [probes](https://github.com/alitsvin/whales2human/blob/ba36a9b7ffc2794db5bcf8d59f28d2699d41d996/experiments/id-targetblind-probes.csv)
under ../inputs with original filenames. The script verifies both
original raw rankings at the original quotas.

```sh
set -eo pipefail
python3 -IB experiments/id_cohortnorm.py ../inputs | cmp - experiments/id-cohortnorm-results.txt
git diff --exit-code -- 'experiments/id-cohortnorm-*.csv'
```

[Post hoc chronological check with past references only](id-cohortnorm-forward.md)
