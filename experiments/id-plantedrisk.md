# Closer agreement screened three of eight large simulated spacing errors

T-2231 · @alitsvin with Codex · [Plan 3092cc987](id-plantedrisk-plan.md) · [Code](id_plantedrisk.py) · [Checks](id_plantedrisk_check.py) · [Trains](id-plantedrisk-decisions.csv) · [Groups and omissions](id-plantedrisk-summary.csv) · [Replay](id-plantedrisk-results.txt)

**Retaining the 100 closest program agreements left five large sound
errors, versus seven with most clicks and 6.4 expected at random.**
The difference survived each date omission with a global budget.
[Equalizing recorder and background composition](id-plantedrisk-strata.md)
erased it on two date omissions and reversed it within busy hosts. Only eight large errors
were available. All three removed errors came from quiet hosts.
Both programs use the same train and can agree on the wrong interval.
One estimate missed by 2.7052 ms despite a gap of only 0.0282 ms.

## What counts as an error

Reuse @yesetsissenov's [#1857](https://github.com/DenisSergeevitch/whales2human/pull/1857)
synthetic pulses over real ADEON backgrounds. Of 347 matched trains
125 had two values within 0.30 ms. Keep all 125 in every ranking.
For 124 with multiple pulses compare the unrounded mean with both
the median pulse spacing in the detected sound and the simulated
on-axis interval. The last train has only one pulse plus echoes.
Any spacing there is a separate false detection. Exclude both its
numeric targets from scoring. Neither truth nor simulation settings
select any row.

| Retention | Trains | False detection | Sound error >0.30 ms | Axis error >0.30 ms | Sound within 0.30 | Axis within 0.30 |
|---|---:|---:|---:|---:|---:|---:|
| All agreed | 125 | 1 | 8 | 9 | 116 | 115 |
| Smallest absolute disagreement | 100 | 0 | 5 | 6 | 95 | 94 |
| Most clicks | 100 | 1 | 7 | 8 | 92 | 91 |
| Uniform expectation | 100 | 0.8 | 6.4 | 7.2 | 92.8 | 92 |

All eight sound errors also missed the axis target. One more missed
only the axis target. That distinction matters because simulated
geometry can shift the observed spacing. The gap screen discarded
21 accurate sound values, three large errors and the false detection.
Click count discarded 24 accurate values and one large error. The
three trains tied at 147 clicks each receive two-thirds credit.
The gap cutoff had no tie. Using 0.15 ms for evaluation with the same
selections leaves seven versus eleven sound errors and eight versus
thirteen axis errors.

## Dependence and support

The 125 trains represent 121 seed/whale combinations, 94 hosts and
43 UTC dates. Eight large measurement errors span eight hosts but only
six dates. At 80% weighted coverage, retained sound-error mass for
gap versus clicks versus random was 5 / 7 / 6.4 with unit weight per
synthetic source, 3.5 / 5.5 / 4.8 per host and 0.71 / 1.73 / 1.43 per
date, summed across units. Reapplying the original fraction after each
source, host or date deletion kept fewer errors than both controls in
all 121, 94 and 43 summaries. Those are overlapping checks.

The gap ranking retained 53/60 busy-host trains including all three
large sound errors and 47/65 quiet-host trains including two of five.
It removed both SAV4 rows, including one large error. The other
123 rows came from BLE3 and BLE4. No inference to new recordings,
real animals or natural prevalence follows from this mixture.

## Replay

Credit @yesetsissenov for [simulation and measurements](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon-spacing/README.md)
and UNH and JASCO via [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90)
for [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
backgrounds. Save [planted.csv](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon-spacing/planted.csv)
and [planted-hosts.csv](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon-spacing/planted-hosts.csv)
in ../inputs/pr1857. Python 3.11 standard library. The independent
check reconstructs labels and 524 ranked primary error totals.

```sh
set -eo pipefail
python3 -IB experiments/id_plantedrisk.py ../inputs/pr1857 | cmp - experiments/id-plantedrisk-results.txt
python3 -IB experiments/id_plantedrisk_check.py ../inputs/pr1857
git diff --exit-code -- 'experiments/id-plantedrisk-*.csv'
```
