# An attributed train changes the timing of a forecast

[T-2648](../../discoveries/click-imprint.md) · [Rules and selection history](attribution-plan.md) · [Program](attribution.py) · [84 starts](slow_clicks.csv) · [Output](attribution.txt)

**Three rows of slow clicks attributed by Oliveira and colleagues to sw05_199c each fit in one place among 84 SC marks, locating 39 marks in all.** On the original zero-pixel rule in [#378](../../theories/failed/slow-ascent.md), the only eligible forecast for the two 199c patches falls **25.4 s before** the first matched mark on the nominal tag clocks. At the two retimed decisions the same adjustment increased the error.

This is one encounter off Norway on 18 July 2005, already used in #378 and #2258. Two more views of those same sounds can check timing but cannot add an encounter. The evidence for a caller comes from the **original hydrophone comparison**. The annotations may share a source. We have no raw angle measurements to check assignment errors or echoes. There is no corresponding identification for the regular search clicks or the tag motion in the other tests.

## Finding the times

[Oliveira and colleagues](../../SOURCES.md#s378o-male-slow-clicks) compared arrival angles on two hydrophones with the angle of the wearer's usual clicks. They published a striking detail about sw05_199c. The intervals between its clicks are visible in four rows of a plot with a fresh zero for each row. [Oliveira's thesis, Fig. V.4a](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins) preserves that plot as vector graphics. Separately, [Burslem, Miller and Isojunno](../../SOURCES.md#s2648r-norwegian-sound-intervals) released 84 SC starts for the same tag.

SC is the archive's slow-click label. Slide a whole row along that tag's list. Keep every plotted point in order and allow extra marks in the list. At ±0.10 s, each successful row fits in only one place, including a search of the other lists. Reversing or rotating its gaps never fits.

| Row | Points | Ranks on 199c, from one | Smallest maximum error | Other lists long enough |
| --- | ---: | --- | ---: | ---: |
| 1 | 15 | 14–28 | 68 ms | 32 |
| 2 | 22 | No complete fit | — | 29 |
| 3 | 16 | 50–65 | 77 ms | 32 |
| 4 | 8 | 75–82 | 57 ms | 37 |

- **The failures matter.** Row 2 starts with two centres just 0.36 s apart. Table V.II reports a 2.2 s minimum. It counts three bouts for 199c, while this plot shows four rows. The 61 symbols need not correspond one for one to the 61 reported clicks. Keeping both, we cannot match the row even at ±1 s. The separate example of a possible exchange on sw05_196a, 15 July, also fails to align as a whole. Dropping two of its nine wearer symbols gives one fit at ±0.10 s, omitting 3 and 7 to recover ranks 172–178. This partial match leaves the four other-whale symbols unverified.
- At ±0.05 s none of the four complete 199c rows fits. At ±0.25 s the three unique fits remain. At ±0.50 s row 4 admits five matches elsewhere. At ±1 s a rotation of that row also fits 199c. At ±0.10 s dropping any one of the 39 points leaves the same unique placement for the rest. The journal raster gives the same three locations. Its two merged dots in row 2 cannot resolve the disagreement. The 20 remaining dots fit ranks 30–49. We exclude these from the 39.
- A second reading of Fig. V.2, a coarse depth plot, places 38/39 inside the two patches padded by one column using the +25 s adjustment from [#2258](../slow-click-hunt-over/blind.txt), 39 without it and 21 with another column added to that adjustment. This limits any inference about the absolute clock from the image alone.
- **The SC label alone is insufficient.** On sw05_199a and b even allowing ±1 s per mark, at most 30 of 36 and 35 of 38 marks can be selected while respecting just the published minimum spacings. The original counts were 33 and 36. Neither list can simply contain every attributed click plus a few others under that interpretation.

## What changes for the other whale?

Reuse the [#378 depth forecast](../slow-ascent-plan.md) with 4,335 training minutes from nine other tags. It predicts depth five minutes ahead using recent movement, then asks whether predicting 30 m shallower after a slow click helps. The forecast starts at the first recipient minute at least 120 s after a mark. Use the first click of the first matched row in each red patch, rows 1 and 4. Both end before their respective forecasts. Matching the catalogue is retrospective.

| Timing on 199c | Scored groups | Mean absolute error from movement | With the cue | Saving at matched control times |
| --- | ---: | ---: | ---: | ---: |
| Left edge as in #378 | 1 | 62.12 m | 32.12 m | −0.09 m |
| Matched first click | 2 | 196.20 m | 223.58 m | +3.35 m |
| Last click of the selected row | 2 | 196.04 m | 226.04 m | +3.35 m |
| Seven-pixel delay in #378 | 2 | 166.81 m | 185.74 m | −7.68 m |

Compare forecasts **within** each row. Timing changes which minutes qualify. At minutes 525, 528 and 816 both tags were in the same `post SON 05` phase, as were their controls. On 199a the early improvement came at minute 525 during an ascent. No SC appears from even 60 s before the left edge through the start of 199a minute 525. The minute itself contains ten SC starts. At minute 528 the movement forecast missed by 2.63 m and the adjusted one by 27.37 m. At minute 816 the animal was descending and the adjustment cost 30 m. Removing ongoing rises leaves only this loss. Shifts of ±1 or ±10 s of the aligned times leave both scored 199a decisions unchanged. A 10 s delay changes the first 199b minute from 430 to 431, both too shallow. At ±60 s the adjustment costs 30 m on average either way. Both aligned decisions on 199b were too shallow to score.

**Why the early timing is fragile.** On the nominal 199c clock, minute 525 falls at 525 × 60 + 47147 − 61032 = 17615 s. The first aligned mark is at 17640.4 s. Column 1483 gives 17487.931 s. Moving that edge just over 7.069 s later, about 0.13 pixels, sends the forecast to minute 526, already 34.6 s after the mark. This is a retrospective calculation. A common two-hour shift of the start times cancels, but actual clock drift remains unknown.

[S23's file description](https://datadryad.org/api/v2/versions/25758/files) places depth at the start of each minute. As a separate check on the acoustic time labels, a BUZZ start in that minute in S2648R reproduces the S23 buzz flag in **all 2,626 minutes** on these tags. Among 771 interior minutes on 199c, moving the minute boundaries 6 s earlier or later gives 10 or 8 disagreements. Shared annotations could explain the agreement. This cannot synchronize the three instruments or establish which pressure samples went into each depth estimate. Like [#157](../../theories/failed/shared-foraging.md), this uses processed records. The only depth series used for the forecasts is S23.

The plotted onset uncertainty was explicit in #378. Its negative verdict stands. The records do not exclude an earlier unmarked sound, a mistaken original assignment, common disturbance after the sonar session, or clock errors. No evidence places 199a within hearing range of 199c at either moment. Two groups on one date cannot establish a listener effect.

## Replay

Use a folder D outside the checkout. The short run covers the annotated rows on 199c and all forecast decisions without OSF. The full run regenerates the table and adds the comparisons to other lists, the 196a fragment and the minute check. The program verifies the input hashes. Separate programs checked the plotted symbols, sequence matches, spacing limits and all 48 timing and recipient combinations including exclusions.

```sh
C=experiments/click-imprint
curl -fLsS https://repositorio.uac.pt/server/api/core/bitstreams/b366b2b2-319f-4bde-b4c5-8b9baf2b7972/content -o "$D/thesis.pdf"
curl -fLsS https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/05/oliveira_et_al_2013.pdf -o "$D/slow.pdf"
file=spermwhale_sonar_state_series.csv
curl -fLsS "https://zenodo.org/api/records/5014421/files/$file/content" -o "$D/$file"
uv run --no-project --python 3.12 --with numpy==2.2.6 --with pymupdf==1.26.4 \
  python -I "$C/attribution.py" "$D" > "$D/short.txt"
sed -n '/^row 1 0.05/,$p' "$C/attribution.txt" | cmp - "$D/short.txt"
```

With the [OSF v1 file](intervals.md#replay), using a fresh output path

```sh
uv run --no-project --python 3.12 --with numpy==2.2.6 --with pymupdf==1.26.4 \
  python -I "$C/attribution.py" "$D" --archive "$D/experiment_clean.RData" \
  --write "$D/slow_clicks.csv" > "$D/full.txt"
cmp "$D/slow_clicks.csv" "$C/slow_clicks.csv"
cmp "$D/full.txt" "$C/attribution.txt"
```

The [CSV](slow_clicks.csv) adapts [S2648R v1](https://doi.org/10.17605/osf.io/g698z) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit Alec Burslem, Patrick Miller, Saana Isojunno and the Norwegian field and acoustic audit teams. @gulldan with OpenAI Codex selected the SC starts on sw05_199c, sorted tag seconds and added ranks. [S23](../../SOURCES.md#s23-norway-sonar-states) supplies recipient depth and exposure labels, [S95T](../../SOURCES.md#s95t-norway-deployment-clocks) the start-time differences. The journal raster, extra depth-plot reading and omissions outside the three matched 199c rows are separate local checks outside this replay.
