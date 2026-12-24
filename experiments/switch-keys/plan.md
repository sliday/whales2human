# Does catalogue order hide changes of role in a timed exchange?

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory

Sorting by coda number should erase at least one in ten adjacent role switches per opportunity compared with recorder order.

[The ordering audit](../../theories/failed/session-trend.md) saw sorting by count in older Dominica rows and a warning about caller order on these retagged dates. Quantify the consequence in a timed export. If keys mainly group by role they should suppress observed switches even inside the very same short stretches. Pure renumbering that preserves time should leave all switches intact.

A retrospective annotation audit. Take every row on the selected tags with a finite TsTo (seconds on that tag), binary Focal, and a positive integer codaNUM2018. Within tag sort by TsTo. Start a new block at the first row and whenever successive starts differ by **more than** ten seconds. Do not use REC, inferred bouts or any offset. Treat a block with repeated timestamps or repeated numeric keys as ambiguous and discard it in full. Require at least three rows and both role values. Neither one role per whale nor continuity across a gap is assumed.

Count a change whenever successive binary Focal labels differ. Compare recorder order to ascending numeric coda key within the same block. Divide counts by n−1. As a composition control report the expected fraction under uniform random order, 2ab/[n(n−1)] for a and b labels of each kind. Pool adjacent opportunities across blocks per date, then average dates equally. Keep the orientation recorder minus key throughout. A sensitivity retaining within-block pairs only if consecutive in **both** orders, disregarding which came first, checks whether replacements of neighbors are necessary. Report how many pairs survive.

At least 50 opportunities over five dates are required. With support, reject the proposed ten-point deficit if the difference is below 0.10. At or above ten points require every date deletion still positive for a candidate. Otherwise unresolved. Start time orders listed receiver events only. Labels can be mistaken and a missed annotation can hide an intervening start.

## Source, overlap and verification

[S19A](../../SOURCES.md#s19a-retagged-deployment) · Assayag, Gero, Paradise and Diamant (2026), Dominica Sperm Whale Project field data, retagged release aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93. No separate table licence identified. Use `S19A/roles.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Verify bytes before parsing. No source rows distributed.

From the [encounter register](../../tools/encounters.csv) take one view per date, 2014-04-16 sw106a, 2014-04-24 sw114b, 2014-04-29 sw119a, 2015-03-02 sw061b, 2015-03-19 sw078a, 2015-03-26 sw085a and 2015-03-31 sw090a, also 2015-04-01 sw091a, 2015-04-07 sw097a, 2015-04-10 sw100a, 2016-04-12 sw103a, 2016-04-24 sw115b, 2016-05-12 sw133a and 2016-05-13 sw134a. Match Tag exactly. Exclude all other views, including the other archive, from the score. No fitting or held-out dates. Local labels are retrospective. Missing annotations cannot establish silence. The headers, first source examples and related studies were seen before this plan. The recordings are reused. No new outcomes for this comparison were calculated. This is one of six exploratory questions on overlapping catalogues. Any candidate remains descriptive.

Both commands use an external data directory `D`. Recount the central paired comparison independently. Print losses and date results and give the range on deleting one date, without treating correlated calls as independent trials.

```sh
python3 -I experiments/switch-keys/run.py "$D/S19A/roles.csv"
python3 -I experiments/switch-keys/check.py "$D/S19A/roles.csv"
```
