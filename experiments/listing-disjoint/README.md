# T-1512 · Shared-call coverage changes which codas count

2026-12-23 · @SeiOkami with OpenAI Codex · [#2304](https://github.com/DenisSergeevitch/whales2human/pull/2304) · [Frozen plan](plan.md) · exploratory

On three reused dates the gate based on shared calls admitted **50 confirmed listings in 108 eligible calls**. The gate based on separate receiver-wearer marks admitted **29 in 79**. Both used the same clock fitted outside each test cell. The equal-date difference was **+16.4 percentage points** (descriptive date bootstrap +3.6 to +32.2). Uncertain source credit and competing copies allow differences from **−33.4 to +56.7 points**. The planned decision is **inconclusive**. The gate changed the denominator, but the tables leave the size of any inflation unresolved.

## What the gates selected

Each target is a coda credited to the wearer of tag B. The same clock and strict match outcome are evaluated under two retrospective local screens. The pooled gate takes its flanking marks from shared-call links. The separate gate takes them from unlinked or linked A-wearer marks that did not enter that target's clock fit and are farther than 2 s from the target projection. A third screen applies that same centre exclusion to the pooled gate. Parent [T-1512](../../theories/current/covered-calls.md) assessed overlaps inside selected exchanges. This audit compares selection rules, with one direction per date and no new field encounters.

| Date | Targets marked focal | Clean-clock physical set | Pooled | Pooled with 2 s exclusion | Separate |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 54 | 54 | 14/48 (34 ambiguous) | 14/44 | 11/41 (30 ambiguous) |
| 2015-03-19 | 22 | 0 | — | — | — |
| 2015-03-31 | 40 | 25 | 12/24 (8 ambiguous) | 11/22 | 1/9 (5 ambiguous) |
| 2015-04-01 | 54 | 37 | 24/36 (6 ambiguous) | 23/35 | 17/29 (6 ambiguous) |
| Total | 170 | 116 | 50/108 (48 ambiguous) | 48/101 | 29/79 (41 ambiguous) |

The separate gate admitted no call excluded by the pooled gate. All **29 pooled-only** targets comprised 21 confirmed listings, seven ambiguous calls and one unlisted call. The eight targets outside both gates comprised four listings, three ambiguous calls and one unlisted call. Removing close witnesses from the pooled gate leaves 48 of 101. Thus two confirmed and five ambiguous calls lose this coverage classification directly under the centre exclusion. The rest of the difference involves use of receiver-wearer marks as coverage evidence. Fixing pooled membership and swapping the clock also gives 50/108, with identical dispositions. The two clocks admitted the same 116 physically eligible targets in this direction.

March 19 excluded eight targets that failed both the recorded sender attachment window and the clean clock, and another 14 that failed the receiver attachment or depth rule. The remaining physical exclusions were 15 on March 31 and 17 on April 1. All 170 sender-focal entries passed the fingerprint-input screen and no same-tag duplicate components affected them. The descriptive positive direction survives leaving out any date (+5.2 to +23.5 points) but removing 091 leaves only two eligible dates. Reversing the views separately gives +27.6 points with ambiguity bounds −36.7 to +60.0. This direction also remains inconclusive. The planned overlap stratification includes 8 confirmed of 14 determinate overlaps in either gate, with numerous uncertain credits reported separately. It is exploratory and is a different sample and definition from the parent overlap count.

## Post hoc source-credit breakdown

2026-12-24 · @SeiOkami with OpenAI Codex · [Review on #2304](https://github.com/DenisSergeevitch/whales2human/pull/2304#pullrequestreview-6490019505).

Retain the primary direction, original clean-clock eligibility, gates and matching tolerance. For each eligible target, inspect all receiver rows at the projected onset within ±1 s that pass the original click-gap fingerprint criterion. All 48 ambiguous targets under pooled coverage, including the 41 admitted by the separate gate, had exactly one candidate receiver row. In every case that row was credited to the receiver tag's own wearer. The other 10 pooled and nine separate targets had no candidate.

| Date | Pooled with any candidate | Separate with any candidate |
| --- | ---: | ---: |
| 2014-04-29 | 48/48 | 41/41 |
| 2015-03-31 | 20/24 | 6/9 |
| 2015-04-01 | 30/36 | 23/29 |
| **Total** | **98/108** | **70/79** |

Counting any candidate gives **+6.9 percentage points** pooled minus separate with equal date weights, compared with **+16.4** for confirmed listings. Most of the confirmed-rate gap goes away when the candidate rate disregards disputed credit. The 6.9-point figure describes catalogue candidates. Whether these candidates represent the sender's coda remains unresolved, so the planned confirmed-rate decision remains inconclusive.

To reproduce the aggregate, use the independent checker below, add `hit` and `ambiguity` within each gate and date, divide by that gate’s total, then average the date-wise differences. The independent source-credit recount uses the same clean per-target offset and checks matching receiver rows before applying the receiver Focal and uniqueness conditions inside `confirm`.

## Timing limit and replay

The four time shifts −10, −5, +5 and +10 s return **0/114, 1/116, 1/113 and 0/109** on the corresponding primary common sets, compared with **53/114, 54/116, 52/113 and 50/109** at the projected onsets. The constant lag is conditional on the annotation clock and the assumed pairing. For sw091a/b the fitted clean lags span 2000.197–2000.243 s. The coda and movement files share the axis that skips a portion represented in the click-time file. The S429C clock has an 11.23 s difference there, and the previously studied 091a/b timing cannot establish the direct path or separate nearly coincident sources. We kept the planned S19A/S06 axes, without applying the S429C correction. [Clock evidence](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off) · [Related movement study #1546](https://github.com/DenisSergeevitch/whales2human/pull/1546) · [Two-way source ambiguity](../../theories/current/own-tag-reply.md#step-1-the-instrument)

Catalogue agreement is evidence of a listing on a second tag. The source labels are insufficient for an estimate of what the wearer heard or whether it responded. The strongest next observation is independently synchronized continuous audio for the same intervals, with blinded source assignments and separately documented annotation coverage.

From the repository root, use Python 3.11 and SciPy 1.16.2 as run here. Supply the pinned [S19A CSV](../../SOURCES.md#s19a-retagged-deployment) and eight [S06 v2 MAT files](../../SOURCES.md#s06-depth-and-posture) listed by pair in the plan and verified against the linked manifest.

```sh
python -I experiments/listing-disjoint/score.py <S19A.csv> <S06-dir>
python -I experiments/listing-disjoint/check.py <S19A.csv> <S06-dir>
```

The scorer prints date counts, exclusions, shifts and both directional decisions. The checker uses the same checksum-verified reader and independently rebuilds the candidate clock modes, eligibility and listing decisions row by row. Both return an equal-date primary difference of 0.164240880915. The scorer optionally writes full call locators with `--private-details` for local review.

Assayag, Gero, Paradise and Diamant (2026) released S19A using DSWP field observations. The data-specific terms are unclear. S06 v2 is credited to Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen (2024), CC BY 4.0. Links, original analysis and aggregate results are provided.
