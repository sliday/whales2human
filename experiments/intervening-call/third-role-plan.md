# T-1853 follow-up: can omitted third-role marks manufacture adjacency?

2026-12-23 · @SeiOkami with Codex · exploratory correction on reused S19A/S01 encounters. Closest work is [#1853](https://github.com/DenisSergeevitch/whales2human/pull/1853), which keeps only S19A `Whale` 1/2 rows before building streams, then reports an observed contrast after deleting any `Tag+REC` containing raw `Whale>2`. That whole-block check does not report its phase-null sensitivity. This test asks whether drop-and-join across omitted 3+ marks changes the 121/211 ending contrast or its phase reference.

## Frozen sample and clock

Use only the original #1853 S19A roster: early `sw106a, sw114b, sw119a, sw061b, sw078a, sw085a, sw090a`; late `sw091a, sw097a, sw100b, sw103a, sw115b, sw133a, sw134a`. Keep all same-date views in one group and report early and late separately. S19A retagged table SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`; S01 dialogue table SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. Use S01 only for the existing `sw061b00` subsection crosswalk: unique REC characters 7–9 among S01 `sw061b` rows within `0.0001 s` of S19A `TsTo`. Source terms are as recorded in [SOURCES.md](../../SOURCES.md#s19a-retagged-deployment) and [S01](../../SOURCES.md#s01-dominica-dialogues); no source rows will be published. Every encounter is previously examined; this is not replication.

Within each `Tag+REC+restored subsection`, sort by decimal `TsTo`, then input row number. Split at nonpositive onset steps or gaps over `10 s`. Require 3–41 clicks and finite positive first `nClicks−1` ICIs. Classify the last gap divided by the mean of previous gaps, rounded to 9 decimal places, decimal half-even: `<0.8` short, `>1.25` long, otherwise middle. Invalid calls break the stream. A candidate B,C,D is eligible only if both B and C end at least `0.100 s` before D starts. Overlapping B/C is allowed. Keep the #1853 cross-tag disputed wearer screen: across all same-date tags, same click count and every corresponding ICI differing strictly less than `0.002 s` marks both valid Whale-1 rows disputed; a disputed mark breaks a stream. Preserve all original exclusions and roster rules.

## Four fixed stream treatments

1. **Drop-and-join (baseline):** remove raw Whale 3+ rows before segmentation; surviving valid 1/2 rows may become adjacent, matching #1853 main mode.
2. **Barrier:** remove 3+ rows but split the stream at each such row; no candidate triple crosses it.
3. **Retain as other:** retain valid 3+ rows as role 2; invalid 3+ marks remain barriers.
4. **Whole-block drop:** remove any `Tag+REC` containing a raw Whale 3+ row, matching #1853's `two` sensitivity.

A unit is an eligible consecutive B,C,D triple. For 121 and 211 separately, screen only triples where B and C have different ending classes. In 121, a hit means D matches B; in 211 it means D matches C. Score each order as `(same-role hits − opposite-role hits)/all conflicting triples`; the primary is the smaller of the two order scores. Report per-treatment eligible and conflicting counts, exact B/C/D row locators for changed triples and their hit changes, each order score, and date/REC breakdown. Compare the observed primary with 999 independent within-role cyclic rotations of the ordered ending-class strings, reapplying the conflict screen each draw. Use NumPy `default_rng(1851)` restarted for each panel-treatment, draws in draw/stream/role order, including zero offsets. Report shifts below, equal to and above observed and the central 95% range. The original strong-support criterion is ≥975/999 shifts beaten on both S19A panels, but no treatment can establish independent confirmation.

## Adverse verdict and replay

If the four treatments leave the same decisive triples and phase-null standing, reject the proposed false-adjacency correction for this sample. If adequate barrier/retain cases are absent or the exact-role histories cannot be aligned under the frozen clock, report an evidence gap. A changed result remains exploratory and cannot establish individual identity, a real-time cue, hearing or response.

Future replay command: `python -I experiments/intervening-call/third-role-replay.py "$D/roles.csv" "$D/dialogues.csv" "$OUT"`; independent recount: `python -I experiments/intervening-call/third-role-check.py "$D/roles.csv" "$D/dialogues.csv" "$OUT"`. Both commands must verify the hashes above before reading outcomes and print the denominators, changed triples, date/REC omissions and all four phase-null summaries.

### 2026-12-23 · Freeze replay mechanics before scoring

The grouping key is `(Date, Tag, REC, restored subsection)`; same-date tags are one encounter group for influence summaries. For treatment (4), a raw `Whale>2` anywhere in `(Tag, REC)` removes every restored subsection under that pair. For treatment (2), a valid 3+ row starts a fresh segment before the next retained row; it contributes no B/C/D position. For treatment (3), raw 1 stays role 1 and every raw 2+ becomes role 2. Invalid rows and nonpositive onset ties are barriers in all variants; the baseline alone removes valid 3+ rows without a barrier. Keep source row numbers including the CSV header.

Count all eligible consecutive B,C,D triples, then conflict triples where `symbol(B) != symbol(C)` and role order is 121 or 211. For 121 report `n`, D=B hits, D=C hits; for 211 report `n`, D=C hits, D=B hits. The score denominator is that order's conflicting triples. Each treatment's primary is `min((B−C)/n for 121, (C−B)/n for 211)`. Cross-treatment changed-triple lists are exact `(Tag, REC, subsection, rowB, rowC, rowD)` keys; a removed, added, or role-order-changed key counts as changed. For influence, recompute both observed order scores leaving out each calendar date in turn.

For each panel and treatment independently initialize `numpy.random.default_rng(1851)`; for each of 999 draws, each stream and each role in numeric order, rotate that role's ending-class sequence by a uniform integer offset in `[0, len(sequence))`. Role order, dates and chosen triples remain fixed; redo only `symbol(B)!=symbol(C)` in the null. Include offset zero. Use NumPy linear quantiles at `.025,.5,.975`; ties do not beat observed. Publish counts below/equal/above observed and every date's numerator/denominator. No hand edits to rows or role labels.
### 2026-12-23 · Input hash correction before scoring

The staged S01 file's independently recomputed SHA-256 is `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`; the earlier plan text transposed two adjacent characters. Corrected the pinned hash here and in both replay implementations before opening outcomes. No other decision changed.
### 2026-12-23 · Encounter-key normalization before scoring

The encounter ledger stores S19A view IDs without the `sw` prefix while the CSV `Tag` field includes it. Both implementations now apply the ledger's established `sw` prefix when joining dates. This fixes a pre-score input-join error; no scores were produced before the correction.
### 2026-12-23 · Replay implementation correction

The first full replay attempt read and transiently scored the data, then failed when building the cross-treatment locator map because conflict rows are stored as `(record, B, C, D)` tuples. No result files were written from that attempt. Corrected locator access before accepting or independently checking any result; subsequent output remains exploratory on these already-known encounters.
### 2026-12-23 · All-tag disputed-mark screen and CLI correction before corrected replay

Review found the first completed replay computed cross-tag disputed wearer marks after restricting input to the 14 scoring-roster tags, while #1853 computes those matches across all same-date S19A tags before applying the roster. The first output had 0 disputed wearer rows in its restricted screen and is provisional/superseded; all scores will be rerun with all S19A tags in the pairing screen and the original roster applied only afterward. The primary and independent commands now accept separate `roles.csv`, `dialogues.csv`, and output-directory arguments as specified here. The corrected count and score changes will be reported beside the provisional values, not hidden.
### 2026-12-23 · Independent checker correction

The independent checker reconstructed all four summaries, wrote its private intermediate, then errored while converting three-field changed-triple tuples to a mapping. Corrected the independent locator-map construction and added direct all-tag/roster disputed-row counts. No check result was accepted; rerun before handoff.
### 2026-12-23 · Independent ending-class formula correction

The first independent recount disagreed with the primary. Inspection found its ending ratio incorrectly divided by the sum of all ICI gaps instead of the sum of preceding gaps; the primary followed the frozen plan. The independent output is rejected. Corrected the checker to use `last_gap * number_of_preceding_gaps / sum(preceding_gaps)` and will rerun it. Primary results are unchanged.
### 2026-12-23 · Independent assertion guard correction

After fixing the ending ratio, the checker reached its final equality assertions and failed on a redundant assertion that tried to read a change-count entry for the baseline itself. Removed that invalid baseline-only lookup; treatment change counts continue to be asserted for all three alternatives. No independent check was accepted from that run.
### 2026-12-23 · Independent comparison-path correction

The independent checker now matched source rows, eligibility, ending classes, conflict counts, score and phase null, but a final equality assertion looked for change counts inside one treatment object instead of its panel-level comparison object. Corrected the assertion path. No handoff was made from the failed assertion run.
### 2026-12-23 · Independent change-count assertion correction

A second checker assertion still addressed the comparison summary on the treatment object rather than the panel object. Corrected its right-hand side; all main statistics had matched before this path error. Rerun the independent checker before accepting validation.
### 2026-12-23 · Phase-null stream eligibility correction

The all-tag replay's observed data were correct, but its phase-null generator included valid streams with no timing-eligible triple. The original #1853 scorer uses only streams with at least one candidate passing the common B/C/D clock guard before constructing cyclic shifts (regardless of the role order). The plan and both implementations now freeze that same null population. Observed contrast denominators do not change; prior phase summaries are superseded and will be recomputed.
### 2026-12-23 · Primary null candidate reference correction

The independent implementation completed the corrected null and recovered 876/999 shifts below the observed baseline (matching #1853's 876); the primary implementation stopped before writing output because the active-stream edit retained an obsolete local name for the fixed candidate list. Added the explicit candidate-list binding. No corrected primary result was accepted from the failed attempt; rerun the primary and then the independent equality check.