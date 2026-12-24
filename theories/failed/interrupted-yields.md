# T-256 · Does an interrupted whale wait longer before its next coda?

**Retire this cue.** Corrected after review: equal-date gain **−0.00030** on seven development dates (positive on 5/7), p = 0.3497 for a shuffled cue and 0.7333 for a rotated one, against the series threshold 0.0024. Six later dates: −0.00124 (3/6).

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #256](https://github.com/DenisSergeevitch/whales2human/pull/256) · [Frozen plan](../../experiments/interrupted-yields-plan.md) · [Replay](../../experiments/README.md#t-256) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

Being talked over could make a whale hold back before calling again. **Rival:** R's next interval follows its own previous interval. Interruptions happen in busy moments, when everybody speeds up.

- **Cue.** 1 if the caller C started while the recipient R's coda was still going, 0 if C started within 2 s after R's coda ended. R is the other-role coda that C follows most closely. Each R counts once, with its first such C.
- **Outcome.** R's next annotated start comes later than its previous interval: (R next start − R start) > (R start − R previous start). If no next R coda is annotated within 60 s and the annotations run at least 60 s past R's start, the outcome is 1.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/interrupted-yields-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/4962701c1bc10884d2a695a36b1ade3ff21027b4/theories/failed/interrupted-yields.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/4962701c1bc10884d2a695a36b1ade3ff21027b4/experiments/interrupted_yields.py) stay available.

- **What the outcome means.** S01 is a partial annotation, so an empty window is *no annotated start*, not silence. The outcome and conclusions now say so. The title keeps the original question.
- **Future information.** The baseline used R's final duration and click count, which are unknown at C's onset. It now uses only the clicks and time elapsed by C's onset. The cue itself (whether C began before R's last click) is known only from the finished annotation, so this remains a retrospective comparison.
- **Recount.** The checker accepted simultaneous starts. It now requires R to start strictly before C, as the main script does, and the totals match.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to a report on the first test of this series that is not in this tree. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 896 | −0.00011 | 1/7 | −0.1737 | 0.4016 | not run | +0.00033 (1/6) | fail |
| **Corrected, 2026-12-22** | 896 | −0.00030 | 5/7 | +0.1817 | 0.3497 | 0.7333 | −0.00124 (3/6) | fail |
| Corrected, only recipients with a next coda marked within 60 s | 873 | −0.00006 | 5/7 | +0.3105 | 0.1688 | not run | not run | sensitivity |
| Corrected, baseline knows when the recording's marks began | 896 | −0.00041 | 3/7 | +0.1298 | 0.4346 | not run | not run | sensitivity |

The line for recipients with a marked next coda abstains where the frozen rule had scored a missing mark as a long interval. It leaves the verdict unchanged.

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'annotation ends too early': 41, 'calls': 2491, 'eligible': 896, 'no recipient coda just before': 1461, 'no recipient history': 69, 'recipient already used': 17, 'short or invalid gaps': 7}`. Later counts: `{'annotation ends too early': 15, 'calls': 592, 'eligible': 157, 'no recipient coda just before': 401, 'no recipient history': 18, 'short or invalid gaps': 1}`.

| Tag | Date | Cases | Outcome = 1 | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 26 | 11 | 0.22512 | 0.22451 | +0.00061 |
| sw114b | 2014-04-24 | 18 | 8 | 0.23990 | 0.24460 | −0.00470 |
| sw119a | 2014-04-29 | 9 | 4 | 0.16837 | 0.16727 | +0.00110 |
| sw061b | 2015-03-02 | 559 | 285 | 0.21284 | 0.21204 | +0.00079 |
| sw078a | 2015-03-19 | 70 | 37 | 0.21403 | 0.21390 | +0.00013 |
| sw085a | 2015-03-26 | 142 | 81 | 0.22390 | 0.22417 | −0.00027 |
| sw090a | 2015-03-31 | 72 | 41 | 0.21634 | 0.21614 | +0.00020 |
| sw091b | later | 30 | 16 | 0.19838 | 0.19810 | +0.00028 |
| sw097a | later | 9 | 4 | 0.25996 | 0.26375 | −0.00380 |
| sw100b | later | 55 | 30 | 0.20762 | 0.20725 | +0.00038 |
| sw115b | later | 9 | 4 | 0.18229 | 0.18364 | −0.00136 |
| sw133b | later | 43 | 22 | 0.21620 | 0.21504 | +0.00116 |
| sw134a | later | 11 | 5 | 0.23273 | 0.23686 | −0.00412 |

- **Equal-date gain** −0.00030, positive on 5/7 development dates. Dropping each date gives −0.00054 to +0.00043.
- **Shuffled cue** (1,000 permutations within date and stratum): median −0.00052, 95th percentile +0.00050. p = 0.3497.
- **Rotated cue** (1,000 rotations within recording and caller): median +0.00074, 95th percentile +0.00494. p = 0.7333.
- **Pooled coefficient** +0.1817 (expected positive).
- **Later dates** (reuse check): −0.00124, positive on 3/6. *Post hoc sensitivity checks, added 2026-12-22 in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654):* −0.00155, 2/5 without 1 April 2015, and −0.00050, 1/3 with those dates also joined when at most three days apart. Both use calendar gaps only and do not show that 31 March and 1 April are one encounter: the first has codas of units F and U, the second of unit S, with no identified whale in common. Six dates joined by recorded unit (S, J, A): −0.00060, 1/3. Joined by an identified whale in common: −0.00031, 1/4. All three units were also recorded on development dates ([units and whales by date](../../experiments/README.md#1654-s01-later-dates)). The verdict comes from the development dates and stays.

**Reading.** Knowing that C began before R's last click did not improve the forecast of a longer annotated interval. The sign of the pooled coefficient depends on the baseline: −0.17 when it held R's finished coda, +0.18 with only the clicks heard by C's onset.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 139 | sw061b, role 1, 5 | +0.000 | 1 | 0.2284 | 0.2996 | +0.0712 |
| hurt | 3314 | sw114b, role 2, 5 | +1.000 | 0 | 0.3595 | 0.4088 | +0.0494 |
| hurt | 1905 | sw085a, role 2, 5 | +1.000 | 0 | 0.2315 | 0.2791 | +0.0475 |
| helped | 98 | sw061b, role 1, 5 | +0.000 | 0 | 0.4372 | 0.3651 | −0.0721 |
| helped | 1977 | sw085a, role 1, 5 | +1.000 | 1 | 0.1444 | 0.1207 | −0.0237 |
| helped | 3217 | sw106a, role 1, 4 | +1.000 | 1 | 0.6148 | 0.5965 | −0.0183 |

## Independent check

[interrupted_yields_check.py](../../experiments/interrupted_yields_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the strict-onset correction it reproduces every count on all 13 tags (896 and 157 cases, 467 and 81 outcomes). It repeats the arithmetic on the same recordings and is not a replication.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

**Power under missing codas** (added 2026-12-22, [#1761](https://github.com/DenisSergeevitch/whales2human/pull/1761)). S01 may lack codas. How many is not known. In 100 made tables where every interrupted role waited one more of its last intervals, this rule found the effect in 94. With 17% or 31% of the other roles' codas dropped at random it found it in 64 and 42. These are strong planted effects, so this null result says little about weak ones. [Script](../../experiments/series_missing_codas.py).

## Next decisive test

Freeze the corrected rule and score it once on independent encounters with localized, fully marked voices. For reply tests, include the shared tempo or activity of the preceding minute in the baseline.
