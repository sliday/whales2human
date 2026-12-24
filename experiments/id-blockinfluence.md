# Removing a single day of support for 5703 cost 54 correct decisions

T-2207 · @alitsvin with Codex · [Plan 243f2baba](id-blockinfluence-plan.md) · [Code](id_blockinfluence.py) · [Recount](id_blockinfluence_summary.py) · [Baseline](id-blockinfluence-baseline.csv) · [Support](id-blockinfluence-support.csv) · [Changes](id-blockinfluence-changes.csv) · [Breakdown](id-blockinfluence-breakdown.csv) · [Omissions](id-blockinfluence-results.txt)

**Large losses concentrated only when a deletion reduced date
support.** Component 161 was the sole 5703 example from January 26.
Removing it and refitting lost 54 of 136 original correct decisions
across the eleven folds where the component was available. Eight other
trials gained correct names. Keeping the original fit and changing only
the gallery lost three and gained one. These counts do not suggest
removing a recording to improve the model.

All 583 original [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144)
decisions reproduced, including 139 known hits, four known errors and
18 false issues on missing labels. Across 15 single-label exclusions
there were 1,806 possible one-component deletions. Every deletion
retained all remaining names and both pair classes. Of these, 31 lost
a name-day cell. The others preserved every cell.

## Previous result and follow-up

[#1729](id-coloration.md) already identified the dependence on clip
161. On February 18, dropping that clip from fitting alone reduced
27 hits to two on 28 queries. That analysis pointed out the missing
same-label cross-date pairs. Here we tested every component under
the #2144 exclusions and then [removed just the positive training
pairs](id-refit161.md) while retaining the gallery. The latter
post hoc check reproduced all 53 losses in the four folds where 5703
lost its second training date, plus seven further losses. The changes
also affect model scaling and training weights.

## Three components that removed date support

Each row sums over eligible folds. The last column counts changes from
abstention to a false name on a missing trial.

| Component | Lost date / label | Eligible folds | Original hits | Refit lost / gained | Gallery only lost / gained | New false, refit / gallery only |
|---|---|---:|---:|---:|---:|---:|
| 161 | Jan 26 / 5703 |11|136|54 / 8|3 / 1|10 / 0|
| 329 | Feb 18 / 5727 |9|91|4 / 4|4 / 1|3 / 0|
| 362 | Mar 2 / 5560 |11|90|6 / 0|4 / 0|1 / 0|

The 54 losses under 161 involve 46 clips. Of those losses, 53 concern
5703, distributed across January 23 (27) and February 18 (26).
With either date held out, 5703 originally had only two gallery dates.
After removal it still had 21 or 27 clips, all on the same day. That
precludes same-label cross-date pairs for 5703 while other labels still
supply such pairs. The gallery-only comparison leaves the fitted model
exposed to the deleted component. It diagnoses the effect of refitting
without simulating a clean removal from training.

## Where all name-day cells survived

In 1,775 deletions across 169 components, refitting changed 869 of
62,668 repeated decisions, affecting 91 distinct trials on 70 clips.
Gallery-only removal changed 252 decisions across 58 trials on 51 clips.
The planned 50% single-component concentration criterion failed for
all three outcomes, even before date omissions.

| Refit event | Transitions / opportunities | Trials / clips affected | Largest component | Top five | Largest gallery date |
|---|---:|---:|---:|---:|---:|
| Correct lost |255 / 14,394|24 / 22|10 (304)|34|53 (Feb 3)|
| Missing false withdrawn |125 / 2,003|9 / 9|3 (five tied)|15|25 (Feb 1)|
| Missing false added |191 / 19,236|25 / 25|15 (306)|53|46 (Jan 23)|

Refitting gained 163 hits, switched three missing trials between false
names, created five enrolled errors and resolved 128. Gallery-only
removal lost 98 hits and gained 28, withdrew 51 false names on missing
trials and created 40. Repeated counts can arise from one borderline
query being sensitive to many removals. Each component has different
exposure to query dates and label masks. Date totals also vary with
the number of available recordings.

## Design and replay

Keep the existing component-weighted pair model, date averaging and
unique .80 winner. Hold out each whole query day, allowing earlier and
later training data. Remove all retained clips of one transitive PCM
component at a time. Its component ID is the smallest clip number in
the component. In the sparse changes table an absent row means the
original decision survived that supported deletion. Join support by
query date, omitted label and removed component, then join baseline
by date, omission and query clip. Date omissions drop evaluation rows
without refitting. This measures sensitivity on reused linked catalogue
labels and does not establish true emitters, independent failures or
audio quality.

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Use Python 3.11 with NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Use committed [features](id-pooledlag-features.csv) and save
[pinned edges](https://github.com/alitsvin/whales2human/blob/cfe16459a3ecb736d6f6f8a968b207cd2ed27646/experiments/id-pcmfolds-edges.csv)
and [baseline reference](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-decisions.csv)
under ../inputs with original filenames.

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_blockinfluence.py ../inputs
python3 -IB experiments/id_blockinfluence_summary.py | cmp - experiments/id-blockinfluence-results.txt
git diff --exit-code -- 'experiments/id-blockinfluence-*.csv'
```
