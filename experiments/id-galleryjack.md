# Removing earlier gallery days did not beat the score gap

Local [plan](id-galleryjack-plan.md) · [Code](id_galleryjack.py) · [Decisions](id-galleryjack-decisions.csv) · [Deletion trace](id-galleryjack-trace.csv) · [Days and omissions](id-galleryjack-summary.csv)

**Reject the veto.** It retained the same number of correct
answers as ranking the original calls by the top-minus-second gap
within each query date and mask. On natural queries the veto kept
one absent-name error where the gap retained a wrong enrolled name.
All 24 retained natural hits occurred on February 18.

Keep the chronological #2198 folds with the #2144 weighted verifier.
No future queries enter the fit. Remove each earlier scoring day
in turn while keeping the fitted model and scaling fixed. This
tests the gallery alone. It leaves information from removed days
in the fitted weights. The deployed candidate list and all budgets
start from identical full-gallery calls at .80. The score and gap
controls are retrospective batch rankings at matching volume.

| Schedule and rule | Calls | Hits | Wrong enrolled | Hidden | Other absent |
|---|---:|---:|---:|---:|---:|
| Natural, original |43|32|3|0|8|
| Multi-date winner |36|32|2|0|2|
| Survive every deletion |25|24|0|0|1|
| Score at 25 |25|24|0|0|1|
| Gap at 25 |25|24|1|0|0|
| Omission, original |60|38|2|14|6|
| Multi-date winner |58|38|2|14|4|
| Survive every deletion |35|31|1|2|1|
| Score at 35 |35|28|1|5|1|
| Gap at 35 |35|31|1|2|1|

Natural folds cover 132 enrolled and 12 absent queries. Mask
folds reuse clips across 161 enrolled, 132 deliberately hidden
and 12 other absent trials. The 25 and 35 retained calls leave
119 and 270 abstentions. Ranking only multi-date winners by gap
at those same budgets gave the veto's exact category totals on
both schedules. The three masked hits gained against top score
all came from February 3. No advantage remained with it excluded.

## First applicable veto per call

| Schedule | Winner disappears | Too few rivals | Changed or tied | Below .80 | Kept |
|---|---:|---:|---:|---:|---:|
| Natural |7|0|4|7|25|
| Omission |2|0|11|12|35|

The disappearing winners cost zero hits. The other vetoes lost
eight natural and seven masked hits. The 552 individual deletions
of 103 original calls share training data. They are sensitivity
checks, not independent trials. The few days with mixed outcomes
limit any inference about future performance.

| Date in 2005 | Natural retained hits / errors | Mask retained hits / errors |
|---|---:|---:|
| Feb 1 |0 / 1|0 / 1|
| Feb 2 |0 / 0|0 / 1|
| Feb 3 |0 / 0|5 / 1|
| Feb 7 |0 / 0|0 / 0|
| Feb 17 |0 / 0|0 / 1|
| Feb 18 |24 / 0|26 / 0|
| Mar 2 |0 / 0|0 / 0|

## Replay

Python 3.11, NumPy, SciPy, scikit-learn 1.7.2. Run
`python3 -IB experiments/id_galleryjack.py ../inputs` with
[PCM edges](https://raw.githubusercontent.com/alitsvin/whales2human/cfe16459a3ecb736d6f6f8a968b207cd2ed27646/experiments/id-pcmfolds-edges.csv)
and [frozen decisions](https://raw.githubusercontent.com/alitsvin/whales2human/bce7b181c5c73be828c843e850fdbc51d6ce5102/experiments/id-priorcut-decisions.csv)
in the input directory. All 449 original decisions matched and a
second run produced byte-identical tables. An independent recount
from the trace reproduced all survival and disappearance indicators.

## Dependence on the reference recordings

[Component weighting](id-gallerydepend.md) traced all 24 natural hits
to 23 recording components of label 5703 on February 18. Keeping one
[reference per component](id-galleryrare.md) preserved all decisions.
Keeping only one clip per label and day changed both errors and
issuance. Across 2,000 [random orderings](id-galleryrange.md), errors
after the veto exceeded the full gallery in 1,751 natural and 1,878
masked draws. These are sensitivity counts on the same recordings.

## Could the gap quota be set in advance?

The [past-only support audit](id-galleryfuture.md) replays each
mask on earlier days. After requiring a usable history, only one
day in each schedule retained some but not all original calls.
No future quota was fitted. The matched-volume comparison remains
a retrospective benchmark.
