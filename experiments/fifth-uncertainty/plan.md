# Does a surprising fifth click warn that the next voice will be hard to time?

@venglov with OpenAI Codex · 2026-12-23 · [T02](../../theories/current/shared-rhythm.md)
· **exploratory**, written before computing this outcome.

Closest is [T-664](../../theories/failed/opening-width.md) on the same 13
Dominica dates via S19A (also 103a there). A change in A's opening failed
to predict how far B's next opening would move. Here a fifth click outside
A's own rhythm-specific interval should warn of a wider error in B's
**already started** coda, even after accounting for B's first four clicks
and recent misses. A shared repertoire or difficult excerpt could make
errors cluster. If the latest warning matters, placing it at the right
turn should beat rotating the same warnings between these roles in the
same recording, and beat simply increasing coverage across a date.

[T-743](../../theories/current/width-library.md) motivates the four-click
predictor and warns against training on overlapping tables.
[T-1866](../../theories/current/tempo-agreement-scale.md) motivates 5 s.
That result and open [#2307](https://github.com/DenisSergeevitch/whales2human/pull/2307)
and [#2332](https://github.com/DenisSergeevitch/whales2human/pull/2332)
concern closeness or signed tempo. We leave the predicted center fixed.
Unlike [#2117](https://github.com/DenisSergeevitch/whales2human/pull/2117)
this doesn't ask for compensation by the first voice. Prior inspection
covers published results, PRs, code, schema, role, tag and excerpt counts
and timestamp formatting. No pair outcomes or forecast errors inspected.

## Views and clocks

Use only [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al.
(2024), Project CETI and Dominica Sperm Whale Project, dialogue CSV at
`7228c8eed2cc27ddd23b74c51aeccec9d762389e`, SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
No standalone table terms at that revision. Link only, publish aggregates
and locators. Use all exact REC excerpts on the most listed tag (first six
REC characters, full row inventory) per registered date. Other tags in
parentheses are excluded throughout.

| Split | Date | S01 tag, omitted views |
| --- | --- | --- |
| Development | 2014-04-16 | 106a (b) |
| Development | 2014-04-24 | 114b (a) |
| Development | 2014-04-29 | 119a (b) |
| Development | 2015-03-02 | 061b |
| Development | 2015-03-19 | 078a (b,c) |
| Development | 2015-03-26 | 085a |
| Development | 2015-03-31 | 090a (b) |
| Spent | 2015-04-01 | 091b (a) |
| Spent | 2015-04-07 | 097a |
| Spent | 2015-04-10 | 100b (a) |
| Spent | 2016-04-24 | 115b |
| Spent | 2016-05-12 | 133b (a) |
| Spent | 2016-05-13 | 134a |

Follow the [register](../../tools/encounters.csv) and
[overlap ledger](../../SOURCES.md#which-recordings-overlap). No uncertain
dates admitted. Keep simultaneous tags, S19A reannotations, S06 sensors,
clips and catalogue copies on their dates, none used as extra data.
Development by leave-one-date-out. Score the later F04 panel unchanged,
using all seven development dates for its library. No reserved dates.
Animals and social units may recur across dates.

One clock per REC, TsTo in seconds plus successive ICI fields as decimal
seconds (integer nanosecond arithmetic, zero offset, no drift correction).
Only listed marks. Excerpt boundaries are the first and last annotation,
with no time inferred across them. Published Whale labels include source
evidence beyond timing per S01 but remain local assignments. No assumption
of wearer, attachment, direct arrival or two verified animals. No audio,
path length, sample rate, filter delay, drift bounds or independent
movement records used. Misassignment, shared marks, multipath, masking,
clipping and retrospective segmentation remain possible.

## What is known at B's fourth mark

1. Within each exact REC sort every row by onset then CSV line (header
   line 1). Keep every start in order even if unusable. No skips. Require
   a unique B start with three valid first gaps, an immediate predecessor
   A with unique start and a different nonblank role, and onset separation
   in (0, 5] seconds. A prefix of k clicks requires nClicks ≥ k, and
   each of its k−1 gaps finite and ≥15 ms (threshold from
   [T-1866](../tempo-agreement-scale/plan.md)). Do not use the eventual
   length or any later gap to screen a prefix.
2. Require A's fifth valid prefix at least 50 ms before B4 on the recorder.
   Reject any A1–5 and B1–4 mark within 2 ms inclusive of one another
   (conservative mark conflict screen inspired by the [duplicate rule](../README.md#which-recordings-count)).
   Thus one prediction per eligible B, conditional on its prefix. Count B
   with no valid fifth separately by cue. Score time to the next click
   in that row only if valid, regardless of later marks. No silence inferred.
3. Library for each evaluation day consists of every valid five-click
   prefix on training dates, regardless of pairing. For any row with
   four clicks use the 24 nearest library rows in squared Euclidean
   distance on the three natural log gaps in seconds, ties by CSV line
   ([T-743](../width-library-plan.md)). Fail if fewer. Center c is the
   median of their log fourth gaps. Raw half-width w is the 20th smallest
   absolute deviation from c (nearest-rank 80%). A miss M is 1 when
   |log fourth gap − c| > w, else 0. Apply that same external library
   to A, B and prior rows in the evaluation REC.
4. Compute two recent miss proportions p and q among valid five-click
   prefixes in that REC starting in [A1−30 s,A1), fifth strictly before
   A1. Use all such B-role rows for p and all remaining roles for q.
   Substitute .2 independently for empty sets. Baseline half-width
   h = w_B × [1 + .25(p−.2) + .25(q−.2)]. This lets B's own recent
   uncertainty and common conditions matter. Update h to 1.4h if A
   missed, .9h otherwise. This redistributes width at a nominal 20%
   miss rate without choosing a direction or fitting on test outcomes.
5. For either width H use [T-743](../width-library-plan.md)'s central
   80% interval loss 2H + 10 max(0, |log gap_B − c_B| − H). Lower wins.
   Report coverage, misses and gains (baseline minus updated), averaged
   first by date, then equally over dates with scores in each panel.
   Report wins, ties and losses per case. Emit all scored line pairs,
   warning, baseline and updated misses, and losses with --cases.

## How to break it

- Compare with mean loss over all circular rotations of A's miss bit
  (including zero) among scored rows of each REC and ordered role pair
  in B onset order. Count rows in groups with both bits. Also rescale
  every h on a date by sum(updated widths)/sum(h), or 1 for zero
  denominator, matching that date's width budget. Both are retrospective
  controls. Keep B and all histories fixed.
- Future placebo on the same scored subset for both forecasts. Use the
  first start of A's role strictly after B5 and within 5 s of B5 in the
  same REC (line tie-break, no skip), requiring a valid fifth. Substitute
  its M for A's. This can capture persistent common conditions or reverse
  influence. Stratify the primary result by A5 before B1 vs at or after
  B1 to see when B was already underway.
- Stress the 50 ms margin at −50 and +150 ms (availability only, unchanged
  onsets and mark screen). Count decisions gained/lost and A5 after B4,
  never interpret the permissive arm as prospective. Separately drop
  pairs with any A1–5 within 2 ms of B5 as a retrospective audit.
  Truncate every REC at each eligible decision and check predictions
  unchanged when later marks disappear.
- For each panel give leave-one-scored-date-out gains without refitting
  and a paired date bootstrap (10,000 resamples of as many dates with
  replacement, date order above, Python Random(743664).choices per draw,
  reset per panel, sorted ranks 250 and 9750). Descriptive given shared
  training and recurring animals. Recount the main comparison separately.
- Require ≥50 scored pairs on ≥4 dates, ≥10 warnings and ≥20 rows in
  mixed rotation groups **per panel** or call that panel inconclusive.
  With support retire the fixed rule if gain <1% of baseline or it fails
  to beat either retrospective width control in either supported panel.
  A lead needs both supported panels passing those checks, positive
  bootstrap lower limits and all deletion gains, positive gains at +150 ms
  and after the B5 audit, and lower loss than future on ≥20 matched cases
  per panel. Otherwise inconclusive. No threshold search. Next test would
  require independently localized voices and continuous audio on new dates.

Run Python 3.11+ from the repo root with D outside the checkout.

```sh
python3 -I experiments/check_inputs.py "$D" S01/sperm-whale-dialogues.csv
python3 -I experiments/fifth-uncertainty/score.py "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/fifth-uncertainty/score.py "$D/S01/sperm-whale-dialogues.csv" --cases
python3 -I experiments/fifth-uncertainty/check.py "$D/S01/sperm-whale-dialogues.csv"
```
