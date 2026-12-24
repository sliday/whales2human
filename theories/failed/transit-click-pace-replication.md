# T-2465 · Transit-column faster clicking on ascent: not replicated on S299R (Norway) or S744A (Azores 2017), direction unresolved

**Verdict:** **Not replicated, direction unresolved (`REPLICATION_FAILED`).** The frozen strict transit-column prediction from [T-2463](https://github.com/DenisSergeevitch/whales2human/pull/2463) (`Δ <= −0.05`, faster clicking on ascent at `z <= 0.75 * z_max`) did **not** replicate on either unseen archive, and both strict-transit 95% confidence intervals include zero (with `S299R`'s interval also including the original `−0.100`):
- **`S299R` (13 unseen baseline `BP` Norway tags, `label == 'RC'` regular search trains, excluding `sw16_131a`/`sw16_134a` and 21 `BUZZ` rows):** Primary strict transit `Δ = +0.0330` (`+3.36%`, 95% CI **`[−0.1228, +0.2203]`**, `p = .766`, 7/12 tags positive; unfiltered including 21 `BUZZ` rows: `+0.0337`); speed-matched strict transit `+0.1714` (`+18.70%`, `p = .092`, 7/10 pos). Secondary all-band `+0.1833` (`+20.12%`, `p = .0142`, 11/13 pos); secondary bottom layer `+0.2216` (`+24.81%`, `p = .0051`, 11/13 pos).
- **`S744A` (one whale, Azores 2017 `sw17_196a`, CC0, 20 unseen strict-transit dives):** Primary strict transit `Δ = +0.0878` (`+9.17%`, 95% CI **`[−0.0046, +0.1913]`**, `p = .109`, 12/20 dives positive); speed-matched strict transit `+0.1005` (`+10.58%`, `p = .206`, 8/14 pos). Secondary all-band `+0.1535` (`+16.59%`, `p = .0001`, 23/25 dives pos); secondary bottom layer `+0.1790` (`+19.60%`, `p = .0001`, 23/25 dives pos).

- **PR:** [#2465](https://github.com/DenisSergeevitch/whales2human/pull/2465) · **Owner:** @kviz781 · **Date:** 2026-12-24
- **Parent track:** [T-2463](https://github.com/DenisSergeevitch/whales2human/pull/2463) (`S429C` 7-region ascent vs. descent click pace)
- **Frozen plan:** [experiments/transit-click-pace-replication/plan.md](../../experiments/transit-click-pace-replication/plan.md)
- **Primary scorer:** [experiments/transit-click-pace-replication/score.py](../../experiments/transit-click-pace-replication/score.py)
- **Independent checker:** [experiments/transit-click-pace-replication/check.py](../../experiments/transit-click-pace-replication/check.py) (agrees to `2.776e-17 < 1e-9` across all 8 checks)
- **Stage / scope:** Out-of-sample replication of Stage 2/3 echolocation kinematics (no social call or listener claim). `README.md` discovery table and `assets/progress.json` unchanged.

## Primary (strict transit) and secondary results

`Δ = median(ln ICI_asc) − median(ln ICI_desc)` matched within the **same dive and same 50-m depth band** (negative = faster clicking on ascent, as predicted by `T-2463`; positive = slower clicking on ascent). Two-sided sign-flip `p` and bootstrap 95% CI (10,000 resamples, seed `20261224`):

| Cohort | Subset / Role | Units (Dives, Bands) | Mean `Δ` | % ICI shift | 95% CI | `p` (sign-flip) | Pos / Neg |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **`S299R` Norway (unseen `BP`, `RC`)** | **Primary: Strict transit (`z <= 0.75 z_max`)** | 12 tags (63, 84) | **+0.0330** | +3.36% | **[−0.1228, +0.2203]** | .7658 | 7 / 5 |
| **`S299R` Norway (unseen `BP`, `RC`)** | Guard: Strict transit + speed-matched (`abs(Δ_vz) <= 0.30`) | 10 tags (37, 45) | +0.1714 | +18.70% | [+0.0055, +0.4441] | .0921 | 7 / 3 |
| **`S299R` Norway (unseen `BP`, `RC`)** | Guard: Strict transit (day clusters) | 10 days (63, 84) | +0.0527 | +5.41% | [−0.1111, +0.2658] | .7515 | 6 / 4 |
| **`S299R` Norway (unseen `BP`, `RC`)** | Secondary: All bands | 13 tags (114, 342) | +0.1833 | +20.12% | [+0.0538, +0.3406] | .0142 | 11 / 2 |
| **`S299R` Norway (unseen `BP`, `RC`)** | Secondary: Bottom layer (`z > 0.75 z_max`) | 13 tags (105, 258) | +0.2216 | +24.81% | [+0.0938, +0.3660] | .0051 | 11 / 2 |
| **`S744A` Azores 2017 (1 whale, `sw17_196a`)** | **Primary: Strict transit (`z <= 0.75 z_max`)** | 20 dives (20, 47) | **+0.0878** | +9.17% | **[−0.0046, +0.1913]** | .1093 | 12 / 8 |
| **`S744A` Azores 2017 (1 whale, `sw17_196a`)** | Guard: Strict transit + speed-matched (`abs(Δ_vz) <= 0.30`) | 14 dives (14, 26) | +0.1005 | +10.58% | [−0.0205, +0.2401] | .2065 | 8 / 6 |
| **`S744A` Azores 2017 (1 whale, `sw17_196a`)** | Secondary: All bands | 25 dives (25, 139) | +0.1535 | +16.59% | [+0.1105, +0.1987] | .0001 | 23 / 2 |
| **`S744A` Azores 2017 (1 whale, `sw17_196a`)** | Secondary: Bottom layer (`z > 0.75 z_max`) | 25 dives (25, 92) | +0.1790 | +19.60% | [+0.1322, +0.2239] | .0001 | 23 / 2 |

## Audits and scope limits

1. **Sign-convention audit (committed in `score.py`):** On eligible unseen `S299R` rows, `depth_last - depth_first` and `vspeed_mean` share the same sign on **4,700 of 4,748** `RC` rows (**4,721 of 4,769** before excluding 21 `BUZZ` rows), with only **2 disagreements** among the `2,671` `RC` (`2,674` all-label) rows having `|vspeed_mean| > 0.30` m/s, confirming `vspeed_mean > 0` = descent and `< 0` = ascent.
2. **Overlapping `S429C` tags (post hoc, matched dive-and-depth rule):** On the two excluded tags shared with `S429C`, the matched all-band rule in `S299R` gives **`+0.2462`** for `sw16_131a` and **`+0.1006`** for `sw16_134a` (strict transit: only `sw16_131a` qualifies at **`+0.2828`**). Because `T-2463`'s click rule also gives positive all-band shifts (`+0.125` and `+0.165`) on these two tags in `S429C`, they show **no archive-curation contrast**, and we draw no inference blaming `S429C` curation.
3. **Direction unresolved in strict transit:** Both primary strict-transit CIs cross zero (`S299R` `[−0.1228, +0.2203]` even spans `T-2463`'s `−0.100`, and `S744A` is a single whale with `[−0.0046, +0.1913]`). Note also that `S299R` `BP` includes post-exposure baseline rows on some tags.

## Verification and what to preserve

- `score.py --self-test` passed; independent checker `check.py` verified both SHA-256 digests and matched all 8 cohort/guard checks (with `label == 'RC'`) to `max_abs_diff = 2.776e-17 < 1e-9`.
- **What to preserve:** The `T-2463` strict-transit faster-on-ascent lead did not replicate on `S299R` (12 unseen Norway tags) or `S744A` (1 Azores whale), while the true direction in strict transit remains unresolved.
