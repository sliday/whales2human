# Removing the duplicate pulse leaves all eight remaining contexts shared

[Plan](id-markrescue-plan.md) · [Overlap](id-markrescue-overlap.csv) · [Marks](id-markrescue-marks.csv) · [Clips](id-markrescue-clips.csv) · [Pairs](id-markrescue-pairs.csv) · [Checks](id-markrescue-results.txt)

**No cross-type comparison survives.** On Feb 3 the sole 5561
5R2 crop 251 shares 61,772 raw samples with 5560 crop 227. Masking
the common 441-sample window 775 on both sides leaves 61,331
identical samples. All four remaining marks per side have their
**entire 1,764-sample context** present in the other crop, including
the pre-click background, gap and pulse. Both original detection
lists were unique. The problem is common recorded audio.

| Requirement | Clips | Pairs sharing type within a date | Cross-type date transitions |
|---|---:|---:|---:|
| Original panel |231|7|2|
| Four surviving pulse cuts |225|7|2|
| Also intact background and intervening samples |225|7|2|
| Four contexts clear of shared raw samples |112|5|0|
| Also all original markatlas exclusions |79|5|0|

The original transitions involve 5560 and 5561, with 1+1+3 on
Jan 23 or Feb 17 and 5R2 on Feb 3. Shortened series retain the
catalogue type only for this diagnostic. There was no reclassification.

[Window masking](https://github.com/DenisSergeevitch/whales2human/pull/2147)
removed repeated cuts from pooled features. Here propagate excisions
through the [#2144 clock](https://github.com/DenisSergeevitch/whales2human/pull/2144)
and test all retained raw contexts before any scoring. Of 1,275 marks,
38 share a cut. Among 1,237 remaining contexts, 409 intersect another
labelled crop on that clock. Exact variable 16-sample blocks matched
another 136 only outside the 231-file panel. The remaining 692 pass
this screen. The outside matches indicate archive reuse, not verified
contamination of the fitted catalogue.

The scan compares aligned 16-sample blocks in each context against
every offset in all other mono files 1–362. It can miss overlaps under
31 samples or constant runs, resampling and non-identical recordings
of the same event. No match cannot establish independence. Strict
eligibility also retains the [markatlas](id-markatlas.md)
original singleton requirements on both PCM graphs, unshared marked
windows, nonzero IDN and a unique optimum set. Neither an isolated
crop nor the catalogue establishes a physical caller. This
[marktypes](id-marktypes.md)
follow-up is a support check only.

## Replay

Python 3.11 and NumPy 2.3.5. Use ../inputs/S07 with original mono WAVs,
../inputs/id-pcmfolds-edges.csv from #2141 and
../inputs/id-sharedmarks-anchors.csv from #2144. Use ../research-id-markambiguity
at 4db5d7aeb and the included markatlas tables. The program checks input
digests and the original 93-clip strict inventory.

```sh
PYTHON=python3 sh experiments/id-markrescue-run.sh | cmp - experiments/id-markrescue-results.txt
git diff --exit-code -- 'experiments/id-markrescue-*.csv'
```
