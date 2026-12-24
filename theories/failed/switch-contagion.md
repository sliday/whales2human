# T-268 · When one whale changes coda type, does the next whale change too?

**Retire this cue.** Corrected after review: equal-date gain **−0.00114** on seven development dates (positive on 1/7), p = 0.6054 for a shuffled cue and 0.6993 for a rotated one, against the series threshold 0.0024. Six later dates: +0.00049 (5/6).

**This is a second analysis of the same recordings, not a new or independent result.** [T-135](type-switch.md) ([PR #135](https://github.com/DenisSergeevitch/whales2human/pull/135)) had already retired this question on the same seven development dates.

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #268](https://github.com/DenisSergeevitch/whales2human/pull/268) · [Frozen plan](../../experiments/switch-contagion-plan.md) · [Replay](../../experiments/README.md#t-268) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

Changing type could prompt a listener to change too, as in a shift of topic. **Rival:** Each whale switches at its own rate, and switching happens in phases of the exchange that its own history already reflects.

- **Cue.** 1 if the cue's click count differs from the caller's previous coda within 60 s, else 0.
- **Outcome.** The recipient's reply has a different click count from the recipient's own last coda.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/switch-contagion-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## What this adds to T-135

[T-135](type-switch.md) by @Takexito asked whether A's change of click count predicts that B's next coda changes from B's own previous one. It found a date-mean gain of −0.0038 bits on the same development dates, six of which had cases. It was merged on 2026-12-20. The first versions of this report did not mention it.

Both tests fail. What differs here is the method:

- **Reply rule.** The recipient is the first other role to start within 10 s after the cue ends, and the forecast is made at that reply's onset. T-135 starts from B's coda and takes the latest coda by another role that ended 0.5 to 10 s earlier.
- **Baseline.** The recipient's last click-count class and the reply latency are included. T-135 used switch rates over 120 s, B's call interval and whether A had already matched B.
- **Rotation.** The cue is rotated within recording and caller, and the forecast gain is rescored. T-135 rotated it within the recording and compared a log odds ratio.

The scores (Brier here, bits there) cannot be compared directly. Two failures on the same recordings count once, not twice.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/becdd5df0ee0e8325c583dd83b4e3388d9838237/theories/failed/switch-contagion.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/becdd5df0ee0e8325c583dd83b4e3388d9838237/experiments/switch_contagion.py) stay available.

- **Overlapping codas.** The plan excludes cues with another role calling during them. The code missed codas that began before the cue and ended inside it. All overlaps are now excluded, in this script and in the recount, which had repeated the error.
- **Cohort.** The plan asks for valid gaps on the cue only. The code also dropped replies and histories shorter than three clicks, although only their click counts are used. They are now kept.
- **Callers without a recent coda.** The plan sets the cue to 0 when the caller has no previous coda within 60 s. Both scripts drop those cases instead: 43 on the development dates and 14 on the later ones. The frozen analysis script dropped them too. The frozen recount kept them, and was changed on 2026-12-22 to match, which this list did not say. Keeping them as planned gives 561 cases and a gain of −0.00141 on 1/7 dates, with coefficient −0.0236 and −0.00014 on the later dates (2/6). The verdict stays a fail. This was computed after the outcomes were known. To repeat it, set `f` to 0 in `build` where `cp` is `None` instead of skipping the case. The scripts and the headline are unchanged.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to a report on the first test of this series that is not in this tree. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 940 | −0.00107 | 1/7 | +0.0125 | 0.7522 | not run | +0.00005 (6/6) | fail |
| **Corrected, 2026-12-22** | 518 | −0.00114 | 1/7 | +0.0660 | 0.6054 | 0.6993 | +0.00049 (5/6) | fail |
| Corrected, callers without a recent coda kept at cue 0, as planned | 561 | −0.00141 | 1/7 | −0.0236 | 0.6454 | 0.8372 | −0.00014 (2/6) | fail |
| Corrected, baseline knows when the recording's marks began | 518 | −0.00150 | 1/7 | +0.0666 | 0.6324 | not run | not run | sensitivity |

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'calls': 2491, 'eligible': 518, 'no caller history': 43, 'no recipient history': 132, 'no reply within 10 s': 569, 'other voice already calling': 1222, 'short or invalid gaps': 7}`. Later counts: `{'calls': 592, 'eligible': 149, 'no caller history': 14, 'no recipient history': 32, 'no reply within 10 s': 168, 'other voice already calling': 228, 'short or invalid gaps': 1}`.

| Tag | Date | Cases | Outcome = 1 | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 23 | 17 | 0.20095 | 0.20285 | −0.00190 |
| sw114b | 2014-04-24 | 9 | 0 | 0.01263 | 0.01245 | +0.00018 |
| sw119a | 2014-04-29 | 6 | 2 | 0.17189 | 0.17297 | −0.00109 |
| sw061b | 2015-03-02 | 312 | 89 | 0.28768 | 0.29203 | −0.00435 |
| sw078a | 2015-03-19 | 44 | 5 | 0.12541 | 0.12564 | −0.00023 |
| sw085a | 2015-03-26 | 83 | 19 | 0.11995 | 0.12054 | −0.00059 |
| sw090a | 2015-03-31 | 41 | 2 | 0.07727 | 0.07727 | −0.00000 |
| sw091b | later | 38 | 2 | 0.03165 | 0.03163 | +0.00002 |
| sw097a | later | 8 | 0 | 0.00698 | 0.00702 | −0.00004 |
| sw100b | later | 48 | 15 | 0.19710 | 0.19582 | +0.00128 |
| sw115b | later | 12 | 3 | 0.21502 | 0.21392 | +0.00110 |
| sw133b | later | 32 | 8 | 0.10282 | 0.10240 | +0.00041 |
| sw134a | later | 11 | 3 | 0.23794 | 0.23779 | +0.00015 |

- **Equal-date gain** −0.00114, positive on 1/7 development dates. Dropping each date gives −0.00136 to −0.00060.
- **Shuffled cue** (1,000 permutations within date and stratum): median −0.00082, 95th percentile +0.00323. p = 0.6054.
- **Rotated cue** (1,000 rotations within recording and caller): median −0.00071, 95th percentile +0.00137. p = 0.6993.
- **Pooled coefficient** +0.0660 (expected positive).
- **Later dates** (reuse check): +0.00049, positive on 5/6. *Post hoc sensitivity checks, added 2026-12-22 in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654):* +0.00058, 4/5 without 1 April 2015, and +0.00085, 3/3 with those dates also joined when at most three days apart. Both use calendar gaps only and do not show that 31 March and 1 April are one encounter: the first has codas of units F and U, the second of unit S, with no identified whale in common. Six dates joined by recorded unit (S, J, A): +0.00065, 3/3. Joined by an identified whale in common: +0.00065, 4/4. All three units were also recorded on development dates ([units and whales by date](../../experiments/README.md#1654-s01-later-dates)). The verdict comes from the development dates and stays.

**Reading.** Knowing that the caller changed click count did not improve the forecast of a change by the recipient. This is a statement about the forecast, not about cause. The cue and outcome are the exact complements of #266 (`steady-caller`), which was closed for that reason. It repeats the negative answer of [T-135](type-switch.md) on the same recordings and adds no independent evidence.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Reply row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 164 | 166 | sw061b, role 2, 4 | +1.000 | 0 | 0.2501 | 0.5798 | +0.3297 |
| hurt | 1758 | 1760 | sw085a, role 1, 7 | +1.000 | 1 | 0.4277 | 0.4486 | +0.0209 |
| hurt | 3210 | 3213 | sw106a, role 1, 4 | +1.000 | 1 | 0.4578 | 0.4753 | +0.0175 |
| helped | 1151 | 1153 | sw061b, role 2, 5 | +1.000 | 1 | 0.7926 | 0.5586 | −0.2340 |
| helped | 3138 | 3139 | sw106a, role 2, 5 | +1.000 | 0 | 0.6920 | 0.6737 | −0.0183 |
| helped | 1686 | 1688 | sw085a, role 1, 6 | +1.000 | 0 | 0.6874 | 0.6747 | −0.0127 |

## Independent check

[switch_contagion_check.py](../../experiments/switch_contagion_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the corrections it reproduces the case and outcome totals on the development and later dates. It repeats the arithmetic on the same recordings and is not a replication. Both versions once shared the overlap error, so their agreement had not exposed it. Both corrected versions also drop callers without a recent coda, so their agreement does not test that choice.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. The outcome is conditional on a reply within 10 s, so it describes replies that happened, not whether one happens. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

**Power under missing codas** (added 2026-12-22, [#1761](https://github.com/DenisSergeevitch/whales2human/pull/1761)). S01 may lack codas. How many is not known. In 100 made tables where every change of click count was followed by a change in the reply, this rule found the effect in 85. With 17% or 31% of the other roles' codas dropped at random it found it in 63 and 53. These are strong planted effects, so this null result says little about weak ones. [Script](../../experiments/series_missing_codas.py).

## Next decisive test

Freeze the corrected rule and score it once on independent encounters with localized, fully marked voices. For reply tests, include the shared tempo or activity of the preceding minute in the baseline.
