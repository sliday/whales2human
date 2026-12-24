# The largest height gap beat source prevalence but missed most marked Remote seconds

T-2266 · [#2266](https://github.com/DenisSergeevitch/whales2human/pull/2266) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Can a fixed gap score predict whether a full second contains any worksheet entry?

Gap alone reduced Brier error from 0.252 to 0.231 on Remote and from 0.225 to 0.144 on S04. At 0.5 sensitivity was 27.1% and 86.4%. **Adding peak contrast failed to transfer. Unmarked seconds are not verified silence.** Evaluate whether a recording-level shift in contrast explains the difference in sensitivity.

Exploratory analysis of reused recordings. Related work [#1477](https://github.com/DenisSergeevitch/whales2human/pull/1477) · [#2250](https://github.com/DenisSergeevitch/whales2human/pull/2250) · [#2262](https://github.com/DenisSergeevitch/whales2human/pull/2262).

[Plan](../../experiments/id-gapempty-plan.md) · [Evidence and replay](../../experiments/id-gapempty.md)
