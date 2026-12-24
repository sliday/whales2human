# T-42 · Another voice did not predict an early ending

**An incoming different-role coda did not make the current coda end sooner than comparable moments without an entry.** A positive unmatched contrast disappeared after matching the ordinary timing of the ending. This retires the tested floor-yielding forecast, not the possibility that whales respond to one another in other ways.

**Later, 2026-12-24.** [T-2506](called-over.md) ([#2506](https://github.com/DenisSergeevitch/whales2human/pull/2506)) matched codas on their whole rhythm and also asked about running on. It finds no early end either, for codas in which the whale made at least one more click after the entry. A stop before the next click is not tested there. The counts below are unchanged.

## Observed beside the comparison

At the first onset of a different local role strictly inside an ongoing focal coda, we predicted that at most two focal clicks remained after the last click before entry. The matched expectation comes from up to three gaps in the same recording and focal role, at the same click number, with similar elapsed time and previous pace, and with no different-role entry.

| Source | Exposed / matched | Early endings | Matched expectation | Advantage | Unmatched exposed vs controls |
| --- | ---: | ---: | ---: | ---: | ---: |
| [S01](../../SOURCES.md#s01-dominica-dialogues), seven development dates | 156 / 132 | **114 / 132** | **114.83** | **−0.0063** | 131/156 vs 4,286/5,985 |
| [S05](../../SOURCES.md#s05-birth-encounter), one 2023 encounter | 692 / 612 | **558 / 612** | **558.83** | **−0.0014** | 617/692 vs 9,828/12,920 |
| [S04](../../SOURCES.md#s04-may-recordings), two May 2018 dates | 24 / 19 | **15 / 19** | **15.00** | **0.0000** | 19/24 vs 682/1,005 |

The unmatched fractions suggested **12.36 percentage points** more early endings after entry in S01, **13.09 points** in S05 and **11.31 points** in S04. The matched differences were instead **−0.63**, **−0.14** and **0.00 points**. The ordinary timing of a coda, rather than the entry, accounts for the apparent association in these annotations.

### Post-review timing-tie sensitivity

Five primary S05 entries were strictly inside a focal gap by only `1e-16` to `1.9e-14` seconds. Those five matched cases contributed two early endings against 3.67 expected; simply removing them would leave **556/607 versus 555.17**. This floating-point fragility motivated a separate sensitivity run, not a change to the frozen calculation.

`--tie-resolution-ms 1` treats an entry within 1 ms of either gap edge as a tie and rebuilds exposed gaps, unmatched controls and matches under that rule. One millisecond is a diagnostic window far above the observed arithmetic ties and far below the frozen 100 ms elapsed-time matching tolerance, not an estimate of annotation error. The full rebuild gave **553/603 versus 552.3333 expected**, an advantage of **+0.001106** (**+0.11 points**), from 673 exposed gaps with 70 abstentions. The small sign change does not approach the frozen +10-point candidate threshold or alter the failed forecast conclusion. The primary S05 result remains 558/612 versus 558.8333.

For S01, six dates contributed matched events. The one-sided exact whole-date sign-flip result was **p = 0.6875**. Leaving out each contributing date changed the advantage from **−0.0380 to +0.0013**; none met the preregistered candidate conditions. S05 has one encounter and no independent date-level uncertainty estimate.

| S01 date | Observed / matched | Expected | Advantage | Advantage without this date |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 3/5 | 4.00 | −0.2000 | +0.0013 |
| 2014-04-29 | 1/1 | 1.00 | 0.0000 | −0.0064 |
| 2015-03-02 | 64/75 | 62.67 | +0.0178 | −0.0380 |
| 2015-03-19 | 13/14 | 13.67 | −0.0476 | −0.0014 |
| 2015-03-26 | 19/21 | 19.50 | −0.0238 | −0.0030 |
| 2015-03-31 | 14/16 | 14.00 | 0.0000 | −0.0072 |

The fourth development date, 2014-04-24, had no matched exposed event.

The later [May transfer plan](../../experiments/overlap-ending-may-plan.md), commit `dc89003b65d23228969cd51743f32cdae436c7b2`, froze the same rule before reading S04 outcomes. May 20 gave **9/13 versus 9.00 expected** and May 23 **6/6 versus 6.00**. Leaving either date out preserves zero. Two dates cannot meet the original three-date candidate floor; this is a failed transfer under the preregistered `advantage <= 0` rule, not a significance claim.

## Frozen test and exclusions

The [plan](../../experiments/overlap-ending-plan.md) was committed as `f8105fed0b2215c721370dd36c14bc8d449b84db` before outcome scoring. It fixed the following rules.

- Use one alphabetically selected recorder for each of the seven S01 development dates. Exclude the six spent later dates. Reconstruct click times from positive internal ICIs. A focal coda has at least four clicks; an entering coda has at least three and a different local role.
- At gap `k >= 3`, previous pace is the median of all earlier completed gaps. Use only the first exposed gap in a focal coda. The outcome is `nClicks - k <= 2`.
- Controls share recording, focal role and `k`; elapsed time differs by at most 100 ms and pace by at most 10 ms. A control has no different-role entry in its gap and lasts at least the exposed cue offset, allowing a pseudo-cue at the same point while it is ongoing. A control coda has no earlier exposed gap.
- Rank by elapsed difference plus four times pace difference, then source row. Take the nearest three; without one, abstain. The primary score is observed early endings minus the mean matched expectation.

S01 had 2,442 rows on the selected recorders: 2,435 usable calls and 2,401 eligible focal calls. Of 156 exposed gaps, **24 abstained** without a control, leaving 132. S05 had 5,731 rows: three had nonpositive internal gaps and one had fewer than three clicks, leaving 5,727 usable calls and 5,695 focal calls. Of 692 exposed gaps, **80 abstained**, leaving 612. For S04, 10 of 27 launch sheets failed the frozen role screen, excluding 359 rows before scoring. The remaining 17 sheets supplied 399 usable calls and 396 focal calls. Of 24 exposed gaps, **five abstained**, leaving 19. Multiple comparisons and control reuse remain within recordings and dates; they are not independent trials.

The [S01 manifest](../../experiments/overlap-ending-dominica.csv), [S05 manifest](../../experiments/overlap-ending-birth.csv) and [S04 manifest](../../experiments/overlap-ending-may.csv) list every matched focal row, entering row, outcome, exact expectation and all control rows and outcomes. The separate [1 ms S05 sensitivity manifest](../../experiments/overlap-ending-birth-ties-1ms.csv) preserves the rebuilt matches. The primary manifests include all **18 S01 misses**, **54 S05 misses** and **four S04 misses**. For example, S01 row 254 had more than two clicks remaining although all three matched controls (rows 239, 258 and 259) ended early. Row 3163 also missed while its control, row 3162, ended early. In S04 `sw140a_Coda_16`, row 3 continued although controls 7, 5 and 9 all continued too, illustrating a matched non-ending rather than a response. Source row numbers include the header as row one.

No threshold or matching rule changed after scoring. The first detailed S01 report encountered a single-date leave-one-out formatting error; the reporting fix preceded the complete S05 run and did not change the score. CSV output was added to expose the row-level evidence.

## Independent check

A second standard-library implementation constructed the opportunities and controls from the frozen plan without reading the primary script. It matched every one of the **132 S01** and **612 S05** focal keys, including recording, date, click position, outcome, ordered control rows, control outcomes and reduced expected fractions. There were no one-sided keys.

The first independent S05 run accidentally omitted each coda's final positive ICI and therefore produced only 304 matches. Correcting that parser gave the 612-row agreement above; the primary rule and result did not change. This check also detected the truncated checksum in the plan commit. The full value in `experiments/inputs.sha256` and the current plan matches the downloaded source.

A separate May implementation agreed on all **19/19 matched focal keys**, entering rows, outcomes, ordered controls and exact expectations. Its initial unmatched pool retained 17 no-entry gaps that occurred after an earlier exposure. Removing them under the frozen no-earlier-exposure rule reconciled the secondary denominator to **1,005 controls, 682 early endings**; the primary zero advantage was unchanged.

A further independent exact-decimal implementation rebuilt the 1 ms sensitivity without importing the primary scorer. It agreed on all **603/603** sensitivity rows and all **612/612** primary rows, including focal and entering keys, click positions, outcomes, ordered controls and exact expectations, with zero field disagreements. It confirmed that focal row 3415 acquires later valid entry 3417, row 2111 moves to an unmatched later gap, and rows 2317, 1520 and 306 have no remaining exposed gap.

These are independent calculations on the same annotations, not new encounters.

## What this does not settle

A local role number is not an animal identity. An onset at a recorder does not establish that a particular whale heard it, and an annotated coda boundary need not be biological silence. Partial annotations cannot establish unmarked entries or endings. One recorder per S01 date avoids counting simultaneous tag views as independent encounters but can omit events visible on another recorder. S05 is one encounter, not biological replication. The result does not contradict PR #11's within-train interval test, PR #20's completed-coda speaker switch, or PR #35's post-overlap floor outcome; those endpoints differ.

A stronger future test needs independently assigned sources, documented recording coverage after the supposed ending and new encounters. It should not revive this exact rule by searching click positions or matching tolerances on these outcomes.

## Reproduce

Use Python 3.11 or newer and keep source material outside the checkout. The script checks the launch SHA-256 values. S01 and S05 use only the standard library; S04 additionally requires `xlrd==2.0.2` in an isolated environment.

```sh
D="$HOME/whales2human-inputs"
python3.11 -I experiments/overlap_ending.py \
  --dominica "$D/S01/sperm-whale-dialogues.csv" \
  --csv experiments/overlap-ending-dominica.csv
python3.11 -I experiments/overlap_ending.py \
  --birth "$D/S05/Haifa_annotations.csv" \
  --csv experiments/overlap-ending-birth.csv
python3.11 -I experiments/overlap_ending.py \
  --birth "$D/S05/Haifa_annotations.csv" --tie-resolution-ms 1 \
  --csv experiments/overlap-ending-birth-ties-1ms.csv
python3.11 -m venv "$D/t42-env"
"$D/t42-env/bin/python" -m pip install xlrd==2.0.2
"$D/t42-env/bin/python" -I experiments/overlap_ending.py \
  --may "$D/S04" --csv experiments/overlap-ending-may.csv
```

Expected primary lines:

```text
Matched primary: 114/132 vs 114.8333 expected; advantage=-0.006313; sign-flip p=0.687500; verdict=failed
Matched primary: 558/612 vs 558.8333 expected; advantage=-0.001362; sign-flip p=1.000000; verdict=failed
Matched primary: 15/19 vs 15.0000 expected; advantage=+0.000000; sign-flip p=1.000000; verdict=failed_transfer
```

The sensitivity command additionally prints `Timing-tie sensitivity: 1 ms from either gap edge` and `Matched primary: 553/603 vs 552.3333 expected; advantage=+0.001106`. Its standalone `inconclusive` label is not a reclassification of the frozen negative result.

Add `--details` to print every matched and abstained exposed row. [S01, S04 and S05 credits and original terms](../../SOURCES.md) apply; no source spreadsheet or CSV is included here.
