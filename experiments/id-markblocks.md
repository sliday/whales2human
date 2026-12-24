# The only additional unmixed PCM component cannot supply a second date

[Plan](id-markblocks-plan.md) · [Component inventory](id-markblocks-blocks.csv) · [All ten pairs](id-markblocks-pairs.csv) · [Attainable cells](id-markblocks-cells.csv) · [Totals](id-markblocks-results.txt)

The union of #2141 and #2144 on 231 labelled S07 mono crops has 172 components. All identical anchor windows lie within these components. Before examining peak ambiguity, reject all 45 mixed-label components containing 103 clips. Of the 127 remaining components, 33 have no unique detection list. This leaves 94 admissible components comprising 95 clips.

Only component 347 permits a choice. Both 347 and 348 are labelled 5703, type 7i, on 18 February 2005. Thus the earliest and latest numeric representatives exhaust all possibilities. Each adds just one representative to the 93 singletons of markatlas. Neither supplies a second label of type 7i that day.

Every possible choice leaves exactly the same five shared day-type cells and **zero of ten label pairs with the same type on two dates**. No acoustic scoring is justified under the plan. These are bounds under the specified exclusions. Membership in an unmixed component is not independent confirmation of the emitting animal. Original recording IDs and independent per-coda source labels remain necessary.

## Replay

As in [markatlas](id-markatlas.md), use S01, #2141 edges and #2144 anchors under ../inputs plus markambiguity 4db5d7aeb sets. Standard library only.

```
python3 -IB experiments/id_markblocks.py ../inputs ../research-id-markambiguity/experiments/id-markambiguity-sets.csv | cmp - experiments/id-markblocks-results.txt
git diff --exit-code -- 'experiments/id-markblocks-*.csv'
```
