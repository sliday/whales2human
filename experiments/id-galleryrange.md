# The first clip exaggerated the usual error increase under thinning

Post hoc [plan](id-galleryrange-plan.md) · [Code](id_galleryrange.py) · [Quantiles and ranges](id-galleryrange-summary.csv) · [Draw totals](id-galleryrange-draws.csv)

After the date veto, **1,751 of 2,000 natural draws and 1,878
masked draws made more errors than the full gallery**. The first
clip gave 11 and 32 errors, near the 95th percentiles. Random
thinning also often added hits because it changed issuance. This
is a sensitivity check on the fixed recordings, without a common
quota or population confidence intervals.

Use [galleryrare](id-galleryrare.md) with one preassigned random
ordering per draw shared across all queries and masks. Pick the
first eligible clip within each historical name-date cell. The
weights remain those of the original full training fold.

| Schedule and outcome | Full | First | Median | 5th–95th | Min–max |
|---|---:|---:|---:|---:|---:|
| Natural hits |24|26|29|7–37|0–48|
| Natural errors |1|11|5|1–11|0–18|
| Natural refusals |119|107|109|99–133|82–143|
| Masked hits |31|34|36|15–46|2–54|
| Masked errors |4|32|15|4–33|0–50|
| Masked refusals |270|239|254|228–279|210–303|

The table gives marginal veto outcomes. Of the 305 dependent
masked trials, hidden errors alone ranged from 0 to 34 with
median 10 versus two in the full gallery. Natural hits fell
below the full count in 327 draws, masked hits in 601.
Before veto, median hits / errors / refusals were 44 / 28 / 71
on 144 natural queries and 51 / 48 / 205 under masks. The summary
includes every raw and veto range and separates wrong enrolled,
hidden and other absent names.

## The February 18 return

Natural veto hits on 5703 ranged from 0 to 26 (median 26) versus
24 with full scoring. In 647 draws one false 5703 issue survived.
Masked veto hits on 5703 ranged from 2 to 26 (median 25) versus
26 with full scoring. No false 5703 issues survived the masked veto.

Excluding February 18 queries removes every 5703 hit. Natural
veto hits on the remaining 116 queries ranged from 0 to 21
(median 4) versus zero in the full gallery. Masked veto hits
on 249 remaining trials ranged from 0 to 28 (median 11) versus
five. Median errors remained 5 and 15. The change in false
issues extends beyond this one return. Repeated masks and common
gallery clips make the trials dependent.

## Replay

Run `python3 -IB experiments/id_galleryrange.py ../inputs` with
the [galleryjack](id-galleryjack.md) inputs and environment and
the galleryrare decisions in the same experiments directory.
An optional second argument specifies their path. All 449 original
and first-clip controls matched, including veto decisions. Rerunning
the scalar galleryrare scoring with the first random ordering
confirmed its hit and refusal totals on every subset. Each draw
accounts for all queries. Draws are numbered 1 through 2000.
