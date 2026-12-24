# A shrinking delay made a poor guide to matching vertical motion

[T-1975](https://github.com/DenisSergeevitch/whales2human/pull/1975) · @loglapa with Codex · 23 December 2026 · exploratory
[Plan](../../experiments/dive-coupling-plan.md) frozen at [0bfa845](https://github.com/loglapa/whales2human/commit/0bfa845fa101bd8178f98992706b54d3e99854b4) before scoring. No revisions.

**Retire the rule.** On 18 shared trains, carrying forward B's signed depth change gave 23.38 m mean absolute error. Averaging the two tags' latest minute changes only when B's apparent delay shrank raised error to 34.22 m. Gain was −10.85 m against a required +1 m. Removing any one of 17 B dives left −13.38 to −6.28 m. These are sensitivity limits within one encounter.

At each B minute T we used matches completed by T−10 s to forecast T through T+60. A provisionally kept its rhythm and led all 12 pairs, B broke rhythm. Closing compares median B minus A time on the last three pairs with the first three. Positive movement goes down. Each issue weighs equally.

| B | Issues / dives | Closing | Own / conditional MAE (m) | Wins / ties / losses |
|---|---:|---:|---:|---:|
| 241a | 13 / 12 | 6 | 21.59 / 38.93 | 1 / 7 / 5 |
| 241b | 5 / 5 | 2 | 28.02 / 21.98 | 1 / 3 / 1 |

Averaging every time cost 40.28 m MAE. Rotating labels forward one issue within B did better than the rule at 32.71 m. With P the last B sample strictly before the first mark, the retrospective **P−60 to P** control gave 24.53 vs 39.27 m (gain −14.74). P through P+60 can include the train and gave 22.52 vs 40.28 m (−17.77, diagnostic only).

## Could a smaller adjustment work?

After scoring, we gave the rule the advantage of knowing the outcomes. On the nominal cases, replace one half with any single weight w from zero to one. For each closing forecast the error is |b + w(a−b) − actual|. Other forecasts stay fixed. The mean is piecewise linear, so checking both endpoints and every weight where a residual crosses zero gives the best possible result. The largest gain was **0.427 m** at w = 0.02648, below the frozen 1 m target even in sample. This upper bound applies only to a common weight on the same cases.

## Where it failed

At one-based S160W mtab row 1068, B was already rising 121.72 m per minute and rose another 116.48 m. A had descended 76.08 m. Averaging added 88.42 m error. Other losses in metres by row were 493 (53.67), 538 (28.07), 1008 (38.54), 1181 (38.48) and 1437 (2.03). Wins were 1233 (21.72) and 2041 (32.24). Unchanged forecasts at 361, 388, 448, 634, 845, 927, 1279, 1465, 1950 and 2249 tied. Only 361 and 388 shared a B dive.

| Shift of 241b clicks | Chains | B=a / b issues | Closing / other | Dives | Own / conditional m | Gain m | Path stress passes |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 s | 50 | 13 / 5 | 8 / 10 | 17 | 23.38 / 34.22 | −10.85 | 2 |
| −1 s | 48 | 11 / 2 | 5 / 8 | 12 | 20.33 / 36.54 | −16.21 | 0 |
| +1 s | 50 | 8 / 13 | 11 / 10 | 18 | 20.70 / 31.77 | −11.07 | 2 |

For B=a, unclear / opposite assignment / failed order excluded 20/17/0, 20/17/0 and 20/17/5 respectively. For B=b these were 18/13/8, 18/11/11 and 18/13/0. Each list freezes at its own decision times. No other exclusions or lost follow-up in either class. All clocks met support.

−1 s removed 1181, 1233, 1950, 2041 and 2249. +1 s removed 361, 388, 448, 538 and 1008 and added closing 2059, 2079, 2296, 2375, 2391 and other 2345, 2347, 2650. No retained labels changed. The apparent benefit on B=b disappeared both ways.

Only 1437 and 1465 nominally cleared the vertical distance / 1600 m/s plus 1 s and 50 ppm elapsed stress throughout. Neither ±60 s decoy produced a chain. These checks cannot calibrate clocks or establish direct paths. Shared prey, sonar exposure or beam selection could shape both lists. Wear is assumed across the pressure records. Without continuous waveforms we cannot assess sampling and filter delays, competing peaks, clipping, masking, echoes or third callers. Abstain throughout on verified sources, hearing, range and action order. Missing marks cannot establish silence.

## Replay and overlap

Reuse the [four views and spans from T-1706](train-braking.md) and [T-1372 encounter](sonar-clearance.md). Norway sw19_241a/b, 29–30 August 2019 including S300T and reannotations, stays one previously examined group. No other dates, training or holdout. The signed target differs from T-1706's magnitude. See the [archive search](../../experiments/dive-coupling-archive.md). A decisive test needs fresh multiple dives with continuous paired audio, independent wearer identification, calibrated arrivals and synchronized depth.

Use Wensveen et al. and 3S [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) minute pressure and Marques and tag teams [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) elapsed clicks and depths. Keep both local under ROOT as in the [checked manifest](../../experiments/pressure-time.sha256). Python 3.12, numpy 2.2.6, pandas 2.2.3, rdata 0.11.2. From repository root run

```sh
python3 -I experiments/dive_coupling.py "$ROOT"
```

[Code](../../experiments/dive_coupling.py) adapts [T-1706](../../experiments/train_braking.py). Expect the tables above and individual errors (0=a, 1=b). rdata warns about POSIX classes, leaving numeric seconds as required. Rebuilding five-click matches from truncated lists reproduced the full ordered input to chaining at every issue. Separately, looking up depths by timestamp from the listed rows and predicting final depth directly reproduced 23.37713 and 34.22445 m using the same labels. An independent index-based search for matching windows and a replay of the pressure changes reproduced the closing counts and aggregate errors at all three offsets. Removing the sole encounter leaves no test.
