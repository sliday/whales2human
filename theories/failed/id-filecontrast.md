# File centering improved peak contrast transfer but lost to gap alone on Remote

T-2269 · [#2269](https://github.com/DenisSergeevitch/whales2human/pull/2269) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Does subtracting the median peak contrast of the current file help identify seconds with worksheet entries?

Centering improved combined Brier error from 0.322 to 0.248 on Remote and from 0.126 to 0.119 on S04. Gap alone scored 0.231 on Remote. **This offline procedure uses the whole recording. Centering performed worse on files with a majority of marked seconds.** Compare prior nonoverlapping seconds with shuffled history within each recording.

Exploratory analysis of reused recordings. Related work [#2262](https://github.com/DenisSergeevitch/whales2human/pull/2262) · [#2266](https://github.com/DenisSergeevitch/whales2human/pull/2266).

[Plan](../../experiments/id-filecontrast-plan.md) · [Evidence and replay](../../experiments/id-filecontrast.md)
