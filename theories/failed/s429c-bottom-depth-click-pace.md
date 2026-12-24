# T-2677 · Within-Dive Bottom-Phase Depth–Click-Pace Coupling Across Seven Regions (`S429C`)

- **Verdict:** **`NULL_OR_NO_COUPLING`** (frozen global OLS decision rule: across `118` listed tags / `838` dives / `2,035,663` bottom-phase intervals, equal-tag `b_tag = +0.1546 ln ICI / km`, `p_tag = 0.0881 > 0.05`, `p_shift = 0.0060`, 95% CI `[−0.0212, +0.3328]`, equal-region mean `−0.0522`, `4/7` regions positive; `G1` core `z >= 0.85 z_max` `p_tag = 0.0939`, `p_shift = 0.1337`; `G2` all `150` tags `−0.0018`, `p_tag = 0.9834`)
- **Stage & Reuse:** Stage 3 (within-whale acoustic–depth coupling during bottom foraging across 7 regions; zero listener claim). Reuses the same `118` listed `S429C` tags analyzed in [T-2463](../current/ascent-descent-click-pace.md).
- **Frozen plan:** [experiments/s429c-bottom-depth-click-pace/plan.md](../../experiments/s429c-bottom-depth-click-pace/plan.md) (committed at `5e0db118b` before scoring)
- **Code & independent verification:** [score.py](../../experiments/s429c-bottom-depth-click-pace/score.py) (`--self-test` PASS: AR(1) null `b_tag = −0.0164`, `p_shift = 0.6169`; planted `+0.50 / km` gives `+0.4836`, `p_shift = 0.0050`) · [check.py](../../experiments/s429c-bottom-depth-click-pace/check.py) (pure-Python stdlib, 4 cohorts + equal-region + post hoc `M+PM` verified, max abs diff `7.640e-10 < 1e-9`)

## 1. Motivation & Method

Using `S429C` (`clall.txt`, SHA-256 `26606776...`; `ListOfTagsUsed.txt`, SHA-256 `47565640...`), we applied `usual()` uniformly to every tag (removing 2018–2021 listed buzz clicks), segmented dives at `> 600 s` gaps (`max_dive_z >= 200 m`), and isolated the **bottom foraging phase** (`z_mid >= 0.75 * max_dive_z`, `>= 30` intervals, depth span `>= 50 m`, `0.20 < ICI <= 2.50 s`). Within each eligible dive we computed OLS `slope(ln ICI ~ depth_km)` (`+` = slower clicking deeper, `−` = faster clicking deeper), aggregated to equal-tag mean `b_tag` and equal-region mean `b_region`, and evaluated both a `10,000`-flip tag sign-flip test (`p_tag`) and a `500`-shift within-dive circular-shift null (`p_shift`).

## 2. Primary & Guard Results

| Analysis | Tags | Dives | Bottom Intervals | Equal-Tag `b_tag` (`ln ICI / km`) | Positive Tags | `p_tag` | `p_shift` | 95% Tag-Bootstrap CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Primary (listed, `z >= 0.75 z_max`)** | 118 | 838 | 2,035,663 | **+0.1546** | 84/118 | 0.0881 | 0.0060 | `[−0.0212, +0.3328]` |
| Guard `G1` (core `z >= 0.85 z_max`) | 118 | 836 | 1,383,363 | +0.1649 | 79/118 | 0.0939 | 0.1337 | `[−0.0352, +0.3677]` |
| Guard `G2` (all tags incl. unlisted) | 150 | 1,095 | 2,467,782 | −0.0018 | 93/150 | 0.9834 | 1.0000 | `[−0.1797, +0.1716]` |
| Guard `G3` (Spearman `rho`, listed) | 118 | 838 | 2,035,663 | **+0.0585** | **86/118** | **0.0006** | **0.0020** | `[+0.0249, +0.0903]` |

### Regional Breakdown (Equal-Region Mean `b_region = −0.0522`, `4/7` Positive)

| Region | Listed Tags | Mean `b_tag` (`ln ICI / km`) | Positive / Negative Tags |
| --- | ---: | ---: | ---: |
| Dominica | 32 | +0.3438 | 29 / 3 |
| GoM | 26 | +0.2856 | 18 / 8 |
| Azores | 30 | +0.2630 | 25 / 5 |
| Delaware | 7 | +0.2596 | 6 / 1 |
| Mediterranean | 8 | −0.0672 | 4 / 4 |
| Norway | 9 | −0.2169 | 2 / 7 |
| Kaikoura | 6 | −1.2329 | 0 / 6 |

- **Sex contrast (`S1`, planned `M` vs `F`):** `M` (`n = 17`, `mean = +0.0287`) vs. `F` (`n = 34`, `mean = +0.3365`), `diff = −0.3078`, two-sided permutation `p_sex = 0.3357`. Per the planned `sex == 'M'` / `'F'` filter, tags coded `PM` (`6`, all Kaikoura), `AF` (`4`), `JM` (`2`), and `UN` (`55`) were excluded.
- **Post hoc sex contrast (`M + PM` vs `F`, confounded with region):** Pooling `PM` with `M` (`n = 23`, `mean = −0.3004`) vs. `F` (`n = 34`, `mean = +0.3365`) gives `diff = −0.6370`, `p_sex = 0.0158`. Because all `6` `PM` tags are the Kaikoura deployment, this contrast is directly confounded with region.

## 3. Interpretation & What Survives

There is **no universal global linear bottom-phase depth–pace slope** across `S429C` (`NULL_OR_NO_COUPLING`, `p_tag = 0.0881`, `G2` all-tags `−0.0018`). In a **post hoc** regional grouping, four sites (`Dominica`, `GoM`, `Azores`, `Delaware`) show positive mean slopes (`+0.26` to `+0.34 ln ICI / km`, `78/95` tags positive, driving the positive non-parametric Spearman `G3` `+0.0585`, `p_tag = 0.0006`), whereas `Kaikoura` (`0/6` positive, `−1.2329`) and `Norway` (`2/9` positive, `−0.2169`) show negative mean slopes. Whether bathymetry or seafloor range-gating explains this post hoc regional split is an **untested idea**: no seafloor depth was used here, going deeper also brings whales closer to the seafloor in regions with the opposite sign, and in [PR #2580](https://github.com/DenisSergeevitch/whales2human/pull/2580) the seafloor-distance click-pace gain fell to `+0.30%` (`p = 0.17`) near the bottom on `S744A`.
