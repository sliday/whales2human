# Updating reference clips while freezing the model

T-2146 · [#2146](https://github.com/DenisSergeevitch/whales2human/pull/2146) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Does keeping the old scorer reduce false assignments after updating the gallery?

On 115 missing queries the frozen scorer made 29 errors versus 20 with refitting. At matched volume it made 17 versus 13. **Freezing also failed on the initial-to-final outsider comparison.** Check transfer using independently assigned source labels.

Exploratory analysis of reused recordings. Related work [#1538](https://github.com/DenisSergeevitch/whales2human/pull/1538) · [#2143](https://github.com/DenisSergeevitch/whales2human/pull/2143).

[Plan](../../experiments/id-frozenupdate-plan.md) · [Evidence and replay](../../experiments/id-frozenupdate.md)
