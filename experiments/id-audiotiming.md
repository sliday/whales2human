# Timing agreement keeps seven extra masked errors at matched workload

**No complete gallery supports a same-type timing check.** Pooling
by click count alone admits five-click calls. In this weaker test,
shape agreement retains 18 correct names and 17 masked errors.
Acoustic cost alone at the same daily quotas retains 18 and 10.
All seven excess errors involve masking 5561. Six arise on
February 3 and one on February 17.

## Coverage before voting

Replayed [#1802 adjusted](id-tailgate.md) with its 78 January 23
references. Of 137 later known clips, 72 had correct offers and
11 incorrect. Hiding the entire query name gave 66 false offers.
No offers on 16 clips from 5130. Both 2007 channels share the
same 13 clips. The table counts offers with any history for the
winner, then with a competitor too, then all original candidates.
Type means the supplied category including NOISE.

| Offer set | Issued | Type + count | Count only |
|---|---:|---:|---:|
| Intact known |83|73 / 61 / 0|82 / 75 / 59|
| Masked |66|37 / 35 / 0|60 / 59 / 59|
| 2007 each channel |5|1 / 1 / 0|5 / 4 / 4|

Incomplete support alone loses 23 hits, one wrong known name,
seven masked errors and one later error per channel. The complete
intact set has 49 correct and ten wrong. [Reference counts](id-audiotiming-references.csv)
for 5560, 5561, 5703 and 5727 are 16, 19, 1 and 16. The sole
5703 clip occurs in a mixed component. Removing mixed references
would eliminate every complete intact roster.

## Conditional decisions on complete support

Each entry gives correct / incorrect intact and masked errors.
Controls retain the veto's number of offers per date, channel
and roster across **all** eligible clips before checking labels.
The random column gives expectations. Acoustic takes the lowest
winner costs. Different vetoes can assign different quotas.

| Test clips | Veto | Agreement | Random | Acoustic |
|---|---|---:|---:|---:|
| All | Shape |18 / 1 and 17|16.77 / 2.23 and 15.23|18 / 1 and 10|
| All | Duration |18 / 1 and 10|17.61 / 1.39 and 11.56|18 / 1 and 2|
| Unmixed | Shape |15 / 1 and 11|14.26 / 1.74 and 9.94|15 / 1 and 8|
| Unmixed | Duration |15 / 0 and 4|14.26 / 0.74 and 3.89|15 / 0 and 0|

Unmixed excludes test components containing multiple catalogue
labels before forming quotas, leaving 38 known and 30 masked
offers. References remain fixed. Across all clips, 10/18 shape
hits come from 5703 and none from 5560. **Correction:** the 5703 hits comprise one on January 26 and nine on February 18. The tenth hit on February 18 belongs to 5727. The totals are unchanged. Both
vetoes reject all four eligible 2007 errors per channel. Their
zero quotas give the same result under either control.

[Reference sensitivity](id-audiosingle.md) attributes ten of 18 correct shape confirmations to the only five-click reference for 5703. It connects indirectly to a different label through clip 126. The two differently labelled endpoints share no samples directly. Excluding mixed training components leaves no complete original roster.

[Pulse audit](id-audioanchor.md) places the overlap outside the marked coda spans. All ten 5703 confirmations survive tied peak choices, but S01 guided peak detection. These are not independent source labels.

[Conditioning on annotations](id-audionoise.md) leaves no contrast for 5703. Each of the two dates has only that label among the 5-NOISE offers. All ten confirmations persist under every within-category timing permutation. Excluding noise categories leaves no complete count-matched roster.

[Paired masking](id-audiopaired.md) compares 31 clips with a correct offer and a false replacement under masking. Shape agreement retains the correct name alone on zero clips, both on five and the replacement alone on five.

[Paired rank control](id-audiotwins.md) reduces masked errors from 66 to nine after warmup while keeping 67 hits and 11 errors. All original offers take the minimum attainable rank. The change in roster size separates the paired ranks, so the apparent gain cannot establish rejection of a natural outsider.

[Equal roster sizes](id-audioswap.md) expose the cost of the veto. It removes 189 of 256 correct decisions across 411 available trials while cutting hidden errors from 66 to nine across 137 clips.

## Reproduction and limits

[Coverage plan 4afafa131](id-audiotiming-plan.md) · [Vote plan c441181ae](id-audiotiming-vote-plan.md)
· [Code](id_audiotiming.py) · [Offers](id-audiotiming-coverage.csv)
· [Votes](id-audiotiming-votes.csv) · [Date and label results](id-audiotiming-summary.csv)

From the repository root use Python 3.11 and `../inputs/S01/DominicaCodas.csv` from Sharma et al. and the Dominica Sperm Whale Project ([S01](../SOURCES.md#s01-dominica-dialogues)). Use the committed [S07](../SOURCES.md#s07-wham-clips) derivatives from Paradise et al. and DSWP. Save the [#2141 overlap edges](https://github.com/alitsvin/whales2human/blob/da170a85669c504aa3ad171b0011813e78023549/experiments/id-pcmfolds-edges.csv) at `../inputs/id-pcmfolds-edges.csv`. The script verifies input checksums.

Run `python3 -IB experiments/id_audiotiming.py ../inputs`
with S01 and local #2141 id-pcmfolds-edges.csv. Use committed
[sequence costs and ranks](id-sequence.csv) and [clip links](s07-join-audit/clip-rows.csv).
Use original overlap components in 2005 and sequence parts in
2007. Compare median distance in normalized S01 intervals or
absolute duration only within the roster left after masking.
These S01/S07 recordings and catalogue assignments (Sharma et al.,
Paradise et al. and DSWP, CC BY 4.0) recur across experiments.
Timing and pulse scores use distinct features but can share
label evidence, audio and recording conditions. This retrospective
workload comparison cannot establish caller identity independently.
