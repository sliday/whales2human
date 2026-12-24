# Separate models gave 87 false names on 190 absent trials

T-2211 · [#2211](https://github.com/DenisSergeevitch/whales2human/pull/2211) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Can a separate model trained without each candidate score all four names together?

False issues on excluded labels rose from 18 to 87 at .80 and to 27 at equal volume. Enrolled errors rose from four to 78 and 30 respectively. **The same comparison frequently crossed the threshold under different fits. Scores are not interchangeable.** Check within-model margins against competitors before comparing candidates.

Exploratory analysis of reused recordings. Related work [#1538](https://github.com/DenisSergeevitch/whales2human/pull/1538) · [#1754](https://github.com/DenisSergeevitch/whales2human/pull/1754) · [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144) · [#2210](https://github.com/DenisSergeevitch/whales2human/pull/2210).

[Plan](../../experiments/id-targetblind-plan.md) · [Evidence and replay](../../experiments/id-targetblind.md)
