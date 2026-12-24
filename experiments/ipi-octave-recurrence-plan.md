# [T-1958] Within-coda octave-like recurrence versus a persistent boundary

2026-12-23 · @SeiOkami with OpenAI Codex · preregistered descriptive audit

## Question and scope

Do octave-like changes in the published per-click IPI estimates return to the earlier level within the same coda (`1:2:1` or `2:1:2`) more often than they persist across adjacent clicks? This is a test of order in the **published S19A estimates only**. It cannot show that a physical pulse became dominant, that a caller changed, or that a whale heard a signal.

Use every coda row in the pinned S19A retagged table: 3,933 rows from 18 Date groups, 233 Tag × Date × REC strata. These are all reused exploratory observations. Keep every row and simultaneous tag view in its Date group; do not label rows as physical source identities. The unit of the observable is an eligible consecutive three-click IPI window; summarize windows within coda before any grouping or comparison. The table's numbered IPI order is assumed to be coda click order, but its documentation does not guarantee this. If that assumption fails, the finding applies only to column order.

Closest work: [T-897 / #897](../theories/failed/pulse-slip.md) tests whether an intervening coda's largest pulse-interval step predicts a new largest step in the returning wearer's coda; it is an across-coda forecast and failed against the wearer's own history. [T-192 / #192](../theories/failed/pulse-repeat.md) tests whether a change in IPI fields 1–2 repeats in disjoint fields 3–4 across same-role A-B-A calls; 60/127 warnings repeated and the majority rule failed. PR [#1912](https://github.com/DenisSergeevitch/whales2human/pull/1912) deletes one valid per-click IPI to check median-category changes in 19 W03 pairs. This test instead uses only three consecutive estimates from one coda and asks whether a local octave-like change returns to the prior level more often than it persists. [#1717](https://github.com/DenisSergeevitch/whales2human/pull/1717) tests paired-tag octave alias / held clicks and is a related measurement audit, not an independent validation set. All overlaps are exploratory; no fresh or reserved encounter is claimed.

## Frozen input and rows

Input is Assayag, Gero, Paradise & Diamant's S19A table at revision `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`, CSV SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Source credit and terms are recorded in [SOURCES.md](../SOURCES.md#s19a-retagged-deployment); the standalone dataset license is unclear, so cite and link only, publish no input rows or raw IPI values. A hash mismatch, missing required field, duplicate table row key, or unparsable `nClicks` is an implementation/input failure; stop without scoring.

The row key is the one-based CSV line number counting the header as row 1. Read `Tag`, `Date`, `REC`, `nClicks`, and `IPI1`–`IPI40`. For each row, consider only slots `1` through `min(nClicks, 40)`; never use an IPI beyond `nClicks`. Parse finite decimal text exactly as written. A blank, unparsable value, nonpositive value, `65535`, or value outside inclusive 1–10 ms is invalid. Do not impute, round, skip across an invalid slot, or bridge a gap. A candidate window is exactly three consecutive eligible slots `i,i+1,i+2` in the row. Report excluded rows and windows by reason. No field outside the listed columns affects eligibility or score.

## Fixed event definitions

For a candidate `(a,b,c)`, call a pair close when `max(u,v)/min(u,v) ≤ 1.05`. Call one value octave-separated from the geometric mean of the other pair when the squared ratio `outlier²/(u·v)` is in `[3.61,4.41]` (about a 2× value) or `[1/4.41,1/3.61]` (about a 0.5× value). Endpoints are inclusive. These exact rational bounds avoid floating-point or rounded-tie decisions.

Classify an eligible window as:

- **Return** if only the endpoint pair `(a,c)` is close and `b` is octave-separated from their geometric mean. This is the `1:2:1` / `2:1:2` event.
- **Persistent boundary** if only one adjacent pair, `(a,b)` or `(b,c)`, is close and the remaining value is octave-separated from that pair's geometric mean.
- **Other** if neither or more than one of those mutually competing patterns meets its rule. Other windows are listed but excluded from the primary denominator.

For every qualifying triplet the order control permutes its same three values over all six orders. Exactly two orders are Return and four are Persistent boundary, so the value-preserving order expectation is Return = 1/3 and Persistent boundary = 2/3. This control preserves the local measurements and the octave contrast while changing only their order. It does not preserve longer-range coda trend or temporal dependence.

## Comparison, grouping, and decision

For each coda row, calculate `return_share = returns / (returns + persistent)` over its qualifying windows; coda rows with zero qualifying windows have no score and remain in coverage counts. Within each `(Date, Tag, REC)` stratum, average scored coda shares equally. Within each Date, average its strata equally. The primary descriptive estimate is the equally weighted mean across Dates of (a) the return share and (b) `return_share − persistent_share`; show each date, each stratum, qualifying numerator and denominator, all other windows and exact-order expectation. Report unique scored codas and qualifying windows separately. Overlapping windows are not independent.

Coverage is adequate only with at least 100 qualifying windows from at least 5 Dates. Below either floor, verdict is **inconclusive for thin coverage**. For adequate coverage, the recurrence account beats the value-preserving order control only if the equal-Date return share exceeds 1/3, and beats the direct persistent-boundary rival only if it exceeds 1/2. To call the recurrence pattern supported, both thresholds must hold in the full estimate and after deleting each single Date; at least two thirds of nonempty Date groups must have return share above 1/2. Otherwise retire this narrow recurrence claim on these observations (if return ≤ 1/3, it did not beat the exact order control; if return is >1/3 but ≤1/2, the persistent-boundary rival remains at least as frequent). These are descriptive sensitivity rules for reused recordings, not population confidence intervals or a replication.

Always report all dates and misses. Also report an influence table dropping each `Tag × Date × REC` stratum, without using it to tune the rule; if one stratum changes the primary conclusion, label the finding concentrated and do not describe it as broad across recordings. The largest Date and largest stratum must be identified by the frozen aggregation and removed once each as a sensitivity. No alternate thresholds, click ranges, or tag subsets are searched. No behavioral, caller, source-switch, receiver, or causal interpretation follows.

## Provenance, replay, and adverse verdict

The source table is reused, exploratory evidence; there is no train/test split or untouched holdout. A second implementation must independently reproduce eligible-window labels from the same pinned CSV and the exact rules above before any public claim. The final scorer must list every qualifying and missed window by source row, index and reason in a private derived file; public outputs may contain aggregate counts only, subject to the source terms. Verify results by direct source-row reconstruction and a separate implementation using exact decimal/rational comparisons.

Planned replay from the repository root after implementation (the external `D` directory must contain the authorized pinned table): `python -I experiments/ipi_octave_recurrence.py "$D/retag.csv" --details`. The script must verify the SHA-256 above, use Python standard library only, and print the aggregate tables and missed/other counts. No outcome has been inspected for this rule. An adequate sample that fails any support threshold, concentration guard, or the return-over-persistent comparison is an adverse result for this specific sequence-order claim. Do not rescue it by changing the thresholds or claiming true pulse switching.


## Dated implementation correction before the corrected score · 2026-12-23

The first local scorer grouped the `Date` text literally. A structural review of its date output showed that the source writes some calendar dates in numeric and Hebrew-month forms, splitting one encounter date into multiple groups. That pass is provisional and is not the planned estimate. Before the corrected score, normalize each `Date` to the calendar key `YYYY-MM-DD`: accept the source's numeric month form and full/abbreviated English or Hebrew month names; reject an unrecognized or impossible date. All IPI rules, exclusions, units, group hierarchy and decision criteria above remain unchanged. This correction prevents views of one encounter from being treated as separate dates. The scorer and independent checker implement the normalization separately and must agree.


## Dated documentation correction after source-row audit · 2026-12-23

The scorer's `--details` row locator counts the CSV header as row 1, matching the source ledger convention. The plan originally called this a data-row number. Corrected that description only; the row IDs and all scores are unchanged. The documented title now uses confirmed track T-1958 and links to Draft PR #1958.

## Dated overlap clarification after independent review · 2026-12-23

The main windows overlap by two of three IPI slots. An isolated one-click octave spike `a,a,2a,a,a` deterministically yields `Persistent, Return, Persistent`. The exact six-order expectation of one Return to two Persistent boundaries can therefore arise from the event geometry itself; it is not an independent recurrence benchmark. The equal-Date primary remains as frozen, but its negative comparison cannot diagnose physical pulse switching. An independent exact-rational neighbor recount confirms 28/34 Return windows touch at least one Persistent neighbor (12 touch two, 16 one), while 40/108 Persistent windows touch a Return (40 one, 0 two). Removing these edge Persistent windows leaves 34 Return vs 68 Persistent windows with no Return neighbor, exactly 1:2. Three Date groups have only 1–2 qualifying windows: 2014-04-29 (2), 2016-04-12 (2), 2016-04-24 (1). This is a structural limitation/interpretation diagnostic only; no primary definitions, thresholds or scores are changed.
