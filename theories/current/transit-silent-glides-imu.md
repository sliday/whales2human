# T-2960 follow-up · Transit click pauses coincide with passive buoyancy-driven gliding (`S06` + `sw17_196a`)

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/transit-silent-glides-imu`
**Parent:** [T-2960 · Ascent vs. descent transit click-pause asymmetry](s429c-ascent-descent-pause-asymmetry.md) (`#2960`) · **Sibling branch:** [`research/transit-pause-buzz-decomp`](https://github.com/sliday/whales2human/tree/research/transit-pause-buzz-decomp) (`d0ea43e86`) · **Background:** [T-1793](click-stroke.md)
**Stage:** Stage 3 (within-whale biomechanics / transit acoustic-motor coupling; zero listener claim)
**Verdict:** **`PASSIVE_SILENT_GLIDES`** — during `> 2.50 s` transit click pauses on unexposed Dominica tags (`S06` + `S429C`, `23` aligned tags, `13` dates, `222` legs), compass-free `ODBA` drops **`−20.9%`** (`delta_odba = −0.2339`, `18/23`, `p = 0.0001`) and fluke-stroke pitch oscillation drops **`−26.4%`** (`delta_dpitch = −0.3066`, `20/23`, `p = 0.0001`) relative to active clicking on the same transit leg. Survives 50 m depth-matching (`G1`: **`22/23` tags, `13/13` dates**), `> 5.00 s` trimmed pauses (`G2`), mid-water `200..0.75 z_max` (`G3`), and out-of-archive Azores `sw17_196a` (**`39/42` legs, `18/19` ascent legs negative, `dpitch = −0.4573`**).

## Plain-language summary

Our sibling branch [`research/transit-pause-buzz-decomp`](https://github.com/sliday/whales2human/tree/research/transit-pause-buzz-decomp) showed that **`98.9%`** of the ascent transit click-pause excess off Norway (`S2648R`) and **`96.8%`** on Azores `sw17_196a` is pure acoustic silence rather than omitted feeding buzzes, slow clicks/codas, or detector misses.

Here we test the motor-economy prediction directly using **strictly compass-free** body-motion signals (`Aw`, `pitch`, and depth `p` — avoiding `S06`'s known magnetometer sign errors on `106b/114b/119b`). Within each qualifying transit leg, we compare movement during `> 2.50 s` click pauses against active clicking (`<= 2.50 s`):

- **Dominica `S06` (`23` aligned tags, `13` dates, `222` legs):** whales move **less** during click pauses (`ODBA −20.9%`, `dpitch_rms −26.4%`, both `p = 0.0001`).
- **50 m depth-matching strengthens the effect:** `ODBA −23.9%` (`22/23` tags, `13/13` dates), `dpitch_rms −27.9%` (`22/23` tags, `13/13` dates).
- **Buoyancy-assisted gliding on ascent:** on **ascent-only** legs (`84` legs), stroking drops (`dpitch = −0.2248`, `p = 0.0045`; `odba = −0.1345`, `p = 0.0630`) while **vertical climb speed rises** (`+0.0708 m/s`, `p = 0.0007`, CI `[+0.0356, +0.1058]`).
- **Out-of-archive Azores `sw17_196a` (`S744A` + `S-AZORES-ECHO`, non-buzz pauses, `no vote`):** fluke-stroke pitch oscillation drops **`−36.7%`** (`−0.4573`, `39/42` legs negative) and **`−40.3%`** on ascent (`−0.5159`, `18/19` legs negative) while vertical speed rises **`+0.2317 m/s`** on ascent.

## 1. Results and guards

All contrasts are within-leg natural-log ratios (`delta_odba = ln(mean_pause / mean_active)`, `delta_dpitch = ln(rms_pause / rms_active)`) or linear speed difference (`delta_v`, m/s). `S06` uses `W = 51` (`5.1 s` at `10 Hz`); `sw17_196a` uses `W = 125` (`5.0 s` at `25 Hz`).

| Cohort / Guard | Tags (Dates) | Legs | `delta_odba` (`neg`, `p`, 95% CI) | `delta_dpitch` (`neg`, `p`, 95% CI) | `delta_v` m/s (`p`) |
| --- | ---: | ---: | --- | --- | ---: |
| **Primary `S06` (pooled `asc+desc`)** | **23 (13)** | **222** | **`−0.2339`** (`18/23`, `0.0001`, `[−0.3110, −0.1554]`) | **`−0.3066`** (`20/23`, `0.0001`, `[−0.3943, −0.2150]`) | `+0.0161` (`0.2068`) |
| `S06` date-clustered (`swYY_DDD`) | 13 dates | 222 | `−0.2792` (`12/13`, `0.0005`, `[−0.3681, −0.1980]`) | `−0.3497` (`13/13`, `0.0002`, `[−0.4409, −0.2652]`) | — |
| `S06` ascent only | 23 (13) | 84 | `−0.1345` (`16/23`, `0.0630`, `[−0.2643, −0.0130]`) | `−0.2248` (`17/23`, `0.0045`, `[−0.3592, −0.0848]`) | **`+0.0708`** (`0.0007`) |
| `S06` descent only | 23 (13) | 138 | **`−0.2991`** (`21/23`, `0.0001`, `[−0.3973, −0.2098]`) | **`−0.3481`** (`20/23`, `0.0001`, `[−0.4488, −0.2430]`) | `−0.0085` (`0.5900`) |
| `G1` 50 m depth-matched | 23 (13) | 227 | **`−0.2737`** (`22/23`, `0.0001`, `[−0.3496, −0.1988]`) | **`−0.3276`** (`22/23`, `0.0001`, `[−0.4063, −0.2486]`) | `+0.0244` (`0.0327`) |
| `G2` `> 5.00 s`, `1.0 s` trim | 23 (13) | 196 | `−0.1816` (`17/23`, `0.0026`, `[−0.2848, −0.0810]`) | `−0.2572` (`18/23`, `0.0003`, `[−0.3630, −0.1512]`) | `+0.0279` (`0.0629`) |
| `G3` mid-water `200..0.75 z_max` | 23 (13) | 222 | `−0.2429` (`18/23`, `0.0001`, `[−0.3218, −0.1618]`) | `−0.3107` (`20/23`, `0.0001`, `[−0.4008, −0.2162]`) | `+0.0126` (`0.3200`) |
| *`G5`:* Azores `sw17_196a` pooled | 1 (1) | 42 | — | **`−0.4573`** (`39/42` neg, no vote) | `+0.1547` |
| *`G5`:* Azores `sw17_196a` asc / desc | 1 (1) | 19 / 23 | — | **`−0.5159`** (`18/19`) / `−0.4088` (`21/23`) | `+0.2317` / `+0.0911` |
| *`G5`:* Azores `sw17_196a` `G1` 50 m | 1 (1) | 43 | — | **`−0.4074`** (`38/43` neg, no vote) | `+0.0568` |

### Notable nuance: `G4` cross-dive correlation

Across the `15` tags with `>= 4` qualifying dives, the cross-dive correlation between `d_pause = pf_asc - pf_desc` and `d_odba_leg = ln(mean(odba_asc) / mean(odba_desc))` is weakly **positive** (`mean r = +0.1501`, `median r = +0.1274`, `10/15` positive). Thus the gliding coupling is **moment-to-moment within a transit leg** (`22/23` tags, `13/13` dates when 50 m depth-matched), not a dive-level inverse relationship between total ascent silence and total ascent effort.

## 2. Blinded exclusions and verification

- **Blinded exclusions (`plan.md` `08d388be1`):** excluded `sw16_134a` (`fs = 12 Hz`, `corr = 0.1251`, `median |z - p| = 308.83 m`) and `sw15_078b` (`0` qualifying dives). For `sw17_196a`, blinded alignment verified `CLreg` is in **absolute tag seconds** (`(t - dive_start) * fs`, `min = 0.935 m`, `max = 3.056 m`; relative `t * fs` gave `486 m` error).
- **Unit tests** ([`test_score.py`](../../experiments/transit-silent-glides-imu/test_score.py)): `5/5 OK` (edge-clamped moving average vs naive loop, planted passive-glide pause, constant-stroking active pause, depth-matched `G1` removing a pure depth-gradient confound, double boundary-crossing zero false pauses).
- **Independent checker** ([`check.py`](../../experiments/transit-silent-glides-imu/check.py), zero imports from `score.py`): verified `S06` `PRIM`, `ASC`, `DESC`, `G1`, and `G5` `sw17_196a` `delta_dpitch` to `max abs diff < 1e-9` (12-decimal print match).

## Limits and next decisive test

- **Limits:** Stage 3 within-whale biomechanics only (zero listener claim, zero discovery or progress-bar change). Reuses Dominica `S06`/`S429C` tags (where `T-2960` had flat ascent-vs-descent *pause fraction* asymmetry at `−0.0034`) and one Azores whale (`sw17_196a`). `S06` lacks separate buzz/slow-click annotations, so `S06` pauses could include rare unannotated buzzes or codas; `sw17_196a` explicitly excludes buzzes and shows an even larger drop (`−0.4573`). Does not establish causation (whether gliding suppresses clicking, clicking accompanies active propulsion, or a shared behavioral state drives both).
- **Next decisive test:** Pair **tag-level `S06` `ODBA`/`pitch` pauses** directly with **`S19A`/`S590Z` buzz and coda times** on Dominica and with **high-rate Norwegian IMU tags** (`S2648R`) to test whether `PURE_SILENT` pauses show true zero-fluke-stroke gliding bouts and whether regional buoyancy differences explain Dominica (`−0.0034`) vs Azores (`+0.0984`) / Norway (`+0.1131`) in `T-2960`.

## Sources and replay

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (`clall.txt`, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`) — Marques et al. 2024.
- [S06](../../SOURCES.md#s06-depth-and-posture) (`prh*.mat` v2, CC BY 4.0) — Jacobs et al. 2024 (compass-free `Aw`, `pitch`, `p` only).
- [S744A](../../SOURCES.md#s744a-azores-click-trains) (`sw17_196a_data.mat`, CC0 1.0, `8cd541c1…`) and [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) (`sw17_196a_dive.mat`, CC0 1.0, `64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6`) — Tønnesen, Oliveira, Johnson & Madsen 2020.

```sh
python3 -IB experiments/transit-silent-glides-imu/test_score.py -v
python3 -IB experiments/transit-silent-glides-imu/score.py /path/to/clall.txt /path/to/S06 /path/to/sw17_196a
python3 -IB experiments/transit-silent-glides-imu/check.py /path/to/clall.txt /path/to/S06 /path/to/sw17_196a
```

Frozen plan: [`experiments/transit-silent-glides-imu/plan.md`](../../experiments/transit-silent-glides-imu/plan.md) (`08d388be1`).
