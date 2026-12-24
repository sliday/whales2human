# Timing alone leaves all seven provisional 5722 links ambiguous

[Plan](id-fouranchor-plan.md) · [Frozen acoustic score digest](id-fouranchor-scores.sha256) · [Audit](id-fouranchor-audit.csv) · [Results](id-fouranchor-results.txt)

All seven had unique crop lengths. Removing that constraint leaves
2–47 other catalogue rows with all four marks aligned in each file.
The 174 alternative matches include 145 with the same 5722 label,
20 unlabelled, six 5561 and three 5720. These are counts of
clip–row combinations. Several rows can use the same physical
peaks and the same row can match several clips.

| Clip | Other complete matches | Same IDN | Other three-hit rows |
|---|---:|---:|---:|
|296|47|32|114|
|297|43|36|111|
|300|18|18|116|
|301|23|22|130|
|353|12|10|193|
|354|29|25|120|
|358|2|2|122|

## What does the acoustic check add?

Among the 28 proposed short crops, the original one-sample length
test alone and the full timing rule agree with the locator together
on 13. Timing admits one extra link (166, 5130) and withholds six
length-only links. Neither makes a conflicting selection. The
[#1011 locator](s07-join-audit/README.md) already uses length and
order, so high agreement is expected. The seven 5722 cases survive
the combined check but none needs timing to break a length tie.

Counts below are final claims after rejecting repeated row claims,
across all 362 clips. The normal column shows locator agreements
over claims. Controls show claims only. Moving the anchor by 30 ms
makes no change to the length-only procedure.

| Rule | Normal | Anchor −30 ms | Anchor +30 ms | Locator removed |
|---|---:|---:|---:|---:|
| Unique length, four-click winner |19/19|19|19|11|
| Length and timing, two-hit lead |14/14|0|0|2|
| Unique full four-click match, no length |1/46|8|11|47|
| As above with two-hit lead |0/0|0|0|0|

Without a length filter, 63 clips have unique matches before
rejecting repeated claims. All 45 disagreements after rejection
occur on clips provisionally linked to longer series. No displaced
timing-based claim agrees with the locator. On removal, four of
the 11 length-only alternatives and both combined alternatives
come from proposed four-click clips. None involves the seven
provisional 5722 clips. On those seven the length gate alone
already rules out every alternative on removal.

The search tests the [#1011 timing convention](s07-join-audit/score.py)
on all 818 valid short rows. Each must hit four distinct detections.
It retains a known start anchor, a detector tuned partly on these
recordings and the dependence of the final interval on duration.
The result isolates reliance on file length as an explicit filter.
It cannot verify an individual. No acoustic classifier was trained.

## Replay

Use the [fourjoin](id-fourjoin.md) instructions in this checkout
with the same S01 and S07 inputs D and Python environment. The large
intermediate score file is regenerated locally. Its digest was committed
at e58a5d77a before opening the locators for this comparison.

```bash
set -eo pipefail
F=experiments
python -IB experiments/id_fouranchor.py D "$F"
shasum -c experiments/id-fouranchor-scores.sha256
python -IB experiments/id_fouranchor_check.py D "$F" | cmp - experiments/id-fouranchor-results.txt
git diff --exit-code -- experiments/id-fouranchor-audit.csv
```

In the audit, ms zero denotes locator removal at the 500 ms anchor.
The scores store all duration candidates plus all short patterns
with at least three hits. Other patterns cannot alter either decision.
