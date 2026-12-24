# A one-year expiry misses all 138 false names on one late recording date

T-2527 · [#2527](https://github.com/DenisSergeevitch/whales2human/pull/2527) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Does rejecting a name whose latest matching template is over 365 days old improve late precision?

Expiry reduces late precision from 23/179 to 7/147. On 2 March 2015 both proposed names were seen 320 days earlier. **All 138 errors on that day survive. Without that date the original gate scores 23/41.** Verify rejected and retained names against independently localized calls from more encounters.

Exploratory analysis of reused recordings. Related work [#2333](https://github.com/DenisSergeevitch/whales2human/pull/2333) · [#2510](https://github.com/DenisSergeevitch/whales2human/pull/2510) · [#2522](https://github.com/DenisSergeevitch/whales2human/pull/2522) · [#2523](https://github.com/DenisSergeevitch/whales2human/pull/2523).

[Plan](../../experiments/id-offerage-plan.md) · [Evidence and replay](../../experiments/id-offerage.md)
