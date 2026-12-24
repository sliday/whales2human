# T-2580 · Smoothed seafloor-distance trace, click pace, and exploratory pitch mediation (`S744A`)

**Verdict: `CONFOUNDED_DIVE_PHASE` (frozen label resting solely on the `<= 0.30 s` guard; see threshold sensitivity and baseline caveats below)** · Stage 3 (single-whale acoustic-kinematic mechanism, `N = 1`, `24` serially dependent dives) · [Frozen plan](../../experiments/echo-range-click-pace/plan.md) (`e7e97efef`, committed and pushed before scoring) · [PR #2580](https://github.com/DenisSergeevitch/whales2human/pull/2580)

## Question, interpolation disclosure, and verdict rule note

Using `bottom_dist` (a seafloor two-way travel-time trace in seconds), prey-echo counts and max ranges (`echo_per_click`, `echo_max_dist`), and body pitch (`pitch_per_click`) in [S744A](../../SOURCES.md#s744a-azores-click-trains) (`sw17_196a_data.mat`, `27` dives, `24` with seafloor traces; echogram annotations created with `d3echotool2` and interpolated by Tønnesen et al. 2020 — note the archive's `bottom_ici_stats.m` already fits ICI against prey echoes by dive):

- **Interpolation & look-ahead disclosure:** Only `4,160 / 76,558` eligible clicks (`5.43%` at slope tolerance `1e-6`; `5.44%` at `1e-9`, `4.27%` at `1e-4`, `0.36%` at `1e-3`) sit at a marked floor-return knot at click `i-1`. For `~90%` of clicks (`69,010 / 76,558`), `bottom_dist[i-1]` is piecewise-linearly interpolated in time to a *future* mark after click `i` (median knot spacing `4.7 s`, 90th percentile `~20 s`). Conclusions for P1a therefore apply strictly to this smoothed seafloor-distance trace, supplemented by a post hoc causal last-observed-return check (`slope tol = 1e-6`, echo arrival `t[k] + bottom_dist[k] <= t[i]`, requiring a previous knot and `t[i] - t[k] <= 30.0 s`).
- **Post-score rule alignment:** Initial scoring (`d37af18`) printed `NOT_SUPPORTED` because `score.py` required `near_guard["dmse"] <= 0` for `CONFOUNDED_DIVE_PHASE`. Commit `605fe0d` aligned `score.py` with the natural complement of `plan.md` Section 4's `SUPPORTED` guard (`not (dmse > 0 and p < 0.05)`), yielding `CONFOUNDED_DIVE_PHASE`. Half-dive LODO, the causal check, and per-half controlled P2 slopes were also added after initial scoring (`605fe0d`).

## Result

**Frozen verdict: `CONFOUNDED_DIVE_PHASE` (resting solely on the frozen `<= 0.30 s` guard).** Across `76,558` non-buzz regular search clicks (`ICI` in `[0.25, 2.50] s`) on `24` dives, adding `bottom_dist[i-1]` and `d_bot_prev` from the smoothed trace yields a `+5.10%` full-dive LODO MSE reduction (`22/24` dives, `p = 0.00010`, circular-shift `p_shift = 0.0020` at the `1/501` floor). The strictly-future `+50`-click placebo criterion **passed** (`+5.62%` matched past vs `+4.79%` future `+50`), while the frozen near-bottom guard (`bottom_dist <= 0.30 s`, `58,209` clicks, `22` dives) dropped to `+0.30%` (`p = 0.1721`, `16/22` dives). The post hoc causal last-observed-return check (`<= 30 s`) gives `+4.78%` overall (`23/24` dives) and `+0.19%` near bottom (`p = 0.2279`, `13/22` dives). Detected prey echoes (**P1b**) add `+0.02%` (`p = 0.3587`).

| Test | Clicks (`dives`) | `MSE0` | `MSE1` | `dMSE` | Rel. gain (95% dive-boot CI) | Dive sign-flip `p` | Dives improved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **P1a** full-dive smoothed seafloor trace | `76,558` (`24`) | `0.021878` | `0.020762` | `+0.001116` | `+5.10%` (`[+3.56%, +7.09%]`) | `0.00010` | `22 / 24` |
| Circular-shift null (`500` shifts) | `76,558` (`24`) | — | — | med `+0.000097` | `p95 = +0.000172` | `p_shift = 0.0020` | — |
| Matched past (`+50` subset) | `73,472` (`24`) | `0.021805` | `0.020580` | `+0.001225` | `+5.62%` (`[+3.41%, +8.65%]`) | `0.00010` | `22 / 24` |
| Strictly-future `+50` placebo *(passed)* | `73,472` (`24`) | `0.021805` | `0.020760` | `+0.001045` | `+4.79%` (`[+2.80%, +7.38%]`) | `0.00010` | `23 / 24` |
| **Near-bottom guard (`<= 0.30 s`)** *(failed)* | `58,209` (`22`) | `0.020495` | `0.020433` | `+0.000062` | `+0.30%` (`[−0.28%, +0.87%]`) | `0.17208` | `16 / 22` |
| Half-dive LODO: lower half (`<= med`) | `38,250` (`24`) | `0.023603` | `0.022626` | `+0.000977` | `+4.14%` | `0.10879` | `13 / 24` |
| Half-dive LODO: upper half (`> med`) | `38,241` (`24`) | `0.020407` | `0.019155` | `+0.001252` | `+6.14%` | `0.00010` | `23 / 24` |
| Post hoc causal last-return (`<= 30 s`), all | `75,980` (`24`) | `0.021936` | `0.020888` | `+0.001048` | `+4.78%` | `0.00010` | `23 / 24` |
| Post hoc causal last-return (`<= 30 s`), near (`<= 0.30 s`) | `58,013` (`22`) | `0.020601` | `0.020562` | `+0.000039` | `+0.19%` | `0.22788` | `13 / 22` |
| **P1b** prey echo (`echo_max_dist`, count) | `19,233` (`22`) | `0.010474` | `0.010472` | `+0.000002` | `+0.02%` (`[−0.10%, +0.12%]`) | `0.35866` | `12 / 22` |

### Key caveats from independent review (`@siriusfreak`)

1. **Guard-threshold sensitivity:** The frozen verdict flips at `0.35 s` (`<= 0.20 s`: `+0.27%`, `p = .18`; `<= 0.25 s`: `−0.14%`, `p = .70`; **`<= 0.30 s` frozen**: `+0.30%`, `p = .17`; `<= 0.35 s`: `+0.67%`, `p = .018`, `16/22` dives — where every frozen `SUPPORTED_SINGLE_WHALE_EXPLORATORY` criterion passes; `<= 0.40 s`: `+1.95%`, `p = .0008`; `<= 0.50 s`: `+2.80%`).
2. **Baseline smoothing:** Most of the full-dive `+5.10%` reflects slow smoothing of the whale's own pace: a 20-ICI running mean of `ln(ICI)` beats `bottom_dist` alone (`+7.98%`, `24/24` dives), and over that baseline `bottom_dist` adds `+1.08%` (`[+0.74%, +1.39%]`) overall while staying null near bottom (`+0.29%`, `p = .135`).
3. **Frozen label vs. proven confounding:** Within dives, `bottom_dist` correlates `−0.998` with depth, so this design cannot separate dive phase from a range-dependent sonar effect beyond `~225 m`. `CONFOUNDED_DIVE_PHASE` is the frozen rule label, not proven confounding.

### P2 · Exploratory pitch-to-ICI check (`76,491` clicks, `24` dives)

This secondary check reuses `sw17_196a` (already analyzed in [T-1793](../current/click-stroke.md)) and tests overall click pitch rather than swimming strokes; it is strictly **exploratory**. Splitting each dive at its median `bottom_dist` (`0.12 s` to `0.60 s`) divides each dive into a lower half (`<= median`) and an upper half (`> median`), not strictly midwater.

| Pitch-to-`ln(ICI)` slope (per `+10 deg` nose-up) | Mean across `24` dives | Positive dives | Sign-flip `p` |
| --- | ---: | ---: | ---: |
| Raw within-dive slope `beta_pitch_raw` | `+0.00231` | `15 / 24` | `0.26377` |
| Controlled for `bottom_dist[i]` (`beta_pitch_ctrl`, full dive; uses look-ahead trace) | `+0.01653` | `21 / 24` | `0.00030` |
| Lower half (`bottom_dist <= dive median`), raw | `+0.02635` | — | — |
| Upper half (`bottom_dist > dive median`), raw | `−0.00686` | — | `lower − upper` raw: `0.00010` |
| Lower half, controlled for `bottom_dist[i]` | `+0.02512` | `22 / 24` | — |
| Upper half, controlled for `bottom_dist[i]` | `+0.01416` | `20 / 24` | — |

- Planned mediation failed (`attenuation = −616.6%`, `p = 1.0000`; `mean_beta_bot = +1.0104 / s`; within-dive correlation between pitch and `bottom_dist` is `−0.33`, negative in `23/24` dives, producing statistical suppression rather than mediation). Controlling for `bottom_dist[i]` inside each half yields a positive slope in both halves (`+0.02512` lower, `22/24` pos; `+0.01416` upper, `20/24` pos).

## Scope, limits, and next evidence

- **Single-whale scope (`N = 1`, `24` serially dependent dives) and smoothed trace:** `S744A` is one Azores sperm whale (`sw17_196a`) and `bottom_dist` is piecewise-linearly interpolated between sparse floor marks. Both the smoothed trace (`+0.30%`, `p = 0.1721`) and the post hoc causal last-return check (`+0.19%`, `p = 0.2279`) are null inside `<= 0.30 s`, and prey echoes add `+0.02%` (`p = 0.3587`).
- **Next evidence:** Multi-whale DTAG datasets (`>= 10` whales) with simultaneous raw audio (measuring uninterpolated beam slant-range floor echoes per click) and 3D orientation to separate slant-range reflections from dive phase and stroke mechanics ([T-1793](../current/click-stroke.md)).

## Verification

- `experiments/echo-range-click-pace/score.py --self-test`: passed (`dMSE = +0.002411`, `+49.6%`, `p = 0.00010`, `24/24` dives on a planted echo-to-ICI signal).
- `experiments/echo-range-click-pace/check.py` (independent zero-shared-code pure-Python stdlib implementation covering P1a, near-bottom guard, and P2; using `scipy.io.loadmat` strictly for `.mat` I/O): `INDEPENDENT_CHECK PASS (n=76558, dives=24, max_abs_diff=1.457e-16 < 1e-9 across P1a, near-bottom guard, and P2)`.
