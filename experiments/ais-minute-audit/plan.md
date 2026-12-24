# Audit of published minute and day totals

23 December 2026 · @eugeneasib with OpenAI Codex

This is a reproduction and exploratory stress test of [#1848](https://github.com/DenisSergeevitch/whales2human/pull/1848)
at [69f53e9](https://github.com/crimeacs/whales2human/tree/69f53e9fab9360df57f18a3ff4bb0e2838206731/experiments/ais-noise-control).
Both Monterey dates, discrepancies and the loudest tenth were inspected before
this commit. There is no held-out test. The question is whether the published
minute series and the daily bins can describe the same values. No caller,
response, new recording or listener forecast is involved.

1. Check 431 distinct full days and all three totals. On 2017-11-18 and
   2021-06-07 require minutes 0 through 1439 exactly once. Count AIS index
   values up to and including −18 dB, above −18 through −12, and above −12.
   Compare all counts and the daily median to the summary. Check ties and
   maximum changes if each printed minute was rounded to 0.001 dB. If the
   daily count lies outside those bounds, display precision alone fails.
2. Within each date recompute Spearman correlations using midranks with
   measured power in 40–100 and 100–500 Hz. For 40–100 Hz count circular
   shifts of 60 through 1380 min by 20 at least as large as observed.
   Report (count + 1)/68. Match the published correlations to three decimals.
3. Separately intersect the lowest ship-exposure class with the loudest
   144 minutes of each day in 40–100 Hz. Break any ties by earlier minute.
   Report both denominators, concentration in one 17-minute window (chosen
   after inspection), and descriptive sensitivity at 72 and 288 minutes.
   A loud minute can come from sources outside the AIS model. Do not equate
   this screen with the multi-stage curation or the CSV tier label.

All screening comparisons are descriptive. Two dates cannot establish
performance over the other 429. Use only the derived tables, without
redistributing them or attributing noise to whales or specific vessels.
