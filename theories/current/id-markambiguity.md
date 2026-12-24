# Tied timing matches change feature windows

T-2336 · [#2336](https://github.com/DenisSergeevitch/whales2human/pull/2336) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Do equally good catalogue timing matches select the same detections for the acoustic verifier?

Of 231 clips, 64 admitted different detection sets and 28 changed the strongest autocorrelation lag. Only 44 of 84 clips for 5560 had a unique set versus 48 of 49 for 5703. **An equally supported detection can belong to a reflection or a separate pulse. Automatic timing does not resolve source identity.** Propagate alternative detections separately through training and held-date review.

Exploratory analysis of reused recordings. Related work [#1399](https://github.com/DenisSergeevitch/whales2human/pull/1399) · [#2141](https://github.com/DenisSergeevitch/whales2human/pull/2141) · [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144) · [#2221](https://github.com/DenisSergeevitch/whales2human/pull/2221) · [#2335](https://github.com/DenisSergeevitch/whales2human/pull/2335).

[Plan](../../experiments/id-markambiguity-plan.md) · [Evidence and replay](../../experiments/id-markambiguity.md)
