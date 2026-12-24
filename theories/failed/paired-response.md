# Does a whale level out after its partner takes the next turn?

**Retire the quarter correction.** On three previously studied Dominica dates, moving the predicted pitch a quarter of the way toward horizontal gave **11.12°** mean absolute error. Holding pitch constant gave **3.37°** and continuing its recent trend gave **5.04°**. Only April 29 favored the correction.

[T-2014](https://github.com/DenisSergeevitch/whales2human/pull/2014) · @loglapa with Codex · 23 December 2026 · exploratory [T01](../current/dive-intention.md) · [Frozen plan](../../experiments/paired-response-plan.md) · [Replay](../../experiments/README.md#paired-response)

The [archive screen](../../experiments/paired-response-archive.md) found no qualifying new pair. We reused the [paired swing](paired-swing.md) encounters to test turn order, distinct from [click spacing](level-pitch.md) and [pitch alignment](even-pitch.md). Assayag et al.'s [S19A](../../SOURCES.md#s19a-retagged-deployment) annotations link a coda credited to A on A's tag to a nonwearer mark on B's tag. In S the last preceding mark on B credits B. In C it credits a nonwearer, possibly a third whale. At one second after B's marked last click, predict B's mean signed pitch four to five seconds later using Jacobs et al.'s [S06 v2](../../SOURCES.md#s06-depth-and-posture). The cue changes only S forecasts.

## How much closer to horizontal?

Positive reduction means the magnitude of mean pitch fell. Contrast subtracts C from S. Pre compares two one-second windows five seconds apart ending before the current onset. Errors are absolute, in order of persistence, trend and cue. All angles in degrees.

| Date | Matches / unique C | Reduction S / C | Contrast | Pre contrast | S errors | C errors |
|---|---:|---:|---:|---:|---|---|
| 2014-04-29 | 3 / 2 | 1.35 / −1.81 | +3.16 | −2.45 | 3.09 / 8.16 / 2.34 | 1.81 / 2.82 / 1.81 |
| 2015-03-31 | 3 / 3 | 2.01 / 3.32 | −1.30 | −0.61 | 5.32 / 3.44 / 12.13 | 4.47 / 10.78 / 4.47 |
| 2015-04-01 | 19 / 4 | 0.12 / 1.41 | −1.28 | −2.29 | 1.69 / 3.52 / 18.88 | 2.42 / 4.90 / 2.42 |
| Equal dates | 25 / 9 | 1.16 / 0.97 | +0.19 | −1.78 | 3.37 / 5.04 / 11.12 | 2.90 / 6.17 / 2.90 |

The contrast cleared zero and the placebo. Four of eight whole-date sign flips reached it, including ties. Omitting each date in table order gives −1.29°, +0.94°, +0.93°. Pooling the adjacent dates by matches gives +0.94° across two groups. These dates may share animals. The tail describes sensitivity with very few groups.

In 17 of 25 comparisons S leveled less. On 091b, S19A line 2725 went from −76.60° to −80.52° while control 2712 went from −67.16° to −66.97°. Even on 090b line 2363, where pitch moved from −67.23° to −64.87°, control 2366 moved 9.30° toward horizontal. A quarter correction was too large at steep angles.

## How much independent coverage was there?

Two post hoc checks leave the forecast and matches fixed. Giving each distinct C equal weight within its date gives +0.30°. Deleting one C at a time with all its matches gives −1.07° to +1.13°. Three of nine deletions reverse the sign. One C (line 2737) served nine times.

For a coverage count only, group decisions by uninterrupted runs of finite B depth ≥20 m through the last sample before decision, separately by tag. The three S cases on April 29 were shallower. The other 22 occupied five runs, two on 090b, one on 091a and two on 091b. The only date favoring the pitch correction supplied no such deep case. Depth and date cannot be separated here. These runs can overlap across animals and do not establish independent encounters.

## Which records contributed?

All views including S01 copies and excerpts stay together by date, all spent, none fitted or reserved. The [plan](../../experiments/paired-response-plan.md) gives clocks and cuts. Intervals below start at sample zero and exclude the endpoint.

| Date | Tags | S19A rows | S06 ends (s) | Within clock / retained |
|---|---|---:|---:|---:|
| 2014-04-29 | 119a/b | 95/94 | 33440/31590 | 75/24 |
| 2015-03-19 | 078a/c | 182/58 | 35570/43806.2 | 9/8 |
| 2015-03-31 | 090a/b | 333/295 | 39795.8/32455 | 176/78 |
| 2015-04-01 | 091a/b | 119/128 | 40304.1/35655.6 | 60/48 |
| 2016-05-12 | 133a/b | 52/157 | no sensor use | 9/0 |

Of 329 candidate links, 167 failed roles and four more had competing wearer credits. Offset changes of ±0.1 s preserved counts and ±1 s gave zero. Of 158 links, one lacked a prior mark, ten crossed REC and 29 overlapped. All 29 S and 89 C had history. Four S lacked a same-direction control 10–600 s away. No follow-up was lost in either class. With replacement, 80 C went unused and 16 control windows repeated beyond first use. Line 2737 alone served nine times. Later marks masked after link selection changed no decisions. Link selection itself uses the whole table and controls can come later.

Matching left substantial imbalance. Equal-date signed S minus C differences in depth (m), pitch (°), depth rate (m/s) and pitch rate (°/s) were +9.93, −1.18, +0.052, +0.532 on A and +9.74, +2.14, +0.019, +0.614 on B. The gap differed by −1.56 s and decision time by +4.32 s. Shared diving and recovery after B's own effort remain plausible.

| Sensor shift (s) | Contrast | Pre | S errors | Changed controls / reversed contrasts |
|---:|---:|---:|---|---:|
| −2 | +2.74 | −3.13 | 3.10 / 3.88 / 11.88 | 2 / 12 |
| −1 | +3.31 | −3.76 | 2.77 / 5.00 / 10.78 | 1 / 11 |
| +1 | +0.85 | +0.40 | 3.16 / 6.05 / 11.35 | 2 / 12 |
| +2 | +5.52 | +1.87 | 3.48 / 4.81 / 12.44 | 3 / 17 |

All shifts retained the same 25 S with ten distinct C each. A second implementation from original inputs agreed on link counts, all nominal line pairs and contrasts to five decimals, and aggregate errors across shifts. No scoring changes after inspection.

Deployment records and buffered cuts cannot bound slips, drift, filtering or annotation delay. The local mark includes travel time only if direct. Without continuous waveforms we cannot check masking, clipping, echoes or rival paths, establish caller identity or physical order, or infer hearing. Missing marks cannot establish silence. The next comparison needs B's own calls with and without a verified partner arrival on new attached pairs across dives, with continuous audio, synchronized depth and independent localization.
