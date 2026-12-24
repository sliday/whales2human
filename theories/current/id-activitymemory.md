# A two-second acoustic lag slightly improved worksheet presence scores

T-2277 · [#2277](https://github.com/DenisSergeevitch/whales2human/pull/2277) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Does an earlier nonoverlapping second help predict the presence of marks beyond the current waveform?

Brier error fell from 0.2308 to 0.2274 on Remote and from 0.1443 to 0.1422 on S04. An offline future comparison did slightly better on pooled seconds. **Temporal structure in annotation or recording can explain this association. No evidence of behavioral direction or memory.** Test the same prediction on held deployments with independently timed annotations.

Exploratory analysis of reused recordings. Related work [#2262](https://github.com/DenisSergeevitch/whales2human/pull/2262) · [#2266](https://github.com/DenisSergeevitch/whales2human/pull/2266) · [#2269](https://github.com/DenisSergeevitch/whales2human/pull/2269).

[Plan](../../experiments/id-activitymemory-plan.md) · [Evidence and replay](../../experiments/id-activitymemory.md)
