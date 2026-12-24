# One completeness model missed the prevalence benchmark on a stereo tag

T-2259 · [#2259](https://github.com/DenisSergeevitch/whales2human/pull/2259) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Do both peak gap models transfer to a 2015 stereo recording?

The Remote model improved from 0.384 to 0.264 Brier error but still lost to a constant at 0.247. The S04 model improved from 0.300 to 0.163. **Both channels captured one deployment on a single date. The test predates both training panels.** Test the gap alone across independent deployments with annotated search intervals.

Exploratory analysis of reused recordings. Related work [#914](https://github.com/DenisSergeevitch/whales2human/pull/914) · [#2169](https://github.com/DenisSergeevitch/whales2human/pull/2169) · [#2255](https://github.com/DenisSergeevitch/whales2human/pull/2255).

[Plan](../../experiments/id-eighthtag-plan.md) · [Evidence and replay](../../experiments/id-eighthtag.md)
