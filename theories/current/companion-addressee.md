# Same caller, different companion: intake gate and two-recipient crossover

**Status:** Open (blind intake audit complete; public historical join stops at coverage; real form-vs-companion distances remain unscored).

## Question

Does a fixed sperm whale caller (`A`), producing a fixed coda type and click count, modulate its coda timing according to **who** is present as a companion (`P` vs `Q`) — and on new synchronized multi-whale encounters, does that acoustic distinction predict which exposed recipient (`P` or `Q`) responds next beyond each animal's own prior behavior and their shared situation?

## Why this changes the unit of prediction

Across 126 repository submissions (`5` merged, `120` open, `1` closed at snapshot), `97` (`77.0%`) touch [S01](../../SOURCES.md#s01-dominica-dialogues) and `40` (`31.7%`) touch [S06](../../SOURCES.md#s06-depth-and-posture), yet zero establish a robust recipient-behavior prediction. Pooling unaddressed bystanders dilutes any directional signal. Holding caller identity, coda type, and click count fixed eliminates "caller recognition" as an explanation and directly tests whether future listener forecasts should separate intended recipients from bystanders.

## Blind coverage audit on S01 + S82R (reproduced, outcomes unscored)

Joining the 4,930 historical Dominica rows in [S01](../../SOURCES.md#s01-dominica-dialogues) (`DominicaCodas.csv`) with recording identifiers in [S82R](../../SOURCES.md#s82r-recording-identifiers) (`Results.xlsx`, `allcodas`) via [companion_support.py](../../experiments/companion_support.py) yields:

| Filter stage | Groups | Callers | Dates | Group-days | Calls |
| --- | ---: | ---: | ---: | ---: | ---: |
| Raw historical keys `1–4930` (2005–2012) | — | 23 known IDs | 83 | — | 4,930 (`3,291` anonymous `IDN=0` + `20` excluded ambiguous/malformed IDs [`14` `6070/6068`, `4` `59871`, `1` `5981/5978`, `1` `59871?`] → `1,619` eligible → `1,617` attributed after `2` cross-ID exact duplicates dropped) |
| Same-`REC` co-caller required (`≥3` calls/date, `≥4` dates/group) | 10 | 9 | 26 | 54 | 709 |
| Within-year changing companion sets only | **4** | **4** (all Unit F) | **14** | **20** | **297** |
| Synchronized whole-date blocks (`year + exact eligible roster`) | **0** | **0** | **0** | **0** | **0** (`24` singleton dates + `1` pair with identical companions; max `2` permutations) |

Under a permissive per-group diagnostic simulation (`999` shuffles, `2,000` trials, 30-day temporal drift controlled by residualizing on `log(1 + |days apart|)`; [companion_power.py](../../experiments/companion_power.py)):

| Synthetic condition | Passes (`p ≤ 0.05`) | Pass rate |
| --- | ---: | ---: |
| Null (no label, independent noise) | 109 / 2,000 | 5.45% |
| Null (no label, 30-day temporal drift) | 91 / 2,000 | 4.55% |
| 1 SD companion effect, 100% complete companion lists | 1,058 / 2,000 | 52.90% |
| 1 SD companion effect, 70% companion listing scenario | 706 / 2,000 | **35.30%** |
| 1 SD companion effect, 35% companion listing scenario | 329 / 2,000 | 16.45% |

**Decision:** The public join fails both pre-registered intake gates (`0 < 20` informative whole-date permutations; `35.30% < 50%` power at 70% listing). Per the [frozen plan](../../experiments/companion-intake-plan.md), we **stop here, report the coverage gap, and keep real acoustic form-vs-companion distances strictly blind and unscored**.

## Physical validity gate: geometry-free arrival-gap separation floor

Any future multi-receiver encounter entering Stage B must also clear the geometry-free arrival-gap separation floor ([arrival_gap_floor.py](../../experiments/arrival_gap_floor.py)):

$$D \ge \frac{c_{\min}}{2} \max\!\bigl(0,\; \max(g) - \min(g) - 2\varepsilon\bigr)$$

where $g_i = \mathrm{arrival}(N) - \mathrm{arrival}(E)$ on receiver $i$'s own clock cancels both emission interval and constant clock offsets. Using `c_min = 1,400 m/s` and `eps = 10 ms` per gap across published fixtures:

| Fixture | Within-receiver gaps (ms) | Conditional floor `D` | Notes |
| --- | --- | ---: | --- |
| `#68` ([S09](../../SOURCES.md#s09-whalesonic) Dec 29, pooled A–D) | `−214.78, 98.15, 96.84, 521.89` | `501.669 m` | All-preceding-N gives `501.060 m` (single-emitter speed `≥ 956.95 m/s`) |
| `#68` worst-case 16-choice & 81-choice cycle slip (D shifted to preceding N) | `−214.78, 98.15, 96.84, −155.70` | **`205.051 m`** | Minimum conditional floor over all 16 observed and 81 nominal `±1`-cycle choices; nominal 81 choices permit both uniform signs |
| [F01](../failed/rapid-invitation.md) ([S09](../../SOURCES.md#s09-whalesonic) Jan 2, A/B/D) | `280.24, 19.83, −348.94` | `426.426 m` | Conditional on direct paths and consistent matching |
| `#43` ([S06](../../SOURCES.md#s06-depth-and-posture) file 005 negative control) | `59.6667 ms` across `≤ 80 m` | **Rejected** | Exceeds `80 / 1.4 + 1 = 58.143 ms`; mandatory rejection fixture |

## What new data is needed to unblind Stage A / Stage B

To clear the intake gate and unblind the frozen `P` vs `Q` two-recipient crossover once, an expanded archive (e.g., recording-level companion rosters from Project CETI / Dominica Sperm Whale Project or simultaneous multi-tag deployments) must provide:
1. **Stage A (retrospective screen):** Recording-level verified companion rosters across enough independent dates/units to yield **≥ 20 distinct informative whole-date permutations** and **≥ 50% simulated power** at 70% listing.
2. **Stage B (decisive two-recipient crossover):** Synchronized multi-whale encounters with independently identified caller `A` and exposed recipients `P` and `Q`, documented continuous recording coverage, pre-cue behavioral baselines (pace, recency, motion, range, received level, noise), and calibrated multi-receiver arrival times clearing the `arrival_gap_floor.py` direct-path and cycle-ambiguity checks.

## A control on bats, added 24 December 2026

[T-2675](bat-listener-names.md) tried this kind of test on fruit bats, where the one addressed is noted for each call. Three points for Stage B:

- **Keep the hour.** In made-up worlds where partners only change by night, bout, hour or place, a published kind of test finds a "name" in 19 to 39 of 40.
- **Check the companion's own voice in the call.** A likeness to it stopped the bat result from counting as a name. Compare calls close in time with calls far apart, and measure the whole call: the first 200 ms showed nothing in close pairs, length and number of pieces did.
- **Many cases are needed.** A sign of the published size was found in 40 of 40 tries with 979 blocks of calls to two partners, in 22 of 40 with 501 and in 4 of 40 with 246. These numbers are for bats and may differ for codas.
