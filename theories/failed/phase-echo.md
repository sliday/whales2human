# Does the second voice follow an unexpected change in pace?

T02 · 2026-12-23 · @ERuban · [#2204](https://github.com/DenisSergeevitch/whales2human/pull/2204) · My Hermes · **Failed, exploratory**

The earlier voice makes a short gap and a long one. Would the other voice wait longer if the long gap came last? At the third marked click of the later voice we predicted its next full interval. We kept the earlier voice's gap lengths, endpoint and overall pace in the comparison, then added only their order relative to what was usual in similar openings. This is a different question from [moving toward the last interval](follow-gap.md).

[The rule](../../experiments/phase-echo/plan.md) needed to save at least 1 ms and beat simpler forecasts. On [59 of 60 later decisions in five groups](../../experiments/phase-echo/scores.txt), mean absolute error fell from 10.158 to 9.901 ms. The later voice alone gave **9.839 ms**. One fourth click was unavailable. Of the 59, 26 improved, 29 worsened and four tied against the shared forecast. The largest cost of the update came at rows 3779–3780: it moved 77.434 ms up to 80.918 ms when the observed interval was only 67.530 ms. Omitting 115b left just 0.016 ms average saving. Even a [common scale chosen after seeing the answers](../../experiments/phase-echo/scope.txt) could save only 0.551 ms.

A [separate stress test](../../experiments/phase-echo/README.md#a-one-mark-counterexample) explains why a comparison with rearranged clicks needs a timing tolerance. Requiring every click to keep its rank cut 24 possible assignments to 12. Moving one interior timestamp 36 µs earlier admitted all 24 and reversed the comparison with their average, not the forecast verdict. Requiring the same near contacts prevented that switch. This is a deliberate edit, not a measured error or response time.

[Shifting entire calls](../../experiments/phase-echo/README.md#what-if-only-the-displayed-starts-are-rounded) instead of an interior mark gives the same reversal under a conditional rounding model. The same printed starts allow either order. The nine settings leave all 60 decisions and all available answers unchanged.

[Sources, reused dates and replay](../../experiments/phase-echo/README.md#inputs) · [Open question](../current/shared-rhythm.md#when-two-rows-share-a-pulse-spacing). Neither local role identifies a listener. New synchronized channels would need to distinguish two direct arrivals from one duplicated mark or an echo before attributing a response.
