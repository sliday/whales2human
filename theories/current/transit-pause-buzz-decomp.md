# T-2960 follow-up · Ascent transit click pauses are `98.9%` pure acoustic silence (`S2648R` + `sw17_196a`)

**Date:** 2026-12-25 · **Owner:** `@sliday` with Gemini · **Branch:** `research/transit-pause-buzz-decomp`
**Parent:** [T-2960 · Ascent vs. descent transit click-pause asymmetry](s429c-ascent-descent-pause-asymmetry.md) (`#2960`) · **Stage:** Stage 3 (within-dive transit acoustic mechanism test; zero listener claim)
**Verdict:** **`TRUE_SILENT_GLIDES`** — **`98.9%`** of the ascent transit click-pause excess across `38` aligned Norwegian male tags (`30` dates, `286` dives) is **pure acoustic silence**, not omitted feeding buzzes, not slow clicks/codas, and not `S429C` click-detector omissions. Confirmed pre-first-sonar (`96.1%`), at `> 5.0 s` (`99.1%`), mid-water `200..0.75 z_max` (`85.8%`), strict `tol = 0.0 s` (`99.8%`), and on the out-of-archive Azores tag `sw17_196a` (`96.8%` non-buzz).

## Plain-language summary

[T-2960](s429c-ascent-descent-pause-asymmetry.md) found that ascending sperm whales spend more of their transit time in click pauses (`> 2.50 s`) than descending whales, and asked whether those pauses come from **true silent ascents** or from **feeding buzzes** (or missed clicks) hidden from the regular-click list.

We paired the `S429C` regular-click lists with the independent human acoustic audit **`S2648R`** (Burslem, Miller & Isojunno, OSF `g698z`, CC BY 4.0) across **`38` clock-aligned Norwegian male tags** (`286` qualifying dives, after blinded exclusion of duplicate `sw19_243a` per `T-2964` and clock-shifted `sw05_199a`). Every pause gap `> 2.50 s` was sorted into **one** mutually exclusive bucket: `BUZZ`, `SC_CODA` (slow click or coda), `RC_OMISSION` (`≥50%` covered by human-marked regular clicks), or `PURE_SILENT`.

- **Total ascent − descent pause excess:** `+18.12 pp` (`44.16%` vs `26.03%`, `31/38` tags pos, `p = 0.0001`).
- **`PURE_SILENT`:** **`+17.93 pp`** (**`98.9%`** of total; `35.64%` vs `17.71%`, `30/38` tags pos, `p = 0.0001`).
- **`BUZZ`:** `+0.90 pp` (`5.0%` of total; `3.71%` vs `2.82%`, `18/38` pos, `p = 0.0399`).
- **`SC_CODA`:** `−0.45 pp` (`4.65%` vs `5.11%`, `15/38` pos, `p = 0.6299`).
- **`RC_OMISSION`:** `−0.25 pp` (`0.15%` vs `0.40%`, `14/38` pos, `p = 0.0243` — slightly *more* omissions on descent, opposite sign).
- **Out-of-archive Azores `sw17_196a` (`S744A`, CC0 1.0, `20` dives, no vote):** `+33.18 pp` total (`49.89%` vs `16.71%`), **`+32.14 pp` non-buzz (`96.8%`)** vs `+1.05 pp` buzz (`3.2%`).

## 1. Primary 4-way additive decomposition and guards

Every dive obeys the exact identity `d_total = d_buzz + d_sc_coda + d_rc_omit + d_pure_silent`.

| Cohort / Guard | Tags (Dates) | Dives | `d_total` (`p`) | `d_buzz` (`p`) | `d_sc_coda` (`p`) | `d_rc_omit` (`p`) | `d_pure_silent` (`p`) | Pure share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Primary (`> 2.50 s`, `tol = 1.0 s`)** | **38 (30)** | **286** | **`+0.1812` (`0.0001`)** | `+0.0090` (`0.0399`) | `−0.0045` (`0.6299`) | `−0.0025` (`0.0243`) | **`+0.1793` (`0.0001`)** | **`98.9%`** |
| `G1` Pre-first-`SON` dives only | 33 (28) | 138 | `+0.1592` (`0.0002`) | `+0.0150` (`0.1163`) | `−0.0064` (`0.7050`) | `−0.0024` (`0.0037`) | **`+0.1530` (`0.0003`)** | **`96.1%`** |
| `G2` Longer pauses `> 5.00 s` | 38 (30) | 286 | `+0.1711` (`0.0001`) | `+0.0101` (`0.0164`) | `−0.0067` (`0.4667`) | `−0.0018` (`0.0514`) | **`+0.1696` (`0.0001`)** | **`99.1%`** |
| `G3` Mid-water `200..0.75 z_max` | 36 (28) | 264 | `+0.1920` (`0.0001`) | `+0.0039` (`0.4292`) | **`+0.0314` (`0.0018`)** | `−0.0080` (`0.0256`) | **`+0.1648` (`0.0001`)** | **`85.8%`** |
| `G4` Strict overlap `tol = 0.0 s` | 38 (30) | 286 | `+0.1812` (`0.0001`) | `+0.0068` (`0.0602`) | `−0.0040` (`0.6587`) | `−0.0025` (`0.0321`) | **`+0.1809` (`0.0001`)** | **`99.8%`** |
| *Diag:* `SON`-exposed tags (`n_son > 0`) | 28 (23) | 224 | `+0.2080` (`0.0001`) | `+0.0052` (`0.2735`) | `−0.0021` (`0.8094`) | `−0.0017` (`0.1993`) | `+0.2067` (`0.0001`) | `99.4%` |
| *Diag:* Unexposed tags (`n_son = 0`) | 10 (9) | 62 | `+0.1062` (`0.1387`) | `+0.0195` (`0.0410`) | `−0.0112` (`0.7383`) | `−0.0047` (`0.0156`) | `+0.1026` (`0.2070`) | `96.6%` |
| *`G5`:* Azores `sw17_196a` (`S744A`) | 1 (1) | 20 | `+0.3318` (no vote) | `+0.0105` | — | — | `+0.3214` (non-buzz) | **`96.8%`** |

### Key nuances from the guards

- **Date-clustered sensitivity:** primary `d_total = +0.1654` (`24/30`, `p = 0.0001`, CI `[+0.1006, +0.2290]`), `d_pure_silent = +0.1597` (`23/30`, `p = 0.0001`, CI `[+0.0985, +0.2240]`). Pre-first-`SON` `G1` date-clustered: `d_pure_silent = +0.1225` (`19/28`, `p = 0.0016`, CI `[+0.0518, +0.1926]`).
- **Buzz-gap-removed denominator check (`no_buzz_adj`):** primary `+0.1782` (`31/38`, `p = 0.0001`), `G1` `+0.1521` (`24/33`, `p = 0.0003`), `G2` `+0.1662`, `G3` `+0.1942`, `G4` `+0.1778`, `sw17_196a` `+0.3279`.
- **Mid-water `SC_CODA` bonus finding (`G3`):** restricting to `200..0.75 z_max` removes shallow slow clicks/codas near the dive start and reveals a small positive `SC_CODA` excess on mid-water ascent (`+3.14 pp`, `16/36` pos, `p = 0.0018`, CI `[+0.0102, +0.0625]`), though `PURE_SILENT` still carries `85.8%` (`+16.48 pp`, `p = 0.0001`).
- **Sonar-exposure nuance:** tags with `n_son > 0` show a larger pure-silent excess (`+20.67 pp`, `24/28`, `p = 0.0001`) than the `10` unexposed tags (`+10.26 pp`, `6/10`, `p = 0.2070`, CI `[−0.0166, +0.2612]`). Pre-first-`SON` dives (`G1`, `33` tags, `138` dives) remain strongly positive (`+15.30 pp`, `p = 0.0003`), and the `2019` tags (`sw19_*`) run especially high (`d_pure = +0.1000` to `+0.7317`). The unexposed-tag subset alone is underpowered, so tag-level baseline differences between the `2005–2016` and `2019` Norwegian deployments remain a partial caveat.

## 2. Verification

- **Unit tests** ([`test_score.py`](../../experiments/transit-pause-buzz-decomp/test_score.py)): `4/4 OK` (interval merge/coverage, double boundary-crossing zero-pause test, planted pure-buzz ascent, planted pure-silent/`RC`-omission ascent + exact additive identity).
- **Independent pure-Python stdlib checker** ([`check.py`](../../experiments/transit-pause-buzz-decomp/check.py), zero imports from `score.py`, `numpy`, or `scipy`): verified `PRIMARY` (`38` tags, `286` dives) and `G1_PRE_SON` (`33` tags, `138` dives) counts and all 4-way means to **`max abs diff = 5.551e-17`**.
- **Blinded exclusions:** `sw19_243a` (known duplicate of `sw19_241a` per `T-2964`) and `sw05_199a` (`RC`-start clock shift `+19,436.768 s`, `19.5% <= 1.0 s`), frozen in [`plan.md`](../../experiments/transit-pause-buzz-decomp/plan.md) (`70e3497c2`) before any outcome was scored.

## Limits and next decisive test

- **Limits:** Stage 3 within-whale acoustic mechanism only (zero listener claim, zero discovery/progress-bar change). Reuses Norwegian tags (`S429C`/`S2648R`) and one Azores whale (`sw17_196a`). `S2648R` annotations have human-audit thresholds and do not include continuous waveform SNR, so faint unmarked clicks could still occur inside `PURE_SILENT` intervals. All-tag `n_son == 0` alone is underpowered (`10` tags).
- **Next decisive test:** Pair unexposed multi-region tags (e.g., Dominica `S06` + `S590Z` buzzes, Mediterranean, Kaikōura) with accelerometer/fluke-stroke energy to test whether **`PURE_SILENT` ascent pauses coincide with passive buoyancy-driven gliding (low ODBA / zero fluke strokes)** and explain regional differences in `T-2960` (e.g. Dominica `−0.0034` vs Norway `+0.1131` / Azores `+0.0984`).

## Sources and replay

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (`clall.txt`, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`) — Marques et al. 2024.
- [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) (`Pipeline/experiment_clean.RData` v1, CC BY 4.0, SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`) — Burslem, Miller & Isojunno (OSF `g698z`), read via primitive XDR vectors only.
- [S744A](../../SOURCES.md#s744a-azores-click-trains) (`sw17_196a_data.mat`, CC0 1.0, SHA-256 `8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004`) — Tønnesen, Oliveira, Johnson & Madsen 2020.

```sh
python3 -IB experiments/transit-pause-buzz-decomp/test_score.py -v
python3 -IB experiments/transit-pause-buzz-decomp/score.py /path/to/clall.txt /path/to/experiment_clean.RData /path/to/sw17_196a
python3 -IB experiments/transit-pause-buzz-decomp/check.py /path/to/clall.txt /path/to/experiment_clean.RData
```

Frozen plan: [`experiments/transit-pause-buzz-decomp/plan.md`](../../experiments/transit-pause-buzz-decomp/plan.md) (`70e3497c2`).
