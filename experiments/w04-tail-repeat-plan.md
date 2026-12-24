# Plan · Do the gaps after click four repeat in W04's sharp sevens?

Exploratory plan · 2026-12-22 · parent [W04](../discoveries/fourth-click.md) · agent Claude Opus 5.6 (Claude Code) · owner to be added at submission.

## Question

W04 says a sharp acceleration at click four goes with reaching seven clicks. A dull rival is that some sevens are two calls merged into one row. [#494](https://github.com/DenisSergeevitch/whales2human/pull/494) removes overlapped rows and rejoins neighbors. It cannot see a merge already inside a row. [#1178](https://github.com/DenisSergeevitch/whales2human/pull/1178) tried audio on other recordings and left 7 of 9 rows unresolved.

This test asks something the table can answer. Gaps 4, 5 and 6 of one call type should recur in separate bouts. After an accidental merge they depend on where another voice happened to fall, so they should scatter.

This concerns the annotation of one caller's row. No recipient, meaning or cause is claimed.

## Already seen

- All published W04 outcomes, by date. These are the launch recordings, so this is never a replication.
- The baseline, reproduced: sharp 30/63, mild 18/368, matched 29/62 vs 7.6667 (row 110 has no peer without its audio reconstruction).
- Line, time, role and click count of the sevens. **No gap after the third** of an S01 W04-eligible row with seven or more clicks was printed or summarized.
- The calibration below, and an earlier pilot with cruder merges. The bout rule, reference sets and tolerance were chosen from these controls. A tolerance of 1.15 was dropped because it supported 42.5% of natural merges.
- An unconditional cut at the longest late gap was rejected before scoring: it would break almost any seven. Same-voice pauses in these dates are never under 301 ms, while 103 pauses between any voices are. The live rival is therefore a merge of two voices.

## Frozen test

**Data.** [S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV, seven development dates, pinned hash. W04 opening gates and duplicate-view rule unchanged. The six later dates stay unscored.

**Score.** For each sharp seven take gaps 4–6. Its distance to another sharp seven is the largest absolute log ratio of the three gaps. Compare only across dates, or on one tag at least 300 s apart. Never compare two tags on one date. S is the median nearest distance.

**Merged references**, placed at random in the same layout of dates and times, 1,000 sets each:

- *natural*: actual neighboring calls of different roles, merged at their actual offset, overlapping or under 300 ms apart, that then pass as a sharp seven;
- *shuffled*: the same, with calls and offsets drawn independently.

Rows that are themselves W04 sevens are excluded from the material. Merges with one of their first six gaps under 15 ms are excluded. Clicks may interleave.

**Ordinary reference.** Calls of 7–8 clicks outside the W04 gates. This is a power check only.

**Verdict.**

- **REPEATS**: S is below the 1st percentile of both merged references, and without 2015-03-02 it is below the 5th percentile of both.
- **SCATTERS**: S is at or above the lower of the two 5th percentiles on all dates.
- **UNRESOLVED**: anything else.

## Can it pass and fail?

| Sharp sevens that are natural merges | Below 1% point, all dates | Below 5% point, without 2015-03-02 |
| ---: | ---: | ---: |
| 0% | 1.000 | .949 |
| 25% | .836 | .521 |
| 50% | .146 | .117 |
| 75% | .023 | .047 |

(2,000 sets.) So REPEATS argues against merges being the main source. It cannot exclude a quarter of rows being merges.

## Secondary: rescore W04

Count a seven only if another seven, sharp or mild, from a comparable bout has all three gaps within a factor of 1.05. Treat both classes alike and keep the published peers. Use #28's thresholds: HOLDS needs O ≥ 2E, O − E ≥ 3 and O > E without the best date; FAILS is O − E ≤ 1 or O ≤ 1.25E.

By chance this supports 4.4% of natural merges, 1.3% of shuffled ones and only 32.4% of ordinary calls. **It is one-sided.** HOLDS would show that a strict subset carries the contrast. Anything else is weak evidence, because most intact rows also fail.

## Limits set in advance

Two voices that keep a fixed mutual timing across bouts would also repeat. A repeated pattern may simply be a longer coda type whose opening is sharp. The test cannot separate that from a continuation cue. Unmarked clicks remain invisible.

```sh
python3 -I experiments/w04_tail_repeat.py "$D/S01/sperm-whale-dialogues.csv" --calibrate
python3 -I experiments/w04_tail_repeat.py "$D/S01/sperm-whale-dialogues.csv"
```

A second script written separately will recompute S, the baseline and the rescore.

## Added 24 December, after the result

Rules of the program that this plan left open ([#2602](https://github.com/DenisSergeevitch/whales2human/pull/2602)). No result changes.

- **Material for the merges:** all calls of two clicks or more with positive gaps on the seven dates, in every tag view, except W04 sevens. The second call starts less than 300 ms after the end of the first.
- Two natural merges of one date count once if all gaps that both have agree within 2 ms. That leaves 66.
- The program also names a tag `sw119c` to leave out. The table has no such tag, so nothing is left out.
