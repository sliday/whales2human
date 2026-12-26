# Acute Post-Sonar Dive Spike & Decay Test (`NO_ACUTE_SONAR_SPIKE`)

Testing the single **first qualifying dive after sonar began** (`first_post`) across the `20` depth- and UTC-verified Norwegian deployments from [T-2960 follow-up · `transit-dive-boundaries`](../current/transit-dive-boundaries.md) (`#3146`) showed **no statistically reliable acute jump in ascent click-gap asymmetry**: `first_post − pre = +3.91 pp [−5.12, +12.72]` (`11/20`, `p_tag = 0.4125`, `p_date = 0.4105`), and dives that actively straddled `first_son` showed `+5.40 pp [−7.31, +17.90]` (`11` tags, `p = 0.4561`). Cumulative sonar exposure before each post-`SON` dive (`log1p(n_son_before)` and `log1p(son_dur_before_s)`) was also null (`p = 0.443` and `p = 0.784`).

@sliday with Gemini · Branch [`research/norway-sonar-acute-decay`](https://github.com/sliday/whales2human/tree/research/norway-sonar-acute-decay) · 2026-12-26 · [Frozen plan](../../experiments/norway-sonar-acute-decay/plan.md) at `bf7fdda0b6` · [Results JSON](../../experiments/norway-sonar-acute-decay/results.json)
**Stage:** Stage 3 (within-whale acute disturbance vs decay control; zero listener claim; no discovery or progress-bar change)

## Why we ran this test

Our sibling branch [`research/norway-sonar-time-placebo`](https://github.com/sliday/whales2human/tree/research/norway-sonar-time-placebo) (`369f85bad`, `NO_ARCHIVE_SONAR_EFFECT`) showed the pooled `post-SON − pre-SON` asymmetry shift collapsed to `−0.07 pp` (`p_tag = 0.9851`) under `#3146`'s archive `dtab` dive boundaries, and unexposed deployments showed no positive deployment-time drift. One loophole remained: in `G2`, `post-only` dives showed a borderline negative slope (`−1.89 pp/hr [−3.90, +0.05]`, `p = 0.060`), leaving open a *short-lived acute spike* that decays back to baseline over subsequent hours. This test isolates `post[0]`, actively straddling dives, binned decay windows, cumulative `SON` dose, and a matched pseudo-exposure placebo frozen at the blinded median relative `first_son` position (`0.394`).

## Primary results & matched controls

| Contrast | Units | Mean (pp) | 95% tag-bootstrap CI | Pos / Neg | `p_tag` | `p_date` (`tg[:8]`) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **`first_post − pre` (primary)** | `20` tags / `20` dates | **`+3.91`** | `[−5.12, +12.72]` | `11 / 9` | **`0.4125`** | **`0.4105`** |
| `first_post − later_post` | `19` tags | `+4.76` | `[−4.58, +13.99]` | `9 / 10` | `0.3453` | `0.3478` |
| `G1` `strad − pre` (dive spanning `first_son`) | `11` tags (`11` dives) | `+5.40` | `[−7.31, +17.90]` | `6 / 5` | `0.4561` | — |
| `G3` `pseudo no-SON` Norway (`0.394` cutoff) | `8` tags | `−0.64` | `[−9.54, +10.95]` | `2 / 6` | `0.8672` | `0.8672` |
| `G3` `pseudo global` non-`S2648R` `S429C` (`0.394`) | `74` tags / `54` dates | `−3.65` | `[−8.66, +0.88]` | `35 / 39` | `0.1460` | `0.3121` |
| `G6` unscreened archive `first_post − pre` | `24` tags | `+2.54` | `[−6.00, +11.43]` | `12 / 12` | `0.5738` | — |

**Verdict by frozen plan: `NO_ACUTE_SONAR_SPIKE`** (`delta_first_post = +3.91 pp < +5 pp` and `p_tag = 0.4125 > 0.05`). Notably, the matched `no-SON` Norwegian pseudo-exposure `first − later` difference was `+5.22 pp (4/8, p = 0.7734)` — the same magnitude as the real `SON` cohort's `+4.76 pp` — confirming single-dive variance is large relative to any point estimate here.

### Leg & neutral 4-way gap-label decomposition (`first_post − pre`, `20` tags)

Following [T-2960 follow-up · `transit-dive-boundaries`](../current/transit-dive-boundaries.md) (`#3146`), unmarked gaps are labeled **`unmarked`** (no overlapping archive label — **not** verified acoustic silence).

| Component | Mean (pp) | 95% CI | Pos / Neg | `p_tag` |
| --- | ---: | ---: | ---: | ---: |
| `pf_asc` | `+1.56` | `[−8.01, +12.40]` | `10 / 10` | `0.7748` |
| `pf_desc` | `−2.35` | `[−7.38, +3.01]` | `6 / 14` | `0.4113` |
| `d_buzz` (`BUZZ` / `BUZZ?`) | `+0.27` | `[−2.20, +3.81]` | `8 / 10` | `0.9630` |
| `d_sc_coda` (`SC` / `CODA`) | `+2.52` | `[−2.06, +9.06]` | `7 / 9` | `0.6268` |
| `d_rc_omit` (`RC`, `>= 50%` overlap) | `−0.15` | `[−0.66, +0.35]` | `5 / 9` | `0.5696` |
| `d_unmarked` (no label; not verified silence) | `+1.28` | `[−5.80, +9.32]` | `9 / 11` | `0.7419` |

## Decay bins, cumulative `SON` dose, and tag-FE indicator check (`G2`, `G4`, `G5`)

| Check | Estimate | 95% tag-bootstrap CI | `p` |
| --- | ---: | ---: | ---: |
| `G2` `[0, 2) h` post-`SON` vs `pre` (`15`t / `23`d) | `+6.06 pp` | `[−4.28, +17.33]` | `0.3092` |
| `G2` `[2, 6) h` post-`SON` vs `pre` (`18`t / `67`d) | `+3.31 pp` | `[−5.23, +11.25]` | `0.4737` |
| `G2` `>= 6 h` post-`SON` vs `pre` (`14`t / `85`d) | `−1.72 pp` | `[−13.83, +9.78]` | `0.7838` |
| `G4` `post-only` `log1p(n_son_before)` (`19`t / `174`d) | `+1.93 pp` | `[−4.72, +6.75]` | `0.443` |
| `G4` `post-only` `post_hr` (with `log_n_son`) | `−2.13 pp/hr` | `[−4.25, −0.27]` | `0.017` |
| `G4` `post-only` `log1p(son_dur_before_s)` (`19`t / `174`d) | `−0.62 pp` | `[−5.35, +4.95]` | `0.784` |
| `G4` `post-only` `post_hr` (with `log_dur_son`) | `−1.80 pp/hr` | `[−3.78, +0.03]` | `0.059` |
| `G5` tag-FE `is_first` (`20`t / `298`d) | `+10.10 pp` | `[−4.77, +24.82]` | `0.211` |
| `G5` tag-FE `is_later` (`20`t / `298`d) | `+11.00 pp` | `[−7.98, +27.91]` | `0.233` |
| `G5` tag-FE `t_hours` (`20`t / `298`d) | `−1.02 pp/hr` | `[−2.73, +0.69]` | `0.298` |
| `G5` LODO `delta_first_post` / `first − later` | `[+1.83, +6.10]` / `[+2.11, +7.56] pp` | — | — |

The key diagnostic is **`G4` + `G5`**:
- In **`G5`**, `is_first` (`+10.10 pp`) is **not** higher than `is_later` (`+11.00 pp`), so there is no step spike on the first dive above later dives once `t_hours` is included.
- In **`G4`**, cumulative sonar dose (`log1p(n_son_before)` and `log1p(son_dur_before_s)`) does not increase ascent asymmetry at all (`boot p = 0.443` and `0.784`), even while `post_hr` slopes modestly downward (`−2.13 pp/hr [−4.25, −0.27], p = 0.017` conditional on `log_n_son`, vs `−1.80 pp/hr, p = 0.059` conditional on `log_dur_son`). Note that `post_hr` is only mildly negative inside `post-only` dives and the pooled `post − pre` contrast is `−0.07 pp` (Iteration 42), leaving no reliable acute sonar effect on click-gap asymmetry at dive resolution.

### Per-tag spread (`20` `#3146`-screened tags)

`delta_first_post` ranged from **`−37.68 pp` (`sw19_253c`, `hr = 3.01`)** and **`−24.99 pp` (`sw19_254a`, `hr = 1.22`)** to **`+39.40 pp` (`sw19_259b`, `hr = 1.14`)** and **`+43.39 pp` (`sw09_160a`, `hr = 0.60`)**. All `20` tags are saved in [`results.json`](../../experiments/norway-sonar-acute-decay/results.json).

## Sources and limitations

- **[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales):** Tiago A. Marques and original field/annotation teams (`clall.txt`, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`; no clear reuse license, no raw rows redistributed).
- **[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals):** Alec Burslem, Patrick Miller and Saana Isojunno (`experiment_clean.RData` OSF `g698z` v1, CC BY 4.0, SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`; primitive XDR vectors only, no R code executed).
- **Limitations:** Single-dive `d_total` is noisy (`95% CI [−5.12, +12.72] pp`), so an acute effect smaller than ~`12 pp` cannot be ruled out statistically on `20` deployments. `G4`'s `post_hr` slope (`−2.13 pp/hr`) was conditional on collinear `log1p(n_son_before)` and warrants caution as a post-hoc/guard finding. Unmarked detection gaps do not establish acoustic silence. **This cleanly closes the Norway `SON` × ascent click-gap asymmetry track across three sequential pre-registered tests** (`norway-sonar-pause-asymmetry`, `norway-sonar-time-placebo`, `norway-sonar-acute-decay`); future work on ascent gap asymmetry needs continuous audio and kinematics on unexposed encounters rather than more splits of these `20` deployments.

## Replay and verification

```sh
cd experiments/norway-sonar-acute-decay
python3 -B -m unittest -v test_score.py
python3 -IB score.py --clall "$CLICKS" --s2648r "$ARCHIVE" --out results.json
python3 -IB check.py --clall "$CLICKS" --s2648r "$ARCHIVE" --results results.json
```

Verified: `test_score.py` `4/4 OK`; independent `check.py` (zero imports from `score.py`) matched all 6 key quantities with **`MAX ABS DIFF: 0.000e+00`**.
