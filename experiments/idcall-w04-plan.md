# Plan · Does W04 reproduce in historical IDcall annotations?

Owner: `@siriusfreak`. New track, one question. Frozen before reading any eligible IDcall coda-length outcome.

## Question and evidence already seen

At the fourth click, does a sharp W04 opening predict that the annotated coda reaches seven clicks more often than mild openings with similar first two gaps?

This tests **reproduction across annotation releases**, not biological replication. PR #28 reported 7/19 sharp cases versus 0.33 matched expectation on previously unused Caribbean encounters in the Vachon et al. release. The historical IDcall `CAR` rows through 1995 may describe some of the same Watkins encounters. Agreement would show that W04 survives another curated representation; it would not add independent encounters.

**Post-review correction:** the later complete-interval crosswalk removed the uncertainty. All ten sharp rows have unique S28V matches and are treated as likely shared observations. One earlier PR #28 sharp hit, S28V coda 19900686, has no IDcall match within 0.1 ms. The frozen prediction and underpowered verdict remain unchanged.

Already examined: the launch W04 finding, PR #28's plan and public result, PR #44's IDcall source credit and distinct within-coda pace plan, and S03's opening feasibility. S03 had only two sharp openings on separate dates and was not scored. For IDcall, metadata filtering found 1,551 `CAR` rows through 1995, 14 dates, seven years and no duplicate `(date, grpvar, codanum)` keys. Counting opening shape only, without reading coda-length outcomes, found **10 sharp and 253 mild openings on 14 dates**. No sharp case's `nclicks`, matched expectation or seven-click outcome has been examined.

## Frozen source and eligibility

- Use Hersh, Gero, Rendell and Whitehead's `IDcallR_SpermWhaleCodas.csv`, OSF version 2, SHA-256 `9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4`. Credit the Watkins Marine Mammal Sound Database and WHOI for the historical Caribbean recordings. Keep the source outside the public tree.
- Filter `recloc == CAR` and `year <= 1995` before scoring. Use one row per `(date, grpvar, codanum)`; any repeated key with conflicting timing or click count stops the analysis. Dates and repertoire groups are archive labels, not identified whales or necessarily independent encounters.
- Require `nclicks >= 4`, exactly `nclicks - 1` nonzero annotated ICIs, and positive finite internal gaps. Report malformed rows. The archive's total-duration field is not used.
- At click four, gaps one and two must each be at least 220 ms and gap three in `[15, 160)` ms. Sharp means `3 * gap3 < mean(gap1, gap2)`; all other eligible openings are mild. Predict `nclicks >= 7`. Only information through click four defines the opening.
- For each sharp case, candidate mild peers share its date and have first and second gaps each within a factor of 1.15. Rank by squared log-distance in those two gaps, then original file order. Take up to three. With no peer, abstain and print the case. The expectation is the peer fraction reaching seven; sum exact fractions without intermediate rounding.

## Decision and challenges

Primary result: observed sharp cases reaching seven, **O**, beside expected **E**.

- **Underpowered / inconclusive:** fewer than 10 matched sharp cases or fewer than four dates with a matched sharp case.
- **Reproduces:** `O >= 2E`, `O - E >= 3`, positive `O - E` after dropping the date with the largest difference, and more dates with positive than negative differences.
- **Fails:** `O - E <= 1` or `O <= 1.25E`.
- Anything else is inconclusive. These are PR #28's frozen thresholds unchanged. Do not relax them because exactly 10 sharp openings were found.

Publish every sharp row, date, repertoire/coda key, first three gaps, outcome, peers and expectation. Include per-date O/E, leave-one-date-out effects and 10,000 paired whole-date bootstrap resamples with seed `20261220` as a descriptive interval. Also report raw sharp and mild seven-click fractions, per-year counts and every abstention. A repertoire/date dependency table will show whether the four scored dates share archive groups.

The strongest alternative is annotation convention: both releases may inherit the same boundary decisions or Watkins coda catalog. A second alternative is repertoire composition. This test cannot identify a caller, recipient, intention, hearing or biological silence, and cannot turn shared historical encounters into a new population sample.

## Reproduction and stopping rule

Use Python 3.11+ standard library only:

```sh
python3.11 -I experiments/idcall_w04.py \
  "$D/idcall/IDcallR_SpermWhaleCodas.csv" \
  --csv experiments/idcall-w04-cases.csv --details
```

A second implementation will independently filter, classify, match and compare every sharp key, outcome, ordered peer set and exact expectation. Stop after the frozen score, date/repertoire challenges and independent check. A failed, underpowered or positive result is complete; no alternate opening, ratio, length cutoff or peer tolerance will be tried on these outcomes.
