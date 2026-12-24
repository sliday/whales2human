# Can catalogue intervals corroborate the adjusted acoustic name?

Exploratory audit for @alitsvin. [#1802](id-tailgate.md) used
per-name negatives and membership. [#2128](id-rejectpair.md)
tested reference stability. [#2130](id-blockreject.md) deleted
dates from a joint model including later dates. Pairmodal compared
forced quartets, [pairtiming](id-pairtiming.md) combined timing
features and [joint](id-joint.md) partitioned mixtures. Here test
agreement conditional on acoustic issuance from a fixed roster.

Before any timing votes reconstruct #1802 adjusted all-panel
decisions from [sequence](id-sequence.csv) for intact and each
single omission, rerunning every query under each roster. Freeze
23 January 2005 only. Use S01 duration and positive normalized
gaps at the committed S07 links. Count available names, support
for winner, two-way contests and complete rosters for same supplied
type/count, and count alone separately. Never restore an omitted
name. Report mixed PCM components, masked queries, intact known
and outsiders by channel. If supported, commit a separate vote
plan before scoring. A subset of candidates cannot represent
complete-roster agreement.

Run `python3 -IB experiments/id_audiotiming.py ../inputs`.
