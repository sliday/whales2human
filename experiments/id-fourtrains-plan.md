# Can within-train shape select the correct four detections?

The preceding fouranchor test found 174 alternative full timings
on seven provisional 5722 clips. That number counts catalogue rows.
The number of physically distinct peak sets remains unknown.
#1011 verifies a locator and #1395 uses duration. #2300 compares
autocorrelation profiles for supplied groups and names. #2159
compares supplied doublets and #2186 reranks seven-peak groupings.
Here we compare four-click **single** trains without duration.

1. For all 362 clips and 818 four-click rows enumerate every distinct
   ordered set of four detector samples allowed by the same #1011
   anchor, offsets, scales and ±2 ms tolerance as fouranchor. Collapse
   repeated grid alignments and identical sample sets before ranking.
   No length filter, dates, locators, row numbers or IDs in selection.
   Confirm the total full row matches per clip against fouranchor.
2. On each detector center take 441 raw samples, remove the mean,
   apply a Hann taper and L2-normalize FFT magnitudes at 2–19 kHz.
   Rank sets by mean of six pairwise cosine similarities (larger wins).
   Baseline is mean log raw RMS after mean subtraction, before taper.
   Incomplete or zero windows are unsupported. Ties within 1e-12
   abstain. No global row veto. Freeze rankings before joining labels.
3. For each of the 28 proposed short crops, report missing, unique
   or multiple locator sets. Primary within-clip comparison requires
   exactly one supported locator set and at least one other distinct
   supported set. Count strict top-set agreements and mean pairwise
   wins (ties half), weighting clips equally. Break down by shared
   detections (0–3), date and PCM component. Show the seven provisional
   5722 separately. Also count singleton sets with no competition.
4. An exact row claim additionally requires one and only one row for
   the winning set. Count unresolved claims and conflicts on longer
   clips. Under locator removal keep sets with alternative row support,
   then rerank unchanged scores. The reference itself is a tentative
   join. No physical caller labels, model fitting or tuned thresholds.
