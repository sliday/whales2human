# Post hoc checks on the eighth peak

[Plan 50e283475](id-eighthpeak-controls-plan.md) after the [main
analysis](id-eighthpeak.md) · [Held-out scores](id-eighthpeak-controls-decisions.csv) ·
[All counts, date omissions and small subsets](id-eighthpeak-controls-summary.csv).

**The Brier reduction survives adding interval duration and restricting
evaluation to windows without extra worksheet entries.** All training
remains on every annotated window in the opposite panel. The restricted
test uses the [#2248](https://github.com/DenisSergeevitch/whales2human/pull/2248)
extra count including the 2 ms matching allowance. This uses privileged
information and cannot be a deployment filter.

| Test windows | Duration | Duration + contrast | Add gap to both | Gap alone | Contrast + gap |
|---|---:|---:|---:|---:|---:|
| Remote 391 |.2706|.2453|.1771|.1512|.1716|
| Remote 306 without extras |.2786|.2864|.2048|.1705|.1979|
| S04 146 |.2854|.2197|.1495|.1032|.1415|
| S04 113 without extras |.3275|.1647|.1176|.1073|.1134|

Adding gap to duration and contrast lowers Brier error by at least
.0456 after each date omission retaining 20 windows or more. S04 has
only one such omission per panel. The gap-only diagnostic has lower
error than the planned two-feature model here. Average contrast differs
sharply between panels (252 vs 3918), a possible transfer problem.
This comparison arose after inspecting the original results and needs
a fresh test before selecting a model.

## Exact fraction at half the issued volume

Use the original grouping score alone or multiplied by predicted
completeness. Reallocate within day after restricting evaluation.
Entries give exact worksheet matches per kept proposal by weight.

| Test | Kept | Score alone | × contrast + gap model | × gap-only model | × duration + contrast + gap model |
|---|---:|---:|---:|---:|---:|
| Remote |118.5|44.7%|51.1%|51.9%|48.5%|
| Remote without extras |94|51.6%|58.0%|58.0%|54.8%|
| S04 |28.5|59.6%|63.2%|70.2%|63.2%|
| S04 without extras |22.5|77.8%|80.0%|77.8%|80.0%|

The gap-only ranking ties the grouping score on S04 without extras
despite lower Brier error for completeness. Products are ranking
heuristics. Unmarked activity may remain within the restricted windows.

For replay after the main study save [#2248 windows](https://github.com/alitsvin/whales2human/blob/af6ccdfdfb5263655e527c6b3bf60d1d79c0f790/experiments/id-markcompetition-windows.csv)
under ../inputs. Refit by Newton steps, confirming original forecasts
within 1e-7 and keeping the original predictions.

```sh
set -eo pipefail
python3 -IB experiments/id_eighthpeak_controls.py ../inputs/id-markcompetition-windows.csv | cmp - experiments/id-eighthpeak-controls-results.txt
git diff --exit-code -- 'experiments/id-eighthpeak-controls-*.csv'
```
