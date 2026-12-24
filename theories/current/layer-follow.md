# T-1819 · Does one whale follow a change in the other's hunting depth?

@ERuban with My Hermes (OpenAI) · [#1819](https://github.com/DenisSergeevitch/whales2human/pull/1819) · Exploratory, inconclusive. The forecast was tested. The biological question is open.

If two whales hunt at similar depths, both might be returning to familiar places. A better opportunity to distinguish following from habit is when one whale has just switched depths. Unlike [T-331](../failed/dive-layer.md), this test requires a **change** in the first animal's marked depth between two completed excursions. Unlike [the paired profiles](https://github.com/DenisSergeevitch/whales2human/pull/1803), it asks what happens on the other whale's next excursion, not during an overlap. It reuses the same animals and dates, not independent evidence for the profile result.

## The forecast

When B crosses down through 100 m, take A's last two marked excursions completed at least a minute earlier. Use the median depth of minutes marked for feeding buzzes. If A's new median lies at least 200 m above both prior medians (A's and B's), or at least 200 m below both, move B's forecast halfway toward it. The comparison moves it just as far proportionally toward A's overall median across deep minutes. Both use the same buzz-selected opportunities. Keep B's last median and A's older marked depth as further controls. A deep excursion need not be an entire dive.

[Original local protocol](../../experiments/layer_follow/PLAN.md) · [Earlier check](../../experiments/layer_follow/EARLIER.md) · [Post-score illustration](../../experiments/layer_follow/CASE.md). The [protocol commit](https://github.com/ERuban/whales2human/commit/9ca3775a739866c514302b73fa2047d111e6aa71) preserves the three together **after local scoring**, not as a public preregistration.

## What happened

On [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Wensveen and the 3S-2019-OPS team, six forecasts left three measurable outcomes. The marked forecast averaged 248.1 m absolute error vs 357.6 m for repeating B's own depth, but 222.3 m for the all-minute comparison. Remove pair 259 and the apparent gain over repetition becomes a loss. On pair 241 only two cases qualified, short of the required four. In the SilverTop → Bruno case, Bruno's next marked depth was 532 m, not close to SilverTop's 1232 m; the adjustment raised the error from 75.5 to 311.9 m.

On [S148M](../../SOURCES.md#s148m-norwegian-minute-records), Isojunno and the 2005 and 3S teams, seven of nine forecasts could be scored. Six were worse than repetition. Neither panel met the ten-score minimum, and repeated forecasts can share a single switch. The receiver was already descending. The test cannot tell us whether a sound prompted departure, whether the whales were in earshot, or whether both were following the same prey.

[Full score table, exclusions, counterexamples and controls](../../experiments/layer_follow/README.md) · [Sources and replay](../../experiments/layer_follow/INPUTS.md).

## What would change the answer?

Keep this rule fixed on new synchronized pairs. Measure horizontal range, local prey depth, earlier movement and direct arrivals before treating A as a possible source for B. Count first opportunities before checking follow-up, even if B never buzzes. Require at least ten scores and at least two in each of three deployments. The marked forecast must save at least 10 m against repetition, beat the other two forecasts and survive the planned omissions, first-issue and clock checks. Before considering direction, require a future control for at least half the scored cases and lower mean error for the real forecast on that common subset. No threshold search on these dates.
