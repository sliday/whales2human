# Plan · W04 on previously unscored Dominica encounters

**Correction added after scoring:** the independence premise in this frozen plan was wrong. S19A reuses the seven S01 development encounters under different annotations. The numeric score remains a cross-annotation reproduction, not a new-encounter transfer. Maintainer review also corrected the reserve map: six F04-spent dates give 12 sharp/49 mild, seven ordinary and one tree match; only sw103a is additional and has no opening. Full-call type subsets are answer-conditioned descriptions, not a repertoire explanation. The original plan is preserved below for audit.

Owner: `@siriusfreak`. Frozen before reading any eligible retagged coda-length outcome.

## Question and evidence already seen

Does the sharp fourth-click opening predict that a coda reaches seven clicks more often than mild same-date controls in the 2014–2015 Dominica encounters?

These encounters were not part of W04's Pacific, S03, S13, S14 or historical IDcall tests. This is a **new-encounter transfer within the Caribbean population**, not transfer to a new population. The strongest alternative is date/repertoire composition. A second alternative is an annotation convention shared with other Dominica tables.

Previously examined: W04, PR #28's frozen rule and decision, PR #66's distinct role-crosswalk plan, and PR #78's different W01 question on this source. Opening-only feasibility, without reading `nclicks >= 7`, found **62 sharp and 364 mild openings on six dates**. All 62 sharp cases have at least one eligible mild peer. There are 44 sharp cases on 2015-03-02; the other dates contribute 2, 1, 4, 7 and 4. There were 2,950 rows with at least four clicks, 262 duplicate views, 12 rows with nonpositive internal gaps and one row with a missing required ICI field. No sharp hit count, matched expectation or seven-click fraction has been examined.

## Frozen rule and comparison

- Use Assayag, Gero, Paradise and Diamant's retagged table, DOI `10.1080/09524622.2026.2684665`, commit `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, Apache-2.0. Keep the source outside the public tree.
- Restrict to the seven S01 development dates and the original duplicate-view rule. The six F04 dates are not scored. Require at least four clicks and every internal ICI present and positive.
- At click four require gaps one and two ≥220 ms and gap three in `[15,160)` ms. Sharp means `3 * gap3 < mean(gap1,gap2)`; all other eligible openings are mild. Predict `nclicks >= 7`. No later gap or total count enters the opening rule.
- For every sharp case, same-date mild peers must have first and second gaps each within factor 1.15. Rank by squared log-distance in those gaps, stable by source row, and take up to three. Expectation is the peer fraction reaching seven, summed exactly. Abstain if no peer exists; the opening screen found none.
- Publish raw sharp and mild seven-click fractions, every sharp source row/date/recorder/gaps/outcome, ordered peers and exact expectations.

## Decision and challenges

Preserve PR #28's decision thresholds:

- **Underpowered / inconclusive:** fewer than ten matched sharp cases or four dates.
- **Reproduces:** `O >= 2E`, `O-E >= 3`, positive O−E after dropping the date with the largest difference, and more positive than negative date differences.
- **Fails:** `O-E <= 1` or `O <= 1.25E`.
- Anything else is inconclusive.

Report per-date O/E, leave-one-date-out effects, equal-date observed/expected fractions, exact whole-date sign flips and a 10,000-resample whole-date bootstrap with seed `20261220`. The 44-case date is the principal dependency challenge; no within-date thinning or case removal is allowed after seeing outcomes. Publish all misses and counterexamples.

## Reproduction and stopping rule

Python 3.11+ standard library:

```sh
python3.11 -I experiments/retagged_w04.py \
  "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \
  --csv experiments/retagged-w04-cases.csv --details
```

A second implementation will independently filter, match, score and compare every sharp key and expectation. Stop after the frozen score, date/repertoire challenges and independent check. No alternative opening, ratio, click cutoff or peer tolerance will be tried on these outcomes.
