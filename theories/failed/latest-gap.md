# T02 · Does a fresher cue make a better forecast?

**Repeating the last opening marked as the wearer's was more accurate than the update on all nine
dates.** Replacing an older cue from another voice with the latest one
reduced error on the seven early dates, but increased it on both May
dates. This particular forecast failed to transfer.

At another source's second click, take the gap between its first two
clicks. Call that source A and the wearer B. Predict the first gap of B's
next marked call, provided B starts within five seconds. This question
differs from [W03](../../discoveries/paired-starts.md), which selected
pairs after both voices had started.

After the [maintainer’s source check](https://github.com/DenisSergeevitch/whales2human/pull/5#pullrequestreview-6430844941),
use the [audited estimates](#checking-both-tags) below. Two of the
original 215 development windows have conflicting wearer assignments.
The conclusion survives their exclusion. B means the annotated role
throughout. Its identity remains uncertain.

## What to compare

1. **Last** repeats B's most recent first gap.
2. **Own** averages B's last two first gaps.
3. **Context** averages those two gaps and the preceding non-focal gap.
4. **Update** substitutes A's current first gap for the preceding non-focal one.

The original four forecasts at 5c3759b use the same returns. The previous non-focal call could belong
to a different animal. Nothing is fitted. The table gives mean absolute
errors in ms, averaging the dates equally within each collection.

| Date | Scored | Last | Own | Context | Update |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 7 | 3.38 | 3.56 | 22.09 | 13.66 |
| 2014-04-24 | 9 | 7.78 | 6.13 | 9.65 | 11.21 |
| 2014-04-29 | 2 | 13.73 | 24.33 | 120.76 | 59.47 |
| 2015-03-02 | 136 | 29.36 | 34.28 | 40.08 | 42.05 |
| 2015-03-19 | 16 | 24.67 | 26.83 | 35.49 | 27.26 |
| 2015-03-26 | 38 | 19.38 | 19.23 | 33.19 | 26.44 |
| 2015-03-31 | 7 | 21.88 | 25.70 | 49.04 | 49.91 |
| **[S01](../../SOURCES.md#s01-dominica-dialogues)** | **215** | **17.17** | **20.01** | **44.33** | **32.86** |
| 2018-05-20 | 38 | 28.45 | 37.67 | 49.20 | 52.52 |
| 2018-05-23 | 23 | 10.54 | 17.80 | 25.14 | 36.71 |
| **[S04](../../SOURCES.md#s04-may-recordings)** | **61** | **19.49** | **27.74** | **37.17** | **44.62** |

Update beats Last on 75/215 and 19/61 individual returns. A real gain
over Context can coexist with poor performance against B's own history.

## Checking both tags

The original code discarded the other tag before checking conflicts.
Following [#21](https://github.com/DenisSergeevitch/whales2human/pull/21)
and [#66](https://github.com/DenisSergeevitch/whales2human/pull/66), compare
all [S01](../../SOURCES.md#s01-dominica-dialogues) development tags first.
Flag both role-1 rows for equal length (≥2 clicks) and every gap within
2 ms across tags that day. This conservative screen allows chance matches
at unrelated times. Its 47 links (39 on April 29 and eight on March 31)
touch 90 distinct rows. Links need not be unique. This is a retrospective
quality check using whole series. Keep the original order and forecast
slots so ambiguous calls cannot create replacements.

Two March 31 windows lose both histories and their target. In sw090b001,
rows 2379/2382/2384 match sw090a001 2093/2096/2098. In sw090b004,
2547/2549/2551 match sw090a004 2259/2261/2263. The removed primary
cues were 2383 and 2550. Their Update errors were 4.77 and 22.77 ms.
Count each exclusion once at the history step. No additional target-only
exclusions. No other date changes in either view.

| View | Scored | Last | Own | Context | Update |
| --- | ---: | ---: | ---: | ---: | ---: |
| March 31 primary after audit | 5 | 25.43 | 29.23 | 63.96 | 64.36 |
| **Seven dates after audit** | **213** | **17.68** | **20.51** | **46.46** | **34.92** |
| March 31 alternate before | 20 | 21.32 | 19.39 | 18.93 | 20.22 |
| March 31 alternate after | 18 | 22.26 | 19.69 | 19.76 | 21.01 |
| Seven dates alternate before | 218 | 26.86 | 31.88 | 39.89 | 37.95 |
| Seven dates alternate after | 216 | 27.00 | 31.92 | 40.01 | 38.06 |

The next table drops one date and reports Context minus Update in ms.
The alternative view still reverses sign without April 16.

| Omit | Original | Audited | Alternate original | Alternate audited |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 11.98 | 12.06 | −0.90 | −0.90 |
| 2014-04-24 | 13.64 | 13.72 | 2.53 | 2.53 |
| 2014-04-29 | 3.17 | 3.25 | 1.70 | 1.71 |
| 2015-03-02 | 13.71 | 13.79 | 2.59 | 2.60 |
| 2015-03-19 | 12.01 | 12.09 | 4.05 | 4.06 |
| 2015-03-26 | 12.26 | 12.34 | 1.14 | 1.15 |
| 2015-03-31 | 13.53 | 13.53 | 2.48 | 2.48 |

After abstaining twice, 308 primary forecasts leave 72 late or missing,
23 conflicting targets and 213 scored. Update beats Last 74 times.
Rotation mean +5.02 ms vs +11.54 observed, tail .001 (208 movable).
The gain is +10.08 ms with >100 ms lead (200), +13.72 for the gap
range check (190) and +14.13 in isolation (75). Both full May outputs
match the original byte for byte. An independent integer-gap enumeration
and deletion from the separately recounted original windows reproduced
every match, retained case and date deletion.

## Two revealing exchanges in the original run

- On April 29, [S01](../../SOURCES.md#s01-dominica-dialogues) row 3514
  opened with 425.54 ms. The wearer's row 3515 followed with 404.19 ms.
  Update missed by 18.83 ms against 136.93 ms for Context. This date has
  only two cases. Removing it cuts the average gain from 11.47 to 3.17 ms,
  below the planned 5 ms. Dropping March 2, the largest day, gives 13.71 ms.
- On May 23, [S04](../../SOURCES.md#s04-may-recordings) sheet
  `sw143a_Coda_7`, row 23 began with 25.30 ms. The next wearer opening
  (24) lasted 476.82 ms. Update missed by 148.05 ms, Last by 3.97 ms.
  Even with 1.93 s between the cue and B's start, shifting toward the other
  voice was costly. Row numbers include headers.

## Original controls

The [plan and decision log](../../experiments/next-gap-plan.md) fixed the
rule before these scores. Dates were reused from launch work. All six
spent dates stayed out. Cyclically shifting the new cue within each
recording (999 draws) preserves local inventories and circular order.
The mean gain over Context was +4.95 ms vs +11.47 observed on S01
(208 movable, add-one tail .001), and −7.72 vs −7.45 on May (55 movable,
tail .463). Shifting one feature breaks its association with the immediate
history too. A small tail cannot establish imitation. Removing either May
day still leaves a loss of 3.32 or 11.58 ms.

| Change, applied separately | S01 gain in ms | May gain in ms |
| --- | ---: | ---: |
| Swap tags on four dates / include disputed May sheet 27 | +1.94 (218) | −7.27 (69) |
| Require more than 100 ms of lead | +10.02 (202) | −7.34 (58) |
| All five gaps 15–500 ms, post hoc | +13.64 (192) | −8.58 (56) |
| No interleaving in either opening, omit May 23 sheet 8, post hoc | +12.92 (76) | −15.85 (31) |

Counts in parentheses are returns. The last two checks use outcome
information, so they diagnose errors only.

## Original sampling funnel

Use [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues) role 1
and [Gubnitsky et al.](../../SOURCES.md#s04-may-recordings) Focal 1 as
the nominal wearer. S01's [annotation methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC11076547/)
use acoustic properties to assign sources. We use the supplied labels
independently of timing agreement. We cannot resolve all echoes or identify
individuals from these tables. Arrival on one instrument does not prove
that a particular whale heard the cue. A shared activity can drive both
rhythms.

Use one S01 tag per date and the launch May inventory without duplicate
excerpts. Eight sheets have blank focal labels (243 calls) and one is
disputed (84 calls). From the rest, forecast once per last B start,
requiring recent history and no intervening B start by A's second click.

| Funnel | S01 | May |
| --- | ---: | ---: |
| Calls / clicks | 2,453 / 13,891 | 431 / 2,402 |
| Wearer calls | 860 | 248 |
| Incomplete cue / insufficient history | 4 / 1,106 | 0 / 65 |
| Already started / conflicting cue marks | 61 / 10 | 15 / 0 |
| Pending forecast | 102 | 25 |
| Issued | 310 | 78 |
| No recorded return in time / disputed target | 72 / 23 | 17 / 0 |
| Scored | 215 | 61 |

An unobserved return is not evidence of silence. This cannot tell whether
B replied. Test the next opening on new synchronized tags with localized
callers, checking extra predictive value against Last from the outset.

[Replay](../../experiments/README.md#next-opening) · [Open question](../current/shared-rhythm.md) · [PR #5](https://github.com/DenisSergeevitch/whales2human/pull/5)
