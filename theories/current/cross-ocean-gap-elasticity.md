# T-2631 · Cross-ocean leave-one-gap-out coda tempo elasticity (`S02`, `S782M`, `S01`, `S03`, `S19A`)

**Verdict: `UNIFORM_OR_NULL` (undecided; frozen rule ambiguous — architecture dependence kept as an exploratory lead, best supported in `S02`)** · Stage 2 exploratory coda-structure study; zero listener claim · [Frozen plan](../../experiments/cross-ocean-gap-elasticity/plan.md) (`40599c90d`, committed and pushed before scoring) · [PR #2631](https://github.com/DenisSergeevitch/whales2human/pull/2631)

## Question and deviations from `plan.md`

Following [T-2459](../failed/tempo-rhythm-invariance.md), [T-2462](s03-tempo-rhythm-transfer.md), and [T-2578](https://github.com/DenisSergeevitch/whales2human/pull/2578), we remove the mechanical self-inclusion confound of `rho(tempo, SD(ln ICI))` by measuring **leave-one-gap-out tempo elasticity** `beta_j = slope(ln ICI_j ~ mean_{k != j}(ln ICI_k))` inside each `(date, group_key, coda_type)` cell (`n >= 10`, `nClicks >= 5`, `*NOISE*` excluded) across four global catalogues (`S02`, `S782M`, `S01`, `S03`) plus cross-tag deduplicated single-wearer `S19A` (overlapping `S01` 2014–2016). Under independent gap columns, `E[beta_j] = 0`; under uniform proportional scaling, `beta_first = beta_interior = beta_last = 1.0`.

- **Deviations / corrections vs. `plan.md`:**
  1. **`S03` SHA-256 and grouping:** `plan.md` contained a typo for the `S03` SHA-256 (`90754a83...`); `score.py`, `check.py`, and this report use the actual pinned `s03_galapagos_2023.csv` digest matching `SOURCES.md` (`7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`). Because `s03_galapagos_2023.csv` has no `CodaType` or `Clan` column, `S03` cells use `(date, date, f"n{nClicks}")`.
  2. **Even/uneven class rule:** `median SD(ln ICI) < 0.25` vs `>= 0.25` uses sample SD (`ddof = 1`), fixed once from all eligible codas per catalogue and held unchanged under `min_ICI > 0.050 s`.
  3. **Verdict clause reading (`plan.md` Section 4):** All four ocean P1 point estimates (`diff_last`) are negative (`−0.206`, `−0.463`, `−0.178`, `−0.032`), so only `2/4` (`S02`, `S01`) pass `UNIVERSAL_STIFF_ENDING` (`>= 3/4` required). In `plan.md` line 49, the condition *"without a single universal sign across all catalogues"* follows both alternatives of `ARCHITECTURE_DEPENDENT` and can cover both. Under that literal reading (now implemented in `score.py`), all four P1 signs being negative forces **`UNIFORM_OR_NULL`** (undecided; the frozen rule is ambiguous). Furthermore, the unfiltered `S782M` even-vs-uneven contrast (`−0.948`, `p = .0025`, only `3` even dates) weakens to `−0.807` (`p = .0552`, `4u/3e` dates) under `min_ICI > 0.050 s`, leaving `S02` (`−0.448`, `p = .0001` unpaired / `−0.580`, `p = .0361` on 19 shared dates under `>0.05 s`) as the stronger exploratory lead for architecture dependence.

## Result

Every catalogue shows strong real cross-gap tempo coordination (`beta_interior = +0.322` to `+0.834` vs `~0.000` under the 500-iteration gap-position shuffle null, `p_shuf = .002` in `S02`, `S782M`, `S01`, `S19A`, and `.014` in `S03`). Across the four ocean catalogues, `S02` Pacific (`−0.206`, `p = .0003`; `>0.05 s`: `−0.266`, `p = .0001`) and `S01` Caribbean (`−0.178`, `p = .0040`; `>0.05 s`: `−0.180`, `p = .0034`) pass both the primary `|diff_last| >= 0.15, p <= 0.0125` gate and the `min_ICI > 0.050 s` guard (`S19A`, overlapping `S01`, gives `−0.373`, `p = .0146`). `S782M` is strongly negative unfiltered (`−0.463`, `p = .0054`; uneven `−0.622`, `p = .0010`) but drops to `−0.125` (`p = .5938`) on the 6 dates remaining after `min_ICI > 0.050 s`; `S03` (11 dates, `142` codas) is null unfiltered (`−0.032`, `p = .9482`) and `−0.578` (`p = .0391`) on 8 dates after `min_ICI > 0.050 s`.

| Cohort | Subset | Cells (Dates, Codas) | `beta_first` | `beta_interior` | `beta_last` | **P1 `diff_last`** `[95% CI]` | `p` (`p_shuf`) | **P2 `diff_first`** (`p`) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **S02 Pacific** | **All** | 326 (113, 10,062) | `+0.739` | `+0.770` | `+0.564` | **`−0.206`** `[−0.310, −0.096]` | **.0003** (`.002`) | `−0.032` (`.5554`) |
| **S02 Pacific** | Even | 182 (73, 6,874) | `+0.724` | `+0.844` | `+0.748` | `−0.096` `[−0.228, +0.036]` | `.1616` | `−0.120` (`.0205`) |
| **S02 Pacific** | Uneven | 144 (64, 3,188) | `+0.678` | `+0.664` | `+0.322` | **`−0.342`** `[−0.529, −0.157]` | **.0002** | `+0.014` (`.8772`) |
| **S782M Med.** | **All** | 20 (12, 328) | `+0.673` | `+0.834` | `+0.371` | **`−0.463`** `[−0.687, −0.214]` | **.0054** (`.010`) | `−0.161` (`.1953`) |
| **S782M Med.** | Even | 5 (3, 87) | `+0.507` | `+0.415` | `+0.741` | `+0.326` `[+0.195, +0.431]` | `.2500` | `+0.092` (`1.000`) |
| **S782M Med.** | Uneven | 15 (11, 241) | `+0.684` | `+0.952` | `+0.330` | **`−0.622`** `[−0.756, −0.475]` | **.0010** | `−0.268` (`.0127`) |
| **S01 Caribbean** | **All** | 130 (75, 6,026) | `+0.575` | `+0.450` | `+0.272` | **`−0.178`** `[−0.298, −0.061]` | **.0040** (`.002`) | `+0.125` (`.0578`) |
| **S01 Caribbean** | Even | 72 (53, 2,351) | `+0.176` | `+0.245` | `+0.044` | `−0.201` `[−0.358, −0.045]` | `.0222` | `−0.068` (`.3950`) |
| **S01 Caribbean** | Uneven | 58 (50, 3,675) | `+1.092` | `+0.752` | `+0.634` | `−0.117` `[−0.261, +0.016]` | `.1106` | **`+0.340`** (**.0001**) |
| **S03 Galápagos** | **All** | 11 (11, 142) | `−0.431` | `+0.322` | `+0.290` | `−0.032` `[−0.726, +0.785]` | `.9482` (`.860`) | `−0.753` (`.1826`) |
| **S19A wearers** *(overlaps S01)* | **All** | 27 (13, 1,068) | `+0.735` | `+0.626` | `+0.252` | **`−0.373`** `[−0.633, −0.133]` | `.0146` (`.002`) | `+0.110` (`.4788`) |
| **S19A wearers** *(overlaps S01)* | Uneven | 16 (10, 809) | `+1.092` | `+0.876` | `+0.504` | `−0.372` `[−0.650, −0.124]` | `.0215` | `+0.216` (`.3652`) |

### Per-gap elasticity in `1+1+3` codas (long initial gaps vs. short closing gaps)

Averaging gaps 2 and 3 into `beta_interior` masked the true `1+1+3` structure. Scoring each of the 4 gaps separately shows that **both long initial gaps (gaps 1 and 2)** scale strongly with tempo, whereas both short closing gaps (gaps 3 and 4) are stiffer — the contrast is between **gaps 2 and 3**, not specific to gap 1:

| Catalogue (`1+1+3` cells, dates) | `beta_1` | `beta_2` | `beta_3` | `beta_4` | `beta_1 - beta_2` (`p`) | `beta_2 - beta_3` (`p`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `S01` (`51` cells, `48` dates) | `+1.153` | `+1.066` | `+0.531` | `+0.709` | `+0.087` (`.1704`) | **`+0.535`** (**.0001**) |
| `S19A` *(overlaps `S01`)* (`14` cells, `10` dates) | `+1.117` | `+1.131` | `+0.590` | `+0.520` | `−0.015` (`.9238`) | `+0.541` (`.0547`) |

### Even vs. uneven `diff_last` contrast, `min_ICI > 0.050 s` guard, and `S01` excl. `1+1+3`

| Catalogue | Unpaired `uneven − even` (`p`, dates) | Paired `uneven − even` (`p`, dates) | **Guarded (`>0.05 s`) unpaired (`p`, dates)** | **Guarded (`>0.05 s`) paired (`p`, dates)** | `>0.05 s` all `diff_last` (`p`, cells/dates) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `S02` Pacific | `−0.246` (`.0306`, `64u/73e`) | `−0.308` (`.2031`, `24d`) | **`−0.448`** (**.0001**, `46u/73e`) | `−0.580` (`.0361`, `19d`) | **`−0.266`** (**.0001**, `277c/100d`) |
| `S782M` Med. | `−0.948` (`.0025`, `11u/3e`) | `−0.757` (`.5000`, `2d`) | `−0.807` (`.0552`, `4u/3e`) | `−0.585` (`1.000`, `1d`) | `−0.125` (`.5938`, `9c/6d`) |
| `S01` Caribbean | `+0.084` (`.4642`, `50u/53e`) | `+0.185` (`.1322`, `28d`) | `+0.072` (`.5343`, `50u/53e`) | `+0.168` (`.1774`, `28d`) | **`−0.180`** (**.0034**, `125c/75d`) |
| `S03` Galápagos | — (`0` even dates) | — | — | — | `−0.578` (`.0391`, `8c/8d`) |
| `S19A` *(overlaps S01)* | `−0.216` (`.3932`, `10u/9e`) | `−0.253` (`.3750`, `6d`) | `−0.232` (`.3570`, `10u/9e`) | `−0.272` (`.2500`, `6d`) | `−0.341` (`.0261`, `26c/13d`) |

- `S01` uneven excluding `1+1+3`: unfiltered `diff_last = −0.297` (`p = .5469`, `7c/7d`); `min_ICI > 0.050 s`: `−0.395` (`p = .5625`, `5c/5d`).

## Possible explanation and limits

1. **Possible explanation for the cross-ocean sign flip in `T-2459` / `T-2578` (untested):** In Caribbean `S01` `1+1+3` codas, the two long initial gaps (`beta_1 = 1.15`, `beta_2 = 1.07`) scale more elastically than the two short closing gaps (`beta_3 = 0.53`, `beta_4 = 0.71`), with the same per-gap pattern in overlapping `S19A` (`1.12, 1.13, 0.59, 0.52`, where uneven P2 is `+0.216`, `p = .365`, not an independent replication). Because stretching the already-long gaps faster than the short gaps widens `SD(ln ICI)` at slower tempos, this long-gap-vs-short-gap elasticity difference is a plausible (not yet directly tested) explanation for why `S01`/`S19A` uneven showed positive `rho(tempo, SD(ln ICI))` in `T-2459`/`T-2578`.
2. **Limits and next evidence:** `S02`, `S782M`, `S01`, and `S03` pool unidentified callers within dates, `S03` has only 11 dates (`142` codas) and no coda-type labels, and `S19A` overlaps `S01`. Testing per-gap elasticity on single localized callers outside Dominica (`>= 10` dates) with independent type labels is the next decisive step.

## Verification

- `experiments/cross-ocean-gap-elasticity/score.py --self-test`: passed (independent gaps `beta_int = +0.141`; planted stiff ending `beta_int = +1.264`, `beta_last = +0.152`, `diff_last = −1.113`, `p = 0.00006`).
- `experiments/cross-ocean-gap-elasticity/check.py` (independent pure-Python stdlib implementation, zero NumPy/pandas/SciPy, zero shared code): `INDEPENDENT_CHECK PASS (5 catalogues, max_abs_diff=9.437e-16 < 1e-9)`.
- **Reproducibility clarifications (implementation details matching `score.py` and `check.py`):**
  1. *`S19A` unmatched-ID date fallback:* When an `S19A` row's `codaNUM2018` has no direct match in `S01`, `score.py` and `check.py` fall back to that `Tag`'s modal matched `S01` date. This admits `10` `10i` (`nClicks = 19`) codas on `2015-03-02 / sw061b` (`26 → 27` cells, `1,058 → 1,068` codas, moving `10i` from even to uneven; `S19A` P1 `−0.3735`, exact `p = .0146`).
  2. *Variable-length cell keys:* Because a coda-type label such as `10i` can span multiple click counts, cells are keyed by `(date, group, coda_type, m)` where `m = nClicks - 1` is the gap count, ensuring fixed-length gap vectors inside every cell.
