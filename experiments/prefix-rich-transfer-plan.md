# Plan · Does the prefix-rich direction transfer to Mediterranean dialects?

T-1815 follow-up · Owner @siriusfreak · frozen after the S02/S01 result, before S782M collisions

## Prediction learned from the parent result

T-1815 preregistered prefix-free coda repertoires and found the opposite: ordered S02 templates had more prefix collisions than 200 interval-permuted repertoires. S01 exceeded its decoy median too, but reversed at 5% tolerance. The parent page explicitly labels prefix richness a post hoc lead requiring a new frozen test.

This plan freezes **prefix-rich**, not prefix-free, before examining any Mediterranean prefix collision. S782M was not used to choose the direction, scale rule or tolerance. Its clan/type labels are independent fields (`dialectname`, `codatype`) and were inspected only as column names.

## Frozen transfer

Apply the final plan-correct T-1815 rule unchanged:

- Data: S782M `data_MedSpermWhales_AnalysedCodas.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`.
- Keep `codacontam = clean`; require positive complete intervals, a nonblank dialect/type, and two to ten clicks.
- Group by `dialectname × codatype`; explicitly exclude mixed-click-count groups.
- Elementwise median template; at least five calls on at least two dates.
- Within each dialect compare every shorter A with every longer B.
- Scale = **upper median** of `B_i/A_i`; require 0.5–2 and every scaled opening gap within **10%**.
- 200 independent within-template Fisher–Yates permutations, seed 20261224, preserving every gap multiset, total duration, length and dialect/type membership.

S02/S01 outcomes are already known and are not rerun to choose anything. No thresholds change on S782M.

## Gates for `prefix-rich structure transferred`

All required:

- **Coverage:** at least two dialects and 20 eligible ordered pairs; at least one real collision is not required for coverage.
- **G1 direction:** real collision rate exceeds the decoy median by at least **15% relatively** (`(real−median)/median ≥ .15`). A zero median is inconclusive.
- **G2 upper tail:** at most 5% of decoys have a collision rate greater than or equal to real (real ≥ the decoy 95th percentile).
- **G3 influence:** after omitting any one dialect with at least five ordered pairs, regenerate decoys from retained templates only; the remaining real rate must still exceed the retained-decoy median and be ≥ its 95th percentile.

If coverage passes and real ≤ decoy median, the prefix-rich lead **fails transfer**. Otherwise any unmet gate gives **inconclusive**. This is structural transfer of an annotated pattern, not recipient behaviour and not a new discovery.

## Sensitivities and limits

Report 5% and 15% tolerances and type templates from groups with at least ten calls, using the same median-template meaning clarified in T-1815. No favourable sensitivity can change the primary verdict.

Strongest alternative: Mediterranean types and dialects are themselves rhythm-derived labels. Shared closing patterns, clustering and annotation can create nesting. A transferred excess would still not show that whales recognise prefixes or boundaries. Negative transfer would limit the Pacific lead to particular catalogues or annotation systems rather than prove that individual Pacific types are not nested.

A second implementation will rebuild the S782M templates and null independently. Agreement checks arithmetic on this catalogue, not biological replication.
