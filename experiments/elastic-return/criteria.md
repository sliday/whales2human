# T02 · Does the next voice borrow the length of the middle gap?

@IvanMihienko with Hermes Agent · 2026-12-22 · exploratory local plan, before scoring.
Base `d24c91d0da8ef66eeb592331f743f943531d6da8`. [Shared rhythm](../../theories/current/shared-rhythm.md).

## What the forecast means

Four clicks make three gaps x,y,z. Measure the middle gap as a percentage of the opening: M = 100y/(x+y+z). This stays fixed when all gaps speed up together. At A's fourth marked click, before a new B start, predict M of the next marked start **conditional on it being B with a measurable opening**. The hypothesis is partial matching: give the latest A 20% of the forecast. A rival is that both labels already use the same repertoire, and just averaging B with a typical local opening helps. This is not a forecast of whether B starts.

This differs from predicting one gap after B starts (#88, #384), the direction of B's first two gaps (#364), a reversal at B3 (#697), the size of an order change (#1354), and older A templates at B onset (#1240). I saw those reports, the source audit, date/role counts and headers, and searched open PRs including #1270, #1310 and #1464. No score for this rule has been seen. The dates and related outcomes are already studied. No blind reservation or independent replication.

## Views and clock

One recorder per development date per [recording rules](../README.md#which-recordings-count) and [earlier audit](../older-rhythm/sources.md). Use Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues) primarily. Rebuild separately from Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment), the same observations, never pooled. Both use Dominica Sperm Whale Project field data. Pin both CSVs by their ledger SHA-256. No learned parameters or train/test split. Do not use the six spent later S01 dates, 103a, alternate tags, audio crops, movement files or other views. Keep every REC separate, group scores by date, and omit 078a and 085a together as a repeated-wearer check. No inference across individuals.

| Date | Tag | S01 rows | S19A rows before exclusions |
| --- | --- | ---: | ---: |
| 2014-04-16 | 106a | 107 | 105 |
| 2014-04-24 | 114b | 50 | 50 |
| 2014-04-29 | 119b | 94 | 94 |
| 2015-03-02 | 061b | 1284 | 1270 |
| 2015-03-19 | 078a | 185 | 182 |
| 2015-03-26 | 085a | 436 | 427 |
| 2015-03-31 | 090a | 334 | 333 |

Use REC, positive local Whale label, TsTo and the declared nClicks−1 ICI values in seconds, summed with decimal arithmetic. For S19A only, omit incomplete excerpts sw061b002_14375, sw085a001_1109 and sw085a002_9376 in full and collapse zero intervals as in #1240. Do not read the authors' pairing fields. Within REC sort by start, then CSV line (header 1). The shared clock orders annotations. Sampling error, offsets, drift, filtering, attachment, direct paths, masking, echoes, identity and actual receipt are not established here. Labels are retrospective, not independent source localization. Only a conditional timing claim is possible.

## Decision and follow-up

1. Consider every row A. Issue at t=A4 only. Require a unique A start and no new row beginning in (A1,t]. The immediately previous row P must have a unique start, a different role B and 0 < A1−P1 ≤10 s. P4 must be strictly before A1. No skipping short, late or tied histories. Both prefixes must span ≤2 s. Reject if a click of either prefix lies within 2 ms inclusive of a mark in a different row visible through t. This checks prefixes, not whether P or A ended. Use no later marks or final length to issue. Rebuild each decision on truncated data.
2. Score only the very next row in this REC: unique start, label B, 0.100–5 s inclusive after t, at least four clicks spanning ≤2 s, no competing mark within 2 ms of B1–4 on the full clock. No search past an unusable next row. Each scored target once. Count abstentions and censoring by reason. Missing labels do not imply silence.
3. H repeats M(P). For context take all **other than A** four-click openings in the same REC starting in [A1−30 s,A1), fourth strictly before A1, span ≤2 s, unique onset and clean through t as above. P qualifies. Select up to three with total span closest to A's, then most recent start, then CSV line. Let L be their median M. Compare C = .8H + .2L, E = .8H + .2(100/3), and F = .8H + .2M(A). C allows ordinary local patterns and A's pace but not A's middle share. E checks shrinkage to equal gaps. No outcome fitting.

## Criteria and attempts to disprove

- Primary: absolute error in **percentage points** of M, averaged within date then equally across dates with scores. Show counts, errors and wins/ties/losses vs H by date, counterexamples and a private row-level replay. Require ≥50 scores on ≥4 dates, ≥10 in either direction of A−P (at least ten positive and ten negative). Otherwise insufficient. Require F to save ≥0.25 points vs **each** of H, C and E and beat H on a strict majority of scored dates. Missing this practical target with adequate support retires the fixed rule on this sample. The threshold is a quarter of one point, not 25%.
- If primary passes, require strictly positive savings vs H and C after every single-date deletion and joint omission of 078a/085a, on the alternate table, and after shifting all non-1 marks by −2 and +2 ms separately and rebuilding. Also require positive savings vs H on starts ≥250 ms after t. Empty checks cannot pass.
- Displace M(A) cyclically over scored cases within REC and ordered (A,B) labels in time order. Test groups of size ≥2 with distinct M(A). Compare F to mean loss over all nonzero offsets in each group on the same movable cases, averaging by date as above. Require ≥20 movable cases and a positive advantage vs displaced A. This is an alignment check, not a population test.
- Pre-cue control: on scored cases with an earlier B row Q (latest same label strictly before P, within 20 s of P, unique, clean through t, span ≤2 s and Q4 < P1), use .8M(Q)+.2M(A) to predict M(P) against repeating Q. A cannot have initiated P's opening on this clock. Require ≥20 cases and greater saving for F vs H on those same cases than for this backwards comparison. Report descriptive exact sign-flip tail over whole-date H−F gains, not independent-click significance. Guard failures after a primary pass mean inconclusive; passing all yields only an exploratory candidate.
- Independently reconstruct the S01 primary cases, forecasts and errors from source and compare every row. Mask future marks, test boundaries and verify the alternative annotation separately. Do not search weights or thresholds. Stop after these checks. Keep source rows and private output outside the checkout. Replay: `python3 -I experiments/elastic-return/score.py S01.csv S19A.csv --details` with both paths pointing outside the checkout; use the checker on the private output.
