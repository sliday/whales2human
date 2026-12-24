# How much click displacement can the U 5R1 assignments tolerate?

[Plan 51f12a8bb](id-pairprecision-plan.md) · [Code](id_pairprecision.py) · [Stored grids](id-pairprecision-grid.csv) · [Cells](id-pairprecision-cells.csv) · [Days and totals](id-pairprecision-summary.csv)

At **±0.5 ms per click**, even allowing the earlier templates to move, 1,701 of 1,914 U 5R1 paired assignments must keep their decision. This includes 86 errors. Equal-date accuracy stays between 85.42% and 95.96% under the model. Holding the templates fixed would leave only 107 unresolved instead of 213. At ±1 ms the lower bound is 68.24% overall but only 29.39% when the 5562/6058 pair is removed. The other two comparisons share one date pair.

| Radius per click | U 5R1 stable /1,914 | U accuracy bounds | 1+1+3 stable /7,807 | 1+1+3 accuracy bounds |
|---|---:|---:|---:|---:|
|0|1,914|94.02%|7,807|61.94%|
|0.05 ms|1,892|93.75–94.26%|7,664|61.33–63.09%|
|0.10 ms|1,875|93.54–94.46%|7,544|59.11–63.62%|
|0.50 ms|1,701|85.42–95.96%|6,532|48.00–70.95%|
|1 ms|1,300|68.24–98.73%|5,388|39.17–77.03%|
|2 ms|65|6.19–100%|3,511|24.93–86.93%|

The counts reuse 113 and 474 calls. Accuracy averages comparisons within cell, cells within late day and late days equally. Bounds apply to any shared realization across all uses. Their extremes may be unattainable together. F and J supply 1+1+3, so type and unit differ. The assignments require one late call per known name and fixed annotations.

## What was measured

[Gero, Whitehead and Rendell](../SOURCES.md#s24g-identity-cues) define onset-to-onset intervals. Their local supplement rsos150372supp1.docx reports 44.1 kHz recording in 2005 and 48 kHz in 2007–10, manual coda marking by SG and software timing in Rainbow Click. Neither local document supplies a validated bound on click onset error. The 0.05 and 0.1 ms attribution criteria concern pulses within clicks. The 1 ms repertoire comparison scale also serves a different purpose. All active workbook intervals lie on a 0.1 ms grid. Of the 452 U 5R1 gaps, 408 have fractional milliseconds. The grid and sampling period cannot establish measurement accuracy.

## Why the bounds hold

For gap i use its stored length plus displacement of click i+1 minus displacement of click i. The denominator changes only with the first and last clicks. It stays positive, so each normalized share reaches its extrema at vertices of the five-dimensional box by monotonicity in each variable separately. Enumerate 32 vertices. Use integer microseconds and round share intervals outward to 15 decimals. Propagate bounds through means and twice the dot product of the two caller differences. Correct calls require the whole margin above 1e−12 and errors below −1e−12. All zero-radius scores reproduce contextpairs. Independent coordinate bounds discard dependence conservatively. Unresolved decisions could still be stable. Timing perturbations cannot address source mistakes or missing clicks.

Use the included contextpairs script and put the [paper XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC4736920.1/PMC4736920.1.xml) and [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC4736920.1/rsos150372supp1.docx) in `../inputs/S24G/` next to the workbook. The script verifies both hashes.

```sh
python3 -IB experiments/id_pairprecision.py ../inputs experiments/id_contextpairs.py
git diff --exit-code -- 'experiments/id-pairprecision-*.csv'
```
