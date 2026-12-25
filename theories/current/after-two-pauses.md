# What happens after T-1767's announced vs. abrupt pauses?

**Both planned primary comparisons are undecided — announced pauses do not show a smaller post-pause click-pace jump or clearly slower vertical movement once pause duration is matched.**
**However, two secondary (no-vote) contrasts are strikingly consistent across 55 of 75–76 tags:** after an **announced** bottom-of-dive pause, the whale's **next click series is 12.02% shorter** (97.5% CI `−18.81%` to `−5.19%`) and its **immediate post-pause click pace is slightly slower** (`+0.0428` log units, `+0.0179` to `+0.0776`) than after an abrupt pause — the exact opposite of our "routine steady reset" expectation for `next_length`.

2026-12-25 · @sliday with Gemini · Follow-up to [T-1767](late-click.md) fourth plan · [Frozen plan](../../experiments/after-two-pauses/plan.md) ([`56e0469ae`](https://github.com/sliday/whales2human/commit/56e0469ae2cca4f81beb438207682cd94328d03d)) · [Replay](../../experiments/README.md#after-two-pauses)

## Closest studies and scope

[T-1767](late-click.md) ([`plan-4.md`](../../experiments/late-click/plan-4.md)) found that at the bottom of a dive (`>= 300 m` max depth, `>= 80%` max depth, prior 20 s vertical speed `< 0.5 m/s`), **announced** pauses (last gap 5–40% longer than the prior five-gap median) followed **longer series** (`+13.1%`), showed **less turning** (`−11.6%`) and were **shorter pauses** (`−14.7%`) than **abrupt** pauses (within ±2%). In [Azores two pauses](azores-two-pauses.md) (`research/azores-two-pauses`), `sw17_196a` alone was undecided (120 vs 14 bottom pauses) and not explained by prey echoes.

Here I reuse [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) `clall.txt` (7,559,858 rows, 150 tags, 17 `tag[:4]` year-prefix blocks) solely for **new post-pause outcomes** never scored in T-1767, plus [S1767C](../../SOURCES.md#s1767c-click-times-outside-s429c) / [S744A](../../SOURCES.md#s744a-azores-click-trains) `sw17_196a` as a separate out-of-archive single-whale check. This concerns one whale's own biosonar series; no caller/recipient assignment or listener claim is made.

## Primary comparison and controls (`S429C`, announced minus abrupt)

Across 7,549,433 unique clicks (10,425 duplicate `sss`), 7,491,223 gaps were `< 3 s` and 58,060 pauses reached `>= 3 s`. Exclusions left 9,747 bottom pauses: 48 with `e <= 6`, 26,646 with `< 21` usual gaps, 2,937 on dives `< 300 m`, 10,789 above 80% max depth and 7,893 with vertical speed `>= 0.5 m/s`. Ratio abstentions left **4,774 announced**, **1,288 abrupt** (within ±2%) and **2,032 wide abrupt** (5% early to 2% late) bottom pauses (matching T-1767's 4,771 / 1,288 / 76 tags).

| Measure (`announced − abrupt`) | Estimate | 97.5% block CI | LODO range | Tags (`− / +`) | Blocks | Pauses (`ann / abr`) | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`pace_jump`** (primary, log units) | −0.0003 | −0.0266 to +0.0124 | −0.0037 to +0.0059 | 34− / 41+ (75) | 12 | 3,579 / 1,150 | **undecided** |
| **`pause_vspeed`** (primary, %) | −8.08% | −16.86% to +4.64% | −9.88% to −4.85% | 47− / 29+ (76) | 12 | 3,703 / 1,197 | **undecided** |
| `pace_jump` (duration-matched ±20%) | +0.0055 | −0.0266 to +0.0232 | −0.0010 to +0.0123 | 29− / 40+ (69) | 12 | 1,009 / 1,009 | control |
| `pause_vspeed` (duration-matched ±20%) | −2.87% | −13.85% to +14.66% | −5.85% to +1.69% | 35− / 34+ (69) | 12 | 1,039 / 1,039 | control |
| `pace_jump` (10-clicks-earlier placebo) | +0.0209 | +0.0057 to +0.0317 | +0.0177 to +0.0243 | 28− / 66+ (94) | 14 | 1,705 / 2,211 | placebo |
| `pause_vspeed` (10-clicks-earlier placebo) | +17.93% | +12.67% to +25.83% | +16.42% to +19.83% | 33− / 63+ (96) | 14 | 1,777 / 2,334 | placebo |
| `pace_jump` (wide abrupt) | +0.0010 | −0.0244 to +0.0167 | −0.0042 to +0.0076 | 35− / 51+ (86) | 13 | 3,835 / 1,881 | sensitivity |
| `pause_vspeed` (wide abrupt) | −12.34% | −19.36% to −1.43% | −14.80% to −10.15% | 60− / 27+ (87) | 13 | 3,972 / 1,951 | sensitivity |

Matching pause duration within `±20%` collapses `pause_vspeed` from **`−8.08%` to `−2.87%`** (35−/34+ tags), indicating that most of the apparent vertical-speed gap between announced and abrupt pauses tracks pause duration itself. Notice also that the **10-clicks-earlier placebo** points strongly in the **opposite** direction (`+0.0209` for `pace_jump`, `+17.93%` for `pause_vspeed`, 63–66 of 94–96 tags positive): a late click earlier in the train marks a noisier or shifting bout, whereas a late click immediately before the pause does not.

All 10,000 block bootstrap draws were defined (`random.Random(1767)`). An independent second implementation ([`check.py`](../../experiments/after-two-pauses/check.py)) matched every count, point estimate and CI limit identically (`ann=4774`, `even=1288`, `wide=2032`, `pace_jump −0.0003`, `pause_vspeed −8.08%`, `pace_jump_wide +0.0010`, `pause_vspeed_wide −12.34%`).

## Secondary (no-vote) observations

| Measure (`announced − abrupt`) | Estimate | 97.5% block CI | LODO range | Tags (`− / +`) | Blocks | Pauses (`ann / abr`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `resume_21` (binary) | −0.0022 | −0.0298 to +0.0239 | −0.0130 to +0.0055 | 36− / 29+ (76) | 12 | 3,702 / 1,197 |
| **`next_length`** (%) | **−12.02%** | **−18.81% to −5.19%** | −13.05% to −8.08% | **55− / 21+ (76)** | 12 | 3,604 / 1,161 |
| **`signed_pace_shift`** (log units) | **+0.0428** | **+0.0179 to +0.0776** | +0.0352 to +0.0499 | **20− / 55+ (75)** | 12 | 3,579 / 1,150 |

These two secondary results were **not** primary votes — treat them as exploratory leads needing a fresh plan and independent whales:
- **`next_length` reversed our prediction.** Before the pause, T-1767 found announced pauses followed **+13.1% longer** series. **After** the pause, they are followed by **−12.02% shorter** series (consistent in 55 of 76 tags and every leave-one-block-out deletion). One simple explanation worth testing next is **regression to the mean or alternating bout lengths / air budget** — a very long series is more likely to be followed by a shorter one.
- **`signed_pace_shift` is positive (`+0.0428`, 55/75 tags).** Relative to the 5 gaps before the final click, whales resume slightly **slower** after an announced pause than after an abrupt pause.

## Out-of-archive single-whale check (`sw17_196a`)

On `sw17_196a` (21 dives, 120 announced vs 14 abrupt bottom pauses, dive-cluster 97.5% CI):
- **`pace_jump`:** `+0.0591` (`+0.0097` to `+0.1067`) — announced pauses actually had a *larger* pace jump.
- **`pause_vspeed`:** `−34.58%` (`−57.41%` to `+2.88%`) — wide single-whale CI includes zero.
- **`resume_21`:** `−0.0167` (`−0.0485` to `+0.0000`).

## Block breakdown and counterexamples (`S429C`)

| Year-prefix block | `pace_jump` (`tags`) | `pause_vspeed` (`tags`) |
| --- | ---: | ---: |
| `pm10` | +0.0023 (7) | −4.44% (7) |
| `sw01` | +0.0122 (3) | +12.14% (3) |
| `sw02` | −0.0175 (8) | −2.83% (8) |
| `sw03` | +0.0173 (9) | +3.53% (10) |
| `sw14` | +0.0268 (5) | +19.63% (5) |
| `sw15` | +0.0122 (16) | −19.28% (16) |
| `sw16` | −0.0077 (3) | −39.70% (3) |
| `sw17` | −0.2266 (2) | +19.82% (2) |
| `sw18` | +0.0305 (3) | +48.53% (3) |
| `sw19` | +0.0064 (9) | −17.60% (9) |
| `sw20` | −0.0037 (4) | −17.54% (4) |
| `sw21` | −0.0132 (6) | −22.59% (6) |

Counterexamples:
- Largest announced `pace_jump`: `sw19_163a`, `t = 36813.31 s`, `pj = 1.6571`, `ratio = 1.146`, `g_pause = 4.92 s`.
- Smallest abrupt `pace_jump`: `pm10_211b`, `t = 16520.67 s`, `pj = 0.0000`, `ratio = 1.000`, `g_pause = 10.80 s`.
- Fastest announced `pause_vspeed`: `sw17_186a`, `t = 54951.15 s`, `vspeed = 1.971 m/s`, `dz = −170.5 m`, `g_pause = 86.52 s`.
- Slowest abrupt `pause_vspeed`: `pm10_211b`, `t = 8391.21 s`, `vspeed = 0.000 m/s`, `dz = +0.0 m`, `g_pause = 6.28 s`.

## Limits and next step

- **Primaries undecided; reused tags.** `S429C` tags were already inspected for pre-pause length and pause duration in T-1767; only the post-pause outcomes are new here.
- **Pause-length and regression-to-the-mean rivals.** Matching pause duration removed most of the `pause_vspeed` difference (`−8.08%` → `−2.87%`). Testing whether `next_length` (`−12.02%`) survives **matching prior series length (`run[e-1]`)** is the immediate discriminating test.
- **No listener claim:** single-whale biosonar timing only.

**Next decisive test:** freeze a test asking whether `next_length` (`−12.02%`) and `signed_pace_shift` (`+0.0428`) hold after **matching prior series length and pause duration**, then confirm on tagged whales outside `S429C`.

## Credit

Click times and depths: Tiago A. Marques and collaborators with the original tagging teams ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)); Azores deployment: Pernille Tønnesen, Cláudia Oliveira, Mark Johnson and Peter Teglberg Madsen (2020), Zenodo `3981161`, CC0 ([S1767C](../../SOURCES.md#s1767c-click-times-outside-s429c), [S744A](../../SOURCES.md#s744a-azores-click-trains)). No source rows are included here.
