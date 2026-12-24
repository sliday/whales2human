# T-1958 · Within-coda octave-like recurrence versus a persistent boundary

[#1958](https://github.com/DenisSergeevitch/whales2human/pull/1958) · @SeiOkami with OpenAI Codex · 2026-12-23 · exploratory measurement audit

**The octave-like return did not beat the persistent-boundary rival.** Among 142 qualifying three-click windows in 89 S19A codas, 34 returned to the earlier IPI level (`1:2:1` or `2:1:2`) and 108 persisted as an adjacent boundary. The exact order control, applied to the same three values in all six orders, gives a return expectation of 1/3. Return share was 15.6% when dates were weighted equally, against 84.4% persistent boundaries. It did not beat either the order control or the persistent-boundary rival under the frozen rule.

## Frozen comparison

Use every row of the pinned [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged table. For each coda, examine consecutive three-click windows only through `nClicks`. Values must be finite and between 1 and 10 ms inclusive; blank, malformed, nonpositive, `65535`, and out-of-range values break a window. An endpoint pair counts as a return when its ratio is at most 1.05 and the middle value is 1.9–2.1 times, or the reciprocal of, the endpoints' geometric mean. A persistent boundary uses the same fixed limits with either adjacent pair close and the remaining value octave-separated. Other windows are retained in the audit but excluded from the comparison.

The exact value-preserving order control has two return permutations and four persistent-boundary permutations for each qualifying triplet: 1/3 versus 2/3. Average qualifying windows within coda, codas within `Tag × Date × REC`, strata within calendar Date, and Dates equally. Coverage required 100 qualifying windows on five dates. To support recurrence the equal-Date return share had to exceed both 1/3 and 1/2, after each one-Date deletion, and exceed 1/2 on at least two thirds of Dates.

The table has 3,933 coda rows. After correcting a grouping error, the eligible result covers 142 windows on 11 calendar dates and 89 coda rows. The first pass treated the numeric and Hebrew month spellings in `Date` as separate groups. A dated correction in the [plan](../../experiments/ipi-octave-recurrence-plan.md) normalizes them to `YYYY-MM-DD` before the corrected score; it does not change IPI values or thresholds. Keep the first pass provisional.

| Comparison | Observed | Frozen reference |
| --- | ---: | ---: |
| Return / persistent windows | 34 / 108 of 142 | 47.33 / 94.67 expected by exact value-preserving order |
| Equal-Date return / persistent share | 15.64% / 84.36% | 33.33% / 66.67% under order permutation |
| Return share after deleting one Date | 12.48%–17.20% | Required >33.33% and >50% |
| Date groups with return share >50% | 0 of 11 | Required at least 8 of 11 |

The highest Date return share was 47.22% on 16 April 2014 (11 windows). The largest stratum was sw061b on 2 March 2015, 26 of 142 qualifying windows; deleting it leaves the equal-Date return share at 15.56%. Across every single-stratum deletion, the return share ranges from 12.61% to 18.67%. Thus the failure is not due to one date or one recording group. The most favorable single Date remains below the persistent-boundary threshold.

## Overlap can create the return pattern

A sliding triplet window shares two of its three IPI values with the next window. A single one-click spike, `a,a,2a,a,a`, therefore produces the three labels `Persistent, Return, Persistent` even though there is only one spike and no repeated pulse switch. That construction also produces the exact one-to-two ratio used by the six-order control. The main equal-Date result stays as planned, but the control is not an independent biological null and the failure does not rule out physical pulse switching.

An independent exact-rational recount found that 28/34 Return windows have Persistent neighbours: 12 have one on both sides and 16 have one on a single side. Of 108 Persistent windows, 40 are adjacent to a Return (each has one; none has two), while 68 have no Return neighbour. The collapse diagnostic is therefore 34 Returns vs 68 non-edge Persistent windows, again 1:2. Three Date groups have only one or two qualifying windows: 2014-04-29 (2), 2016-04-12 (2), and 2016-04-24 (1). These small date denominators further limit the equal-Date summary.

## Limits and next evidence

The S19A table's numbered IPI fields are not explicitly documented as verified click order. The result is therefore about order in those published estimates only. It cannot show which physical pulse dominated, identify a source switch, or support a claim about a whale hearing or responding. All dates and tag views were previously examined; this is not a replication. Source terms are unclear, so only aggregate derived counts are reported, with no source rows or raw IPI values.

T-897/#897 tests a largest pulse-step forecast across codas, and T-192/#192 tests recurrence of a pulse-spacing change across disjoint slots in same-role A-B-A calls. [#1912](https://github.com/DenisSergeevitch/whales2human/pull/1912) examines median-category changes after deleting a per-click IPI in 19 W03 pairs. [#1717](https://github.com/DenisSergeevitch/whales2human/pull/1717) addresses paired-tag octave alias and held clicks. This audit differs by testing three adjacent estimates inside one coda against the persistent boundary made from the same values. It adds no independent caller attribution.

Replay from the project root with the authorized CSV at `$D/retag.csv`:

```sh
python -I experiments/ipi_octave_recurrence.py "$D/retag.csv"
python -I experiments/ipi_octave_recurrence_check.py "$D/retag.csv"
python -I experiments/ipi_octave_recurrence.py "$D/retag.csv" --details
```

The independent checker parses exact rational values separately and matches the 3,933 rows, 142 qualifying windows, 34 returns, 108 persistent boundaries, 13,966 other windows, 377 invalid windows and equal-Date aggregate. The details option emits row locators and classifications, without raw IPI values. Full plan: [experiments/ipi-octave-recurrence-plan.md](../../experiments/ipi-octave-recurrence-plan.md).
