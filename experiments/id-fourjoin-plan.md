# Blind timing links for short mono crops

Local exploratory follow-up to #1011 and #1395. The latter excluded short
winners. A previous locator-only audit already identified 16 proposed
5722 examples on three dates. Neither these locators nor any catalogue
metadata beyond durations and intervals may select or rank a match.

1. Use every S07 mono crop 1–362 and all valid S01 rows including
   unlabelled rows and all other click counts. Apply the #1395 duration
   gate (one sample tolerance around row duration + 1 s) and the frozen
   #1011 detector and anchored score (500 ±5 ms offset at 0.25 ms steps,
   scales 0.99/1/1.01, ±2 ms). Require a four-click row with four
   distinct matched detections and ≥2 hits more than any other eligible
   row of any size. No tie-breaking. Reject any row claimed twice.
2. As a timing-only ambiguity screen, require at most 25% of **all**
   valid four-click rows outside the duration gate to score four hits.
   Count their hit rate separately. Also replace every eligible four-click
   pattern by its reversed interval order, preserving duration and other
   competitors. Count placebo links and unchanged/similar patterns
   (maximum internal mark shift ≤4 ms). These controls can include
   genuine near-equivalents. Neither estimates population error.
3. Commit clip-level blind selection before comparing to #1011 locators
   or labels. Remove the proposed row per clip and repeat the same
   gate as a missing-target diagnostic, counting accepted alternatives.
   Tabulate mismatches and unlabelled outcomes. Locator agreement is
   corroboration of a file join only. No disagreement gets a name.
4. Identify connected components over all 362 clips by any exactly
   matching variable 1102-sample block aligned on one side (#1395),
   report multiplicity, overlap with the previous 231 clips and exclude
   cross-date conflicts among supported links. Report dates, IDs,
   coda types and remaining prospective support for 5722. No model fit
   or biological verification. Show limits of crop-duration evidence.
