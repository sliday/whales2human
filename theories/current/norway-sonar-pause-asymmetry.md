# Does Sonar Exposure (`SON`) Create or Amplify Norway's Ascent Transit-Pause Asymmetry (`S2648R` × `S429C`)?

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-sonar-pause-asymmetry`
**Stage:** Stage 3 (within-whale acoustic-disturbance control; **zero listener claim**)
**Frozen plan:** [`plan.md`](../../experiments/norway-sonar-pause-asymmetry/plan.md) (commit `d2c59e2c2`, before any scoring)
**Verdict:** **`MIXED_OR_INCONCLUSIVE`** (just short of `p_tag <= 0.01`: `delta_d_total = +10.17 pp, p_tag = 0.0284, date p = 0.0215`)

> **Plain-language summary.** Norway shows the largest ascent-minus-descent click-pause excess in [T-2960](s429c-ascent-descent-pause-asymmetry.md) (`#2960`) and [T-2960 follow-up · `transit-dive-boundaries`](transit-dive-boundaries.md) (`#3146`: `+20.64 pp` on `437` archive dives). Comparing strictly non-straddling **`post-SON` vs. `pre-SON` dives within the exact same `18` Norwegian tags (`17` dates, `60` pre / `112` post dives; `23` straddling dives excluded)** reveals **both** a strong undisturbed baseline **and** a meaningful post-sonar amplification:
> - **Before any sonar (`pre-SON`):** Norway already shows **`d_total = +19.11 pp`** (`p = 0.0029`; all `23` tags pre-`SON`: **`+18.23 pp, p = 0.0007`**; `10` never-exposed `no-SON` tags: `+10.62 pp, p = 0.1387`).
> - **After sonar (`post-SON − pre-SON`):** `d_total` climbs **`+10.17 pp`** (`+19.11% → +29.28%`, `[+2.28, +19.36] pp`, `13/18` tags, `p_tag = 0.0284`, `date p = 0.0215`; incl. straddling dives `G3`: **`+9.72 pp, p_tag = 0.0162, date p = 0.0070`**).
> - **Mechanism:** Driven by a **drop in descent pause fraction** (`pf_desc: 30.21% → 24.20%, −6.01 pp, p = 0.0442`) plus `+4.16 pp` on ascent (`p = 0.3894`), and **`87%` is pure silence** (`d_pure_silent = +8.85 pp, 14/18, date p = 0.0272`) — **not** buzzes (`−1.21 pp`), `SC`/`CODA` (`+2.40 pp`), or detector omissions (`+0.13 pp`).
> **Stage 3 within-whale disturbance control only — zero listener claim, no discovery or progress-bar change.**

## Primary paired within-tag results (`18` tags, `17` dates, `60` pre / `112` post non-straddling dives)

Primitive XDR vector read only from `S2648R` v1 (no R code executed); excluded duplicate `sw19_243a` (`T-2964`), clock-shifted `sw05_199a`, and `23` dives straddling `first_son`:

| Metric | `pre-SON` | `post-SON` | `post − pre` (95% CI) | `p_tag` | `date p` | `pos / n` |
| --- | --- | --- | --- | --- | --- | --- |
| **`d_total` (`pf_asc − pf_desc`)** | **`+0.1911`** (`p = 0.0029`) | **`+0.2928`** (`p = 0.0001`) | **`+0.1017`** (`[+0.0228, +0.1936]`) | `0.0284` | **`0.0215`** | **`13/18`** |
| `pf_asc` | `0.4932` | `0.5348` | `+0.0416` (`[−0.0395, +0.1354]`) | `0.3894` | `0.3724` | `9/18` |
| **`pf_desc`** | `0.3021` | `0.2420` | **`−0.0601`** (`[−0.1238, −0.0096]`) | **`0.0442`** | `0.0527` | `7/18` (`11/18` neg) |
| **`d_pure_silent`** | `+0.1769` | `+0.2654` | **`+0.0885`** (`[+0.0103, +0.1754]`) | `0.0552` | **`0.0272`** | **`14/18`** |
| `d_buzz` | `+0.0192` | `+0.0072` | `−0.0121` (`[−0.0489, +0.0131]`) | `0.5990` | `0.5550` | `14/18` |
| `d_sc_coda` | `−0.0040` | `+0.0200` | `+0.0240` (`[−0.0320, +0.0912]`) | `0.4687` | `0.4818` | `10/18` |
| `d_rc_omit` | `−0.0010` | `+0.0003` | `+0.0013` (`[−0.0006, +0.0036]`) | `0.3205` | `0.3342` | `9/18` |

## Guards (`G1`–`G3`)

| Guard | Tags (`dives`) | `pre` `d_total` | `post` `d_total` | `delta_d_total` (`p_tag` / `date p`) | Notes |
| --- | --- | --- | --- | --- | --- |
| **`G1` `no-SON` tags** | `10` (`62`) | **`+0.1062`** (`p = 0.1387`) | — | — | `pf_asc = 0.3301`, `pf_desc = 0.2239`, `pure = +0.1026` |
| **`G1` All `pre-SON` dives** | `23` (`76`) | **`+0.1823`** (`p = 0.0007`) | — | — | `pf_asc = 0.4799`, `pf_desc = 0.2976`, `pure = +0.1750` |
| **`G1` All `post-SON` dives** | `20` (`125`) | — | **`+0.2732`** (`p = 0.0001`) | — | `pf_asc = 0.5203`, `pf_desc = 0.2472`, `pure = +0.2472` |
| **`G2` Acute `0–6 h` post-`SON`** | `17 / 16d` (`57 / 52`) | `+0.1965` | `+0.3207` | **`+0.1242`** (`0.0994` / `0.0710`) | Largest point estimate |
| **`G2` Late `> 6 h` post-`SON`** | `12 / 11d` (`29 / 60`) | `+0.1831` | `+0.2812` | **`+0.0980`** (`0.0361` / `0.0371`) | Persists `> 6 h` post-exposure |
| **`G3` Incl. straddling (`td[0] < first_son`)** | `20 / 18d` (`75 / 125`) | `+0.1760` | `+0.2732` | **`+0.0972`** (**`0.0162` / `0.0070`**) | Matches `d0ea43e86` `G1` rule |

## Strongest limitations and next decisive test

1. **Time-in-deployment confound:** By construction, `post-SON` dives occur *later* in each tag deployment than `pre-SON` dives. Because `G2 Late (> 6 h)` stays elevated (`+9.80 pp, p = 0.0361`), a diurnal/fatigue/deployment-time drift cannot be separated from a persistent sonar effect using exposed tags alone.
2. **Borderline threshold:** Under our frozen `p_tag <= 0.01` rule for `SONAR_AMPLIFIES_ASYMMETRY`, `primary` (`p_tag = 0.0284, date p = 0.0215`) falls in `MIXED_OR_INCONCLUSIVE` — strong suggestive amplification (`+10.2 pp`), not yet settled.
3. **Next decisive test:** Run an **early-vs-late deployment-time placebo test** on the `10` never-exposed `no-SON` tags (and on non-sonar regions in `S429C`), plus check **archive dive boundaries** (per `#3146`) on `pre-SON` vs `post-SON` dives!
4. **Zero listener claim:** Stage 3 within-whale acoustic-disturbance control only.

## Verification and reproducibility

```sh
python3 -B -m unittest -v experiments/norway-sonar-pause-asymmetry/test_score.py
python3 -IB experiments/norway-sonar-pause-asymmetry/score.py \
  --clall /path/to/clall.txt --s2648r /path/to/experiment_clean.RData \
  --out experiments/norway-sonar-pause-asymmetry/results.json
python3 -IB experiments/norway-sonar-pause-asymmetry/check.py \
  --clall /path/to/clall.txt --s2648r /path/to/experiment_clean.RData \
  --results experiments/norway-sonar-pause-asymmetry/results.json
```

- `test_score.py`: **`3 / 3 OK`**.
- `check.py` (zero imports from `score.py`): exact `18` paired tags, **`MAX ABS DIFF: 5.551e-17`**.
- Results file: [`results.json`](../../experiments/norway-sonar-pause-asymmetry/results.json).

## Sources

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) — Marques et al. and original tag/annotation teams (`clall.txt`, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`).
- [S2648R](../../SOURCES.md#s2648r-norway-tag-annotations) — OSF `g698z` v1, CC BY 4.0 (`experiment_clean.RData`, SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`; primitive XDR vectors only, no R code executed).
