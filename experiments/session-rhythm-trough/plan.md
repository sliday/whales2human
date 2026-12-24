# T-1762 · A five-click rhythm trough within recording groups

2026-12-24 · @SeiOkami with OpenAI Codex · exploratory registration

[T-1762](../../theories/current/rhythm-universals.md) found a cross-ocean rhythm resemblance that one smooth cloud could largely explain. Here the deciding observation is a depletion between two fixed rhythm bands **within a date and recording group**, using no supplied coda-type label. A single unimodal density has unimodal probabilities over equally spaced, equal-width bands. Combining units, dates or type assignments can create a pooled valley. A session valley can still arise from different callers or annotation selection.

## Rows and clock

One marked coda, unknown producing whale, assessed at its fifth and last marked click. The four native inter-click intervals (ICIs) are seconds. There is no recorded inter-coda clock in this test and no listener forecast. Use the following archives separately. They are spent, with no holdout or fitting of bands.

- [S01](../../SOURCES.md#s01-dominica-dialogues) Sharma et al., DSWP and Project CETI, pinned revision `7228c8e`, `DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`. Use EC1, known Unit and every complete 2005–2016 date, parsed day first with slash or hyphen. Strip surrounding whitespace and exclude blank/NA/N/A/#N/A/UNK/UNKNOWN/ZZZ units case-insensitively.
- [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas) Hersh et al., Watkins archive/WHOI, OSF v2, `IDcallR_SpermWhaleCodas.csv`, SHA-256 `9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4`. Use CAR through 1995 with positive integer `grpvar`, month-first dates and date/year agreement. Exclude modern CAR overlap with S01. These past Watkins recordings recur in S28V and were examined for pace and W04. Their clan and caller assignments are unknown.

Require exactly five reported clicks and the first four ICIs finite and strictly above 15 ms. Neither reported duration, type nor source row order supplies an outcome. In source order drop a later eligible row if each of its four ICIs differs by strictly less than 2 ms from one earlier retained eligible row on that date, across group labels. Repeat keeping every row. Date × Unit or date × grpvar requires at least 20 retained codas. Before deduplication and with no rhythm outcomes computed, 54 S01 strata on 50 dates and 13 S19 strata on 13 dates met the size screen. Both dates and ISO year-week blocks keep all views together. S03 lacks clan labels and is outside the score.

## Contrast

For gaps a,b,c,d, use z = ln((a+b)/(c+d)). Compare half-open bands [−.12,.12), [.20,.44), [.52,.76). Zero is the equal-span ratio by construction. The proportional slope of 1.883 already reported for label-selected Dominica 1+1+3 by [T-1097](../../theories/failed/coda-1097.md) has a log of about .633, which rounds to .63. Half that log rounds to .32. Doubling this midpoint gives the fixed third center .64. Width .24 leaves .08 between bands and is fixed without seeing their occupancy. No small-integer grid or type clustering is tested.

Let L,M,R be band counts and N all eligible calls in a stratum, including calls outside the three bands. Score min(L−M,R−M)/N. Average strata equally within date and dates equally within archive. Show both margins, pooled comparison, signs by date and weaker shoulder. Resample the observed ISO year-week blocks with replacement 9,999 times, including each block's dates with multiplicity, and report central 95% percentile intervals (linear interpolation, RNG seed 176265, reset per archive). Describe support and the sign after omitting each date, block, and Unit or grpvar. Re-average over remaining strata and dates under omission.

## Decision and controls

Require at least 8 dates and 5 ISO week blocks per archive. Before scoring, use only the retained stratum sizes to simulate 200 multinomial worlds per archive and setting (seed 176266). Set L/M/R/outside probabilities to (.25,.10,.25,.40) for a planted 15-point valley, (.17,.17,.17,.49) for a flat center, and (.27,.16,.16,.41) on odd ISO weekdays and (.16,.16,.27,.41) on even weekdays for a changing single shoulder. Apply the native estimate, resampling and omission gates below with 999 bootstrap draws. Require at least 80% planted detection and at most 10% support under each null. Otherwise report inadequate calibration. This checks sensitivity to a clear valley. It does not imply 80% sensitivity at .05.

Support in an archive requires a native estimate ≥.05, lower interval bound >0 and strictly positive estimates under every single date/block/group omission. Also require positive overall estimates when restoring near copies and when rounding retained marks to 1 ms, half up. Round intervals directly, then separately round cumulative arrival marks with grid offsets 0, .25, .50 and .75 ms before differencing. Keep primary membership fixed for rounding. Report estimates by total ICI span <.80, [.80,1.20) and ≥1.20 seconds, rerunning the same 20-coda stratum screen, as descriptive controls. An upper native interval bound below .05 contradicts the specified effect in a calibrated archive. Other failures are inconclusive. Cross-archive support requires both archives. An S19 result cannot settle the EC1-specific interpretation.

Separate dataset terms are unclear. Link the originals and publish small derived aggregates and code only. Selection by observers, repeated whales and non-independent marks can survive every check.

Replay from checkout: `python -I -X utf8 experiments/session-rhythm-trough/score.py --dominica PATH --idcall PATH`. Independently rebuild band counts and archive estimates with `check.py` at the same path and arguments. No external dependencies.
