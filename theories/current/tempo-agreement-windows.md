# Tempo closeness in Dominica dialogues spans 0–15 s rather than a 5 s-specific immediate step (T-1866 follow-up)

- **Status:** Exploratory follow-up to [T-1866](tempo-agreement-scale.md) and [T-1560](agreement-scale.md) on reused Dominica catalogues [S01](../../SOURCES.md#s01-dominica-dialogues) and [S19A](../../SOURCES.md#s19a-retagged-deployment). Retires no T-1866 measurement; refines the timescale interpretation from `< 5 s` to roughly `0–15 s` local co-variation.
- **Plan:** Pre-registered and frozen in [plan.md](../../experiments/tempo-agreement-windows/plan.md) (`75291c73d`) before scoring.
- **Owner:** @lebedevilya with Antigravity · 2026-12-23.

## Question

[T-1866](tempo-agreement-scale.md) showed that kind-centered log-tempo (`ln(mean_ICI) - mean_kind(ln(mean_ICI))`) under different caller labels is closer within `0–5 s` than beyond `15 s` in the same episode. Review on `#1866` asked for side-by-side scoring of `0–5 s`, `5–10 s`, and `10–15 s` against `> 15 s`, a direct matched-call contrast of `0–5 s` against `5–15 s`, explicit reporting of permutation null means, and consistent **keep-one-copy** cross-tag deduplication on both `S01` and `S19A`.

## Pre-registered Verdict: `BROAD_15S_LOCAL`

Across both `S01` (`3,428` kept calls after keep-one-copy cross-tag dedup, `13` days) and `S19A` (`3,485` kept calls after keep-one-copy cross-tag dedup, `14` days):

1. **Every 5 s sub-window inside `0–15 s` beats the `> 15 s` episode baseline**, with nearly flat null-adjusted excess from `0–5 s` (`+0.04680` S01, `+0.04107` S19A) through `5–10 s` (`+0.04526`, `+0.03783`) and `10–15 s` (`+0.04097`, `+0.03221`).
2. **Matched `0–5 s` vs `5–15 s` (`step_imm`) does not support a `5 s`-specific immediate step:** `S01` `+0.00998 [-0.00462, +0.02474]` (`p_c = 0.4520`, `1,715` calls) and `S19A` `+0.01302 [-0.00026, +0.02418]` (`p_c = 0.3150`, `1,665` calls).
3. **Removing `< 1 s` near-simultaneous pairs (`step_imm_1_5`) eliminates even the small nominal `0–5 s` edge:** `S01` `-0.00316 [-0.03227, +0.01866]` (`p_c = 0.7810`) and `S19A` `-0.00131 [-0.03049, +0.01851]` (`p_c = 0.9570`), while `1–5 s` vs `> 15 s` drops to `+0.04027 [-0.00388, +0.09381]` (`S01`) and `+0.03100 [-0.01652, +0.08296]` (`S19A`).
4. **Consistent keep-one-copy deduplication aligns `S19A` with `S01`:** switching `S19A` from dropping both copies of cross-tag pairs (`3,189` calls, `+0.06869` in `T-1866`) to keeping one copy (`3,485` calls) lowers `S19A` `W_0_5` to `+0.04506 [+0.01314, +0.08238]`, closely matching `S01` (`+0.05228`).

### Side-by-side lag windows (`S01`, keep-one-copy cross-tag dedup, `3,428` kept calls)

| Contrast | Days | Ep | Calls | Near | Ref | Step (`Ref - Near`) [95% CI] | Null mean | Excess (`Step - Null`) | `p_perm` (centered) | Days `> 0` | LODO range |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- |
| `W_0_5` (`0–5 s` vs `> 15 s`) | 13 | 98 | 1,963 | 0.29794 | 0.35022 | `+0.05228 [+0.02004, +0.09207]` | `+0.00548` | `+0.04680` | `0.0010` | `9/13` | `[+0.03680, +0.05953]` |
| `W_5_10` (`5–10 s` vs `> 15 s`) | 13 | 99 | 1,844 | 0.30117 | 0.34809 | `+0.04693 [+0.01500, +0.08838]` | `+0.00167` | `+0.04526` | `0.0020` | `10/13` | `[+0.03098, +0.05861]` |
| `W_10_15` (`10–15 s` vs `> 15 s`) | 13 | 103 | 1,765 | 0.30384 | 0.34045 | `+0.03661 [+0.01678, +0.05820]` | `-0.00435` | `+0.04097` | `0.0020` | `10/13` | `[+0.03122, +0.04356]` |
| `W_5_15` (`5–15 s` vs `> 15 s`) | 13 | 104 | 2,180 | 0.30120 | 0.34337 | `+0.04216 [+0.01523, +0.07210]` | `-0.00259` | `+0.04475` | `0.0010` | `10/13` | `[+0.03213, +0.05225]` |
| `W_1_5` (`1–5 s` vs `> 15 s`) | 13 | 94 | 1,672 | 0.30946 | 0.34973 | `+0.04027 [-0.00388, +0.09381]` | `+0.00829` | `+0.03198` | `0.0110` | `8/13` | `[+0.02050, +0.05197]` |
| `W_0_5_postend` (post-end vs `> 15 s`) | 13 | 93 | 1,686 | 0.30322 | 0.35037 | `+0.04715 [+0.01012, +0.08771]` | `+0.00446` | `+0.04269` | `0.0010` | `9/13` | `[+0.03352, +0.05839]` |
| **`step_imm`** (`0–5 s` vs `5–15 s`) | 13 | 92 | 1,715 | 0.28821 | 0.29819 | **`+0.00998 [-0.00462, +0.02474]`** | `-0.00024` | `+0.01021` | `0.4520` | `9/13` | `[+0.00595, +0.01624]` |
| **`step_imm_1_5`** (`1–5 s` vs `5–15 s`) | 13 | 90 | 1,485 | 0.29668 | 0.29352 | **`-0.00316 [-0.03227, +0.01866]`** | `+0.00069` | `-0.00386` | `0.7810` | `9/13` | `[-0.00670, +0.00874]` |
| `step_imm_postend` (post-end vs `5–15 s`) | 13 | 89 | 1,496 | 0.29525 | 0.30480 | `+0.00956 [-0.00522, +0.02194]` | `+0.00036` | `+0.00920` | `0.4790` | `10/13` | `[+0.00713, +0.01568]` |

### Side-by-side lag windows (`S19A`, keep-one-copy cross-tag dedup, `3,485` kept calls)

| Contrast | Days | Ep | Calls | Near | Ref | Step (`Ref - Near`) [95% CI] | Null mean | Excess (`Step - Null`) | `p_perm` (centered) | Days `> 0` | LODO range |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- |
| `W_0_5` (`0–5 s` vs `> 15 s`) | 14 | 129 | 1,920 | 0.29333 | 0.33838 | `+0.04506 [+0.01314, +0.08238]` | `+0.00399` | `+0.04107` | `0.0010` | `10/14` | `[+0.02988, +0.05056]` |
| `W_5_10` (`5–10 s` vs `> 15 s`) | 14 | 132 | 1,798 | 0.29600 | 0.33506 | `+0.03906 [+0.00042, +0.08300]` | `+0.00123` | `+0.03783` | `0.0090` | `10/14` | `[+0.02247, +0.05245]` |
| `W_10_15` (`10–15 s` vs `> 15 s`) | 14 | 137 | 1,714 | 0.30493 | 0.33246 | `+0.02753 [+0.00073, +0.05146]` | `-0.00467` | `+0.03221` | `0.0310` | `11/14` | `[+0.02116, +0.03705]` |
| `W_5_15` (`5–15 s` vs `> 15 s`) | 14 | 138 | 2,144 | 0.29843 | 0.33346 | `+0.03503 [+0.00270, +0.06690]` | `-0.00297` | `+0.03800` | `0.0050` | `11/14` | `[+0.02403, +0.04625]` |
| `W_1_5` (`1–5 s` vs `> 15 s`) | 14 | 123 | 1,619 | 0.30199 | 0.33300 | `+0.03100 [-0.01652, +0.08296]` | `+0.00528` | `+0.02572` | `0.0540` | `9/14` | `[+0.01163, +0.04178]` |
| `W_0_5_postend` (post-end vs `> 15 s`) | 14 | 123 | 1,623 | 0.29495 | 0.33485 | `+0.03990 [+0.00442, +0.07586]` | `+0.00356` | `+0.03635` | `0.0050` | `11/14` | `[+0.02675, +0.04835]` |
| **`step_imm`** (`0–5 s` vs `5–15 s`) | 14 | 121 | 1,665 | 0.28085 | 0.29387 | **`+0.01302 [-0.00026, +0.02418]`** | `-0.00088` | `+0.01390` | `0.3150` | `11/14` | `[+0.00919, +0.01758]` |
| **`step_imm_1_5`** (`1–5 s` vs `5–15 s`) | 14 | 118 | 1,432 | 0.28806 | 0.28676 | **`-0.00131 [-0.03049, +0.01851]`** | `-0.00037` | `-0.00094` | `0.9570` | `10/14` | `[-0.00453, +0.01091]` |
| `step_imm_postend` (post-end vs `5–15 s`) | 14 | 118 | 1,434 | 0.28671 | 0.29929 | `+0.01258 [+0.00082, +0.02228]` | `+0.00043` | `+0.01216` | `0.3830` | `11/14` | `[+0.01054, +0.01659]` |

## Hygiene & Limits

- **Row counts:** `S01` (`3,840` total → `3,428` kept: dropped `14` invalid, `22` short/bad ICI, `30` within-`REC` dups, `346` cross-tag dups). `S19A` (`3,933` total → `3,485` kept: dropped `62` short/bad ICI, `60` within-`Tag` dups, `326` cross-tag dups).
- **Post-review sensitivity (`S19A` without within-tag ICI dedup):** Because within-tag ICI matching drops `60` rows across bouts (`57` separated by `> 1 s`), `score.py` and `check.py` also score `S19A` with **cross-tag deduplication only** (`3,527` kept calls, `344` cross-tag dups dropped). Every conclusion is unchanged: `W_0_5` `+0.04602 [+0.01361, +0.08461]` (`1,956` calls, excess `+0.04213`, `p_c = 0.0010`), `W_5_10` `+0.04323` (`p_c = 0.0020`), `W_10_15` `+0.03106` (`p_c = 0.0070`), `W_5_15` `+0.03635` (`p_c = 0.0010`), while matched `step_imm` (`0–5 s` vs `5–15 s`) is `+0.01143 [-0.00076, +0.02195]` (`p_c = 0.3480`) and `step_imm_1_5` is `-0.00218 [-0.02823, +0.01552]` (`p_c = 0.8880`).
- **Shared deployments & retrospective labels:** `S01` and `S19A` overlap heavily on 2014–2016 Dominica recordings. Even across `0–15 s`, undirected closeness does not separate directional answering from shared local bout state or retrospective caller-label splits (see [T-34](../failed/rubato-following.md)).
- **Next decisive test:** Score `0–5 s` vs `5–15 s` vs `> 15 s` (and a prior-tempo-controlled directional model) on acoustically localized multi-whale recordings from untouched encounters.

## Reproduce

Python 3.11+, standard library only. Obtain `sperm-whale-dialogues.csv` ([S01](../../SOURCES.md#s01-dominica-dialogues)) and `dswp-2014-2016-retagged-maor-2025.csv` ([S19A](../../SOURCES.md#s19a-retagged-deployment)) separately.

```sh
python3 -I experiments/tempo-agreement-windows/score.py \
  --s01 "$D/S01/sperm-whale-dialogues.csv" \
  --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \
  --out experiments/tempo-agreement-windows/results.json

python3 -I experiments/tempo-agreement-windows/check.py \
  --s01 "$D/S01/sperm-whale-dialogues.csv" \
  --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
```
