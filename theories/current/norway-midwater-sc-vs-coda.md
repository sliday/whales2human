# T-2960 follow-up · Slow clicks (`SC`), not codas (`CODA`), reverse sign between shallow and mid-water transit (`S2648R` + `S429C`)

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-midwater-sc-vs-coda`
**Parent:** [T-2960 · Ascent vs. descent transit click-pause asymmetry](s429c-ascent-descent-pause-asymmetry.md) (`#2960`) · **Sibling branch:** [`research/transit-pause-buzz-decomp`](https://github.com/sliday/whales2human/tree/research/transit-pause-buzz-decomp) (`d0ea43e86`) · **Related:** [S378O](../../SOURCES.md#s378o-male-slow-clicks), [T-2619](slow-click-answers.md)
**Stage:** Stage 3 (within-whale vocal-timing asymmetry across depth bands; zero listener claim)
**Verdict:** **`SC_MIDWATER_ASCENT`** — in mid-water transit (`200..0.75 z_max`, `36` aligned Norwegian male tags, `28` dates, `264` dives), **slow clicks (`SC`) carry 100% of the ascent excess** (`sc_gap = +3.16 pp`, `p = 0.0006`; `sc_rate = +12.51 marks/hr`, `p = 0.0018`), while **codas (`CODA`) sit at zero** (`coda_gap = −0.01 pp`, `p = 0.7435`; `coda_rate = +0.12/hr`). In **shallow water (`< 200 m`)**, `SC` reverses sign (`sc_gap = −4.92 pp`, `11+/23−`, `p = 0.0125`), explaining why the full-transit (`0..0.75 z_max`) `SC` contrast cancelled to zero (`−0.49 pp`, `p = 0.6091`).

## Plain-language summary

Our sibling branch [`research/transit-pause-buzz-decomp`](https://github.com/sliday/whales2human/tree/research/transit-pause-buzz-decomp) noticed an unexpected flip: combined `SC_CODA` pause-gap overlap was `−0.45 pp` (`p = 0.6299`) across all transit depths (`0..0.75 z_max`), yet jumped to **`+3.14 pp` (`p = 0.0018`)** inside mid-water (`200..0.75 z_max`).

Here we separate **slow clicks (`SC`)** from **codas (`CODA`)** across the same `38` clock-aligned Norwegian male tags (`S429C` + `S2648R`; excluding duplicate `sw19_243a` and clock-shifted `sw05_199a`), measuring both **pause-gap fraction** and **direct exposure-normalized mark onset rate (`marks/hour`)** inside valid consecutive-click spans:

- **Mid-water (`200..0.75 z_max`, `36` tags, `264` dives):** `SC` is higher on **ascent** (`+3.16 pp`, `p = 0.0006`; **`+12.51 marks/hr`**, `p = 0.0018`; date-clustered `+3.82 pp`, `p = 0.0012`). `CODA` is zero (`−0.01 pp`, `p = 0.7435`).
- **Shallow (`< 200 m`, `38` tags, `214` dives):** `SC` reverses to **descent** (`−4.92 pp`, `11+/23−`, `p = 0.0125`; date-clustered `−4.00 pp`, `p = 0.0396`; rate `−5.09/hr`, `p = 0.3602`).
- **Full transit (`0..0.75 z_max`, `38` tags, `286` dives):** opposite signs cancel (`sc_gap = −0.49 pp`, `p = 0.6091`).

## 1. Depth-band comparison and guards

| Cohort / Guard | Tags (Dates) | Dives | `sc_gap` (`pos/neg/nz`, `p`, CI) | `coda_gap` (`pos/neg/nz`, `p`) | `sc_rate` marks/hr (`p`) | `coda_rate` (`p`) |
| --- | ---: | ---: | --- | --- | ---: | ---: |
| **`MID` (`200..0.75 z_max`, primary)** | **36 (28)** | **264** | **`+0.0316`** (`16/8/24`, `0.0006`, `[+0.0099, +0.0617]`) | `−0.0001` (`2/2/4`, `0.7435`) | **`+12.51`** (`0.0018`) | `+0.12` (`0.7470`) |
| `MID` date-clustered (`swYY_DDD`) | 28 dates | 264 | `+0.0382` (`14/5/19`, `0.0012`, `[+0.0122, +0.0780]`) | `−0.0001` (`2/2/4`, `0.7463`) | `+14.27` (`0.0016`) | `+0.07` (`0.7410`) |
| **`SHALLOW` (`< 200 m`)** | **38 (30)** | **214** | **`−0.0492`** (`11/23/34`, `0.0125`, `[−0.0841, −0.0116]`) | `−0.0015` (`7/3/10`, `0.6755`) | `−5.09` (`0.3602`) | `+0.37` (`0.5200`) |
| `FULL` (`0..0.75 z_max`) | 38 (30) | 286 | `−0.0049` (`14/22/36`, `0.6091`, `[−0.0237, +0.0129]`) | `−0.0017` (`9/5/14`, `0.5893`) | `+4.50` (`0.1333`) | `+0.39` (`0.0286`) |
| `G1` `MID` pre-first-`SON` | 29 (24) | 125 | **`+0.0306`** (`9/10/19`, `0.0352`, `[+0.0041, +0.0709]`) | `+0.0033` (`1/1/2`, `1.0000`) | **`+17.32`** (`0.0111`) | `+2.73` (`1.0000`) |
| `G2` `MID` strict `tol = 0.0 s` | 36 (28) | 264 | `+0.0219` (`16/8/24`, `0.0010`, `[+0.0084, +0.0379]`) | `−0.0001` (`2/2/4`, `0.8727`) | `+12.51` (`0.0018`) | `+0.12` (`0.7470`) |
| `G3` `MID` excl. `sw19_241b` | 35 (28) | 255 | `+0.0324` (`15/8/23`, `0.0011`, `[+0.0108, +0.0627]`) | `−0.0001` (`2/2/4`, `0.7546`) | `+12.78` (`0.0015`) | `+0.13` (`0.7533`) |
| `G4` `MID` excl. `sw09_141a` | 35 (27) | 260 | `+0.0292` (`15/8/23`, `0.0025`, `[+0.0087, +0.0598]`) | `−0.0001` (`2/2/4`, `0.7517`) | `+10.68` (`0.0026`) | `+0.13` (`0.7522`) |

### Secondary metrics and honest caveats

- **Mutually exclusive `MID` split:** `sc_only = +0.0315` (`p = 0.0012`), `coda_only = −0.0001` (`p = 1.0000`), `both_gap = +0.0000`.
- **Direct covered-time fraction (`sc_occ`):** `MID +0.0053` (`6+/2− / 8 nz`, `p = 0.0662`, CI `[+0.0004, +0.0127]`) — lower power because `2,394 / 3,197` `SC` rows are point marks (`dur = 0`).
- **Pre-sonar sign count (`G1`):** `sc_gap` is `9+ / 10−` (`nz = 19/29`), yet `mean = +0.0306` (`p = 0.0352`, `p_nz = 0.0334`) and `sc_rate = +17.32/hr` (`p = 0.0111`, `p_nz = 0.0101`), so the magnitude of positive tags exceeds the negative tags.
- **High-leverage tag:** `sw05_196a` contributes the largest `MID` contrast (`sc_gap = +0.4635`, `sc_rate = +134.64/hr`, `4` dives), though dropping `sw09_141a` (`G4`) keeps `+0.0292` (`p = 0.0025`) and dropping `sw19_241b` (`G3`) keeps `+0.0324` (`p = 0.0011`).
- **Minor `FULL` `CODA` rate lead:** `coda_rate = +0.39/hr` (`10+/4−`, `p = 0.0286`; date-clustered `+0.44/hr`, `p = 0.0254`) across `FULL` (`0..0.75 z_max`), while `coda_gap` is null (`−0.0017`, `p = 0.5893`).

## 2. Verification

- **Unit tests** ([`test_score.py`](../../experiments/norway-midwater-sc-vs-coda/test_score.py)): `3/3 OK` (interval merge/coverage, `SC`-only vs `CODA`-only and `BUZZ` exclusion, double boundary-crossing excludes excursion onsets).
- **Independent pure-Python stdlib checker** ([`check.py`](../../experiments/norway-midwater-sc-vs-coda/check.py), zero imports from `score.py`, `numpy`, or `scipy`): verified `MID` and `SHALLOW` `n_tags`, `n_dives`, `sc_gap`, `coda_gap`, `sc_rate`, and `coda_rate` to **`max abs diff = 4.147e-13`**.

## Limits and next decisive test

- **Limits:** Stage 3 within-whale vocal-timing asymmetry only (zero listener claim, zero discovery or progress-bar change). Reuses Norwegian tags (`S429C`/`S2648R`), mostly males. Does not rule out ambient/non-focal `SC` marks outside `sw19_241b` (most `SC` rows lack `"TAGGED WHALE"` confirmation, per `issue #1062` comment `#80`).
- **Next decisive test:** Check whether `SC` onsets in `MID` ascent align with **specific depth/buoyancy thresholds or passive gliding** (combining `S2648R` `SC` times with high-rate Norwegian IMU tags), and test whether this shallow-descent vs. mid-water-ascent `SC` reversal replicates on an independent male population (e.g., Kaikōura or Mediterranean).

## Sources and replay

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (`clall.txt`, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`) — Marques et al. 2024.
- [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) (`Pipeline/experiment_clean.RData` v1, CC BY 4.0, SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`, primitive XDR vectors only) — Burslem, Miller & Isojunno (OSF `g698z`).

```sh
python3 -IB experiments/norway-midwater-sc-vs-coda/test_score.py -v
python3 -IB experiments/norway-midwater-sc-vs-coda/score.py /path/to/clall.txt /path/to/experiment_clean.RData
python3 -IB experiments/norway-midwater-sc-vs-coda/check.py /path/to/clall.txt /path/to/experiment_clean.RData
```

Frozen plan: [`experiments/norway-midwater-sc-vs-coda/plan.md`](../../experiments/norway-midwater-sc-vs-coda/plan.md) (`69f2ee956`).
