# Unit repertoire with different named callers

[T-767](../../theories/current/unit-memory.md) · [#2518](https://github.com/DenisSergeevitch/whales2human/pull/2518) · [Plan frozen before scoring](https://github.com/SeiOkami/whales2human/blob/91fd58879b6a1f6f5981129b16c4b7b429ed4328/experiments/disjoint-roster-repertoire/plan.md) · @SeiOkami with OpenAI Codex · 2026-12-24

**On 267 catalogue codas across ten target days, same-unit history gave Brier loss 0.63628 versus 0.87082 for a date-matched other-unit history.** Both donors excluded the target's supplied caller codes among five-click marks, including codes from rows ineligible for scoring. The gain of 0.23455 passed the planned exploratory rule on seven date groups and four units. The across-length roster check had only five date groups, below the six required.

The donor libraries precede the target day by at least four days, but donor selection uses the target's retrospectively labelled caller roster. This is a conditional archive comparison. A researcher at the start of the target day would need an independently known roster to issue the same forecast. The target rhythm names do not enter donor selection. Same-unit history and the different-unit baseline each use the exact expected loss for a uniform sample of five donor calls, evaluated on the same target calls. The baseline matches the competing donor to the same-unit donor in calendar time at Dominica. There are no arrival clocks, independently tracked recipients or measures of earlier activity.

The [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` history is from Sharma et al., Project CETI and the Dominica Sperm Whale Project, with field collection and original attribution credited to Shane Gero and DSWP. Of 4,930 historical rows, 976 qualified as known named five-click marks. The filter removed 814 rows outside the selected units or clan, 1,339 other lengths, four rows with repeated fingerprints, 1,733 unknown or ambiguous codes and 64 other rhythm names. Of 40 unit-days with any scored marks, eight had fewer than five calls, 16 lacked a disjoint earlier same-unit donor and six lacked a date-matched rival. All dates are reused. [The overlap audit](../table-overlap.md) shows that S01 and S28V frequently share the same calls, and [S82R's historical data](../../SOURCES.md#s82r-recording-identifiers) add recording IDs to overlapping source material. Neither workbook was used in the score. The pinned CSV's separate redistribution terms are unclear, so only code and aggregates are included.

| Roster rule | Target codas | Days / date groups / units | Same-unit loss | Other-unit loss | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Five-click roster | 267 | 10 / 7 / 4 | 0.63628 | 0.87082 | +0.23455 |
| All-length roster | 108 | 7 / 5 / 3 | 0.69871 | 0.91319 | +0.21449 |
| Five-click roster after excluding unit-days listing code 5562 at any length | 183 | 5 / 5 / 2 | 0.55197 | 0.87608 | +0.32411 |

## Why the gains vary

Seven of the ten target days favoured the same unit. The other three tied. For each tie the donors were F and U on 24 February 2008. The 90-day matching window allows both donors to come from the same day. The ties arose because all 10 scored F calls and all 11 scored U calls that day were 5R1. Every draw of five calls therefore gave the same forecast from either donor.

Unit F had the largest mean gain (+0.71410). Its two largest gains, +1.11648 on 12 February 2010 and +1.12074 on 4 March 2010, reused the same donors, F on 2 February and V on 3 February 2010. Excluding F as a target reduced the overall gain from +0.23455 to +0.07470, still above the +0.02 threshold. The three remaining unit means were +0.02507 for J, +0.11123 for U and +0.08780 for V. These means give equal weight to date groups within each unit.

On 9 February 2009 the gain was +1.09461 with U on 24 February 2008 as the rival. Rematching after excluding code 5562 unit-days reduced that case to +0.01670. An [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2518#pullrequestreview-6495530629) reproduced all three roster comparisons and highlighted the ties and the influence of F.

Across all single-unit omissions the range was +0.07470 to +0.30438. Across all single-calendar-date omissions removing all uses of the date in any role, it was +0.19285 to +0.34400. These ranges measure sensitivity to the available sample. The 20 donor uses span ten dates, seven uses came from one date, and six target dates also served as donors. There are 11 target-roster codes and 16 donor-roster codes. The replay prints every target and donor, including ties and omitted-date scores.

Only the five-click roster met the planned rule. Both stricter checks retained positive gains, but each covered five date groups against a minimum of six. The conditional contrast shows persistence beyond repetition of the same supplied five-click caller codes. Missing or erroneous codes, context, which individuals were observed, and how calls received labels can still affect that contrast. The original [#767](https://github.com/DenisSergeevitch/whales2human/pull/767) also kept one record per identifiable code in a sensitivity that retained unresolved codes. This check compares named target and donor repertoires with explicit disjoint rosters. The [#806](https://github.com/DenisSergeevitch/whales2human/pull/806) comparison instead asked whether a known code's own history beats peer histories. Next test the same comparison on new encounter dates with independently verified identities, complete rosters and matched recording windows.

## Replay

Use Python 3.11+ and the unchanged [S01 CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv). Pass its local path. Both scripts check the input digest. No manual case selection is required.

```sh
python -I experiments/disjoint-roster-repertoire/score.py path/to/DominicaCodas.csv
python -I experiments/disjoint-roster-repertoire/check.py path/to/DominicaCodas.csv
```

OpenAI Codex re-parsed the CSV and enumerated donor pairs separately. The second implementation sums exact hypergeometric probabilities for each category's contribution to the five-draw Brier loss, computes explicit target weights and checks scores, pairings and every omission. It returns gains +0.234549696, +0.214485309 and +0.324105086, respectively. No changes to the frozen rule.
