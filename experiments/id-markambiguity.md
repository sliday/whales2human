# Equal timing scores permit different feature windows in 64 of 231 clips

[Plan](id-markambiguity-plan.md) · [Clips](id-markambiguity-clips.csv) · [Every tied set](id-markambiguity-sets.csv) · [History](id-markambiguity-folds.csv) · [Recount](id-markambiguity-results.txt)

The [#1399 extractor](id_pulse.py) takes the lexicographic maximum
of hits, scale and offset. Different grid choices often pick the
same detections. Of 231 files, three have a unique grid optimum,
164 have multiple grid optima with the same cut centers, 47 have
two different center sets and 17 have three. Only clip 152 misses any
predicted marks (nine of ten recovered with three different missing
positions). Its 2,299-sample maximum ordered shift includes a gap
in alignment.

Every one of 1,275 published centers and every one of the 231 × 40
[#2221 inputs](id-pooledlag-features.csv) was reproduced to within
1e-12. [The verifier](id_verifier.py) uses the detected gaps divided
by their sum, padded to nine, 30 bins of the mean absolute normalized
autocorrelation, and the strongest lag from 89 to 220 samples. Its
441-sample cuts begin 88 samples before each detection. The earlier
[#1395 spectrum](id_waveform.py) used different windows.

241 ordered positions can change. Fourteen files allow a new cut
disjoint from **every** original cut. This does not distinguish
a later pulse from another emission. The strongest lag can change
in 28 clips, most by at most four samples. The largest jumps are
64 samples in clip 176 and 33 in 110, both labelled 5560.

| IDN | Original | Unique sets retained | Remaining components | Changed strongest lag |
|---|---:|---:|---:|---:|
|5130|16|16|16|0|
|5560|84|44|42|19|
|5561|52|31|30|7|
|5703|49|48|42|0|
|5727|30|28|27|2|

The uniqueness condition changes the population. It retains 167
clips across 130 of 172 original PCM components. On Jan 23 it
retains 4/22 for 5560. On Feb 17 it loses all four 5561. All five
labels retain some history, including clip 161, the sole Jan 26
5703 example. Its ten grid optima give the same five marks.

With both history and queries restricted, natural chronological
support falls from 144 to 111 across the same seven evaluation days,
including all twelve new queries. The five 5560 masks fall from
105 to 73 queries (74 to 52 absent including collateral component
removal). The 5703 mask keeps 28, including 27 absent. Mask counts
reuse queries. No model was fitted. The audit measures availability
of the original catalogue labels.

## Replay

In this PR checkout, use S01 and mono S07 in ../inputs from [sources](../SOURCES.md),
[#2144 anchors](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv)
at 5147a3601 and [#2141 edges](https://github.com/alitsvin/whales2human/blob/cfe16459a3ecb736d6f6f8a968b207cd2ed27646/experiments/id-pcmfolds-edges.csv)
at cfe16459a. Place both CSVs in ../inputs. Python 3.11, NumPy 2.3.5, SciPy 1.17.1.

```sh
python -IB experiments/id_markambiguity.py ../inputs \
  ../inputs/id-sharedmarks-anchors.csv \
  ../inputs/id-pcmfolds-edges.csv | cmp - experiments/id-markambiguity-results.txt
git diff --exit-code -- 'experiments/id-markambiguity-*.csv'
```

## Do the choices change?

[Alternative query cuts](id-markstress.md) changed seven forced
rerank decisions on the 144 natural queries. Choosing among tied
sets separately for each query gives a retrospective range of 89–96
correct choices around the original 92. Only one query crossed the
0.80 score cutoff.

[Excluding ambiguous training clips](id-markfit.md) with the original
queries reduced 92 correct choices to 73. Label 5560 alone fell
from 40 to 20. [Changing one stage at a time](id-markhybrid.md)
gave 91 correct when only the shortlist used filtered training and
70 when only the final classifier did. These forced choices include
12 newcomers without a correct candidate. The agreement rule kept
34 calls in each full fit, with three original and four filtered errors.

[Matched random exclusions](id-markdrop.md) removed the same numbers
from each label and date. The mean was 81.24 correct across 199 draws.
Ten draws scored 73 or below. Omitting Feb 1 reduced the gap between
random and actual exclusion from 8.24 to 1.30.

[Averaging tied feature vectors](id-markmean.md) kept all 231 clips
but reduced forced rerank hits to 81. At 0.80 with agreement, correct
calls stayed at 31 while errors increased from three to eight. The
additional errors include four more newcomer assignments. These
checks do not justify changing the default selection rule.

## Which records and features matter?

[Restoring three clips](id-markinfluence.md) from one shared recording
component to the filtered history raised the forced score from 73 to
92. Removing that same component from the full history changed 92 to
91. The large gain depends on the depleted reference set.

[Separating features](id-markfactor.md) showed that averaging just the
30 autocorrelation bins in historical clips reproduced all five extra
agreement errors. All five queries had unique timing matches. The
finalist pair stayed fixed. Three leading names changed and two
unchanged leaders crossed 0.80. Four errors concerned the same new
label on Feb 1.

### Sensitivity to individual recordings

[Single edits](id-marktrace.md) show how changing the feature curve of
a third label can alter the decision between two others. No single edit
both produced and reversed the same extra error.
[Requiring unanimous refits](id-markvote.md) retained three of 34
answers, including one error. [Component 161](id-mark161.md) explains
25 withdrawals on February 18 alone. Omitting it from verifier training
eliminated all 21 cross-day positive pairs for 5703. All 28 first choices
on that date stayed correct, but only three passed the gate instead of 27.
