# Thinning the gallery to one clip per date increased false assignments

Local [plan](id-galleryrare-plan.md) · [Code](id_galleryrare.py) · [Reference cells](id-galleryrare-cells.csv) · [Decisions](id-galleryrare-decisions.csv) · [Dates and matched volumes](id-galleryrare-summary.csv)

**One clip per date and label failed the preservation test.**
Its natural veto retained all 24 original hits, but at matched
masked volume it admitted one extra hidden name. Taking the lowest
numbered clip per component instead left every original issue and
abstention unchanged. It retains all distinct recording components
within each label and date.

Keep #2198 training and standardization frozen within each date
and mask. Replace only the references used to score queries.
Of 213 label-date cells counted across folds, 51 contained several
clips in at least one #2141 component and 185 contained multiple
components. The lowest clip number avoids using scores to choose.
It is an arbitrary choice and can track recording order.

## Original .80 volume

| Schedule | Gallery | Hits / calls | Wrong enrolled | Hidden | Other absent | Correct 5703 |
|---|---|---:|---:|---:|---:|---:|
| Natural | All |32 / 43|3|0|8|27|
| Natural | One |34 / 62|16|0|12|27|
| Natural | All, veto |24 / 25|0|0|1|24|
| Natural | One, veto |26 / 37|4|0|7|26|
| Masks | All |38 / 60|2|14|6|27|
| Masks | One |50 / 123|12|49|12|27|
| Masks | All, veto |31 / 35|1|2|1|26|
| Masks | One, veto |34 / 66|3|27|2|20|

The 144 natural queries and 305 masked trials reuse the same
recordings. In natural scoring one fresh false 5703 assignment
on February 17 survived the veto. All correct 5703 calls were
on February 18. The earlier January 23 cell held 21 clips in
15 components, reduced to clip 76. January 26 held only clip 161.
Hiding 5727 purged shared components and changed the first cell to
16 clips in 12 components, reduced to clip 83. All six lost veto
hits were in that masked 5703 return. Nothing here isolates an
effect of gallery size from the particular representatives.

## Equal count within each day and mask

Before the veto, rank each method's calls by its gap at the
common minimum count. Natural full versus single gave 32 versus
30 hits at 43 calls. Masked gave 38 versus 40 at 60 calls,
including 14 versus 17 hidden errors. Separately match all veto
rules and the original full gap baseline to the smallest count.

| Schedule | Full gap hits | Full veto hits | Single veto hits | Common calls |
|---|---:|---:|---:|---:|
| Natural |24|24|24|25|
| Masks |25|25|24|29|

At the latter quota the single veto retained three hidden errors
versus two for full veto, with the additional one on February 3
when hiding 5561. All three methods had 20 masked hits on 5703.
The quota itself removes the six-hit difference on February 18.

## Replay

Use the [galleryjack](id-galleryjack.md) inputs and environment.
Run `python3 -IB experiments/id_galleryrare.py ../inputs` next to
its decisions CSV, or give that CSV as a second argument. All
449 full calls and vetoes matched. A second run reproduced all
tables. An independent component reconstruction checked the
representatives in every cell.
