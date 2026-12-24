# Switching stereo channels changes 17 of 172 profile-based name predictions

T-2535 · [#2535](https://github.com/DenisSergeevitch/whales2human/pull/2535) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Does switching stereo channels preserve the predicted name at fixed click centers?

On 172 matched March 2015 crops, swapping channels changed five full and 17 profile winners. Each model changed one threshold decision. **Channel invariance fails. True sources are unverified.** Test repeated independently localized calls on held-out days.

Exploratory analysis of reused recordings. Related work [#1399](https://github.com/DenisSergeevitch/whales2human/pull/1399) · [#1535](https://github.com/DenisSergeevitch/whales2human/pull/1535) · [#2130](https://github.com/DenisSergeevitch/whales2human/pull/2130) · [#2534](https://github.com/DenisSergeevitch/whales2human/pull/2534).

[Plan](../../experiments/id-audiochannel-plan.md) · [Evidence and replay](../../experiments/id-audiochannel.md)
