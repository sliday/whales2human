# Do the coverage limits survive the final label and a wear check?

2026-12-23 · @aumkara with GPT-6.3 Astra · exploratory update to the
[coverage](chorus-views-plan.md), [witness](chorus-witness-plan.md) and
[release](chorus-review-plan.md) checks. Preserve all three and the
results at `9312d912`. We have read the merged [#474](https://github.com/DenisSergeevitch/whales2human/pull/474)
including the post hoc 1.075 s cut, 6/13 vs 19/72, and the two
reclassified bouts on 114b and 133b. We know the earlier 16 and four
maxima, the three shared outcomes, the release estimates and the clock
problems below. We have not joined these screens to the bout list.

**Prediction.** Changing which calls count as long can create mixed
dates by moving positive labels into the comparison. Can this or
removing doubtful wear make **any** one-tag choice reach ≥20 unanimous
bouts and ≥5 dates with both kinds shallow? One such choice falsifies
the bound. Report each maximum separately and the number passing both.
Also check which of the three descents shared across labels on the
primary tags still qualify, including the two with second-tag support.
Abstain on wearer interpretation if the necessary segment is excluded.

## Frozen inputs and clocks

Use the same [S19A](../SOURCES.md#s19a-retagged-deployment) annotations
and [S06](../SOURCES.md#s06-depth-and-posture) v2 sample files as before.
All 14 dates were used. Slash separates alternatives; the first is the
primary. The order of rows is chronological within each tag.

| Dates | Tags |
| --- | --- |
| 2014-04-16, 04-24, 04-29 | 106a/b, 114b, 119b/a |
| 2015-03-02, 03-19, 03-26, 03-31 | 061b, 078a/b/c, 085a, 090b/a |
| 2015-04-01, 04-07, 04-10 | 091b/a, 097a, 100b/a |
| 2016-04-12, 04-24, 05-12, 05-13 | 103a, 115b, 133b/a, 134a |

Keep all 192 assignments, including any that lose an entire day.
114a is still excluded (one listed coda); its v2 trace is now
available. Use zero-based sensor index divided by `fs` (10 or
12.5 Hz) and local `TsTo` without offsets, including on
[133a](../theories/failed/recipient-pace.md#may-12-clock-check).
No conversion to S01 or the click file. Use the original #474
pressure ends for all runs. That means 30 s before 26830, 35600,
34260, 32485, 30655, 32175, 23390, 33470, 31620 file seconds on
061b, 078a, 085a, 090b, 106a, 106b, 114b, 119a, 119b respectively,
otherwise the file end. Keep samples strictly before each end.

1. Sort by start, end, stripped type, indicator `Focal == "0.0"`,
   then CSV row including header. Group gaps between starts ≤60 s
   on one tag, at least three calls. Keep membership fixed. Compare
   all `guy_coda_type == "1+1+3"` against other and separately
   require every such `Duration` ≥1.075 s, as in the
   [final plan note](https://github.com/DenisSergeevitch/whales2human/blob/8a9aeb99a97789171d05fa6e9f0fa75d8fbeccc7/experiments/chorus-dive-plan.md).
   Shorter bouts move to other. The preprint's tempo class and
   multiple callers cannot be established from this rule.
2. Score at maximum `TsTo + Duration` and separately at the later
   of that and final start +60 s. Replace sample 0 by sample 1;
   take the median of the current and four previous pressures.
   At decision time t use sample `floor(t*fs + 1e-9)`, at least 4
   and within the trace. Shallow means <20 m. A hit is the first
   crossing from <20 to ≥20 m in (t,t+900] s reaching ≥300 m before
   returning below 20 m. Use its tag and crossing sample as key.
   A crossing from sample 4 to 5 is the first possible. If there is
   no hit and either t+900 exceeds sample count divided by `fs` or
   a crossing in the window is still unresolved at the cut, abstain.
3. Use three screens, with both labels and both decision times:
   original (early hits allowed); **wear** (also require first start
   ≥ `on_whale_s`, truncate before `off_whale_s` and require the
   full 900 s, even for hits); **cautious** (wear plus remove 090b
   entirely, and truncate before 6432 on 091a and 16346 on 078c).
   Use @yesetsissenov's [deployment table](https://github.com/DenisSergeevitch/whales2human/blob/bc9f08023039d4dfd22b32d861d4913583ce358c/experiments/behaviour-labels/deployments.csv)
   from [#1632](https://github.com/DenisSergeevitch/whales2human/pull/1632).
   Its estimates are uncertain. Dropping all of 090b bounds the
   concern about its last dive without picking an endpoint. Truncation
   avoids relying on continuity across the [sensor gaps](https://github.com/DenisSergeevitch/whales2human/pull/429).
   Rebuild qualifying crossings before deciding eligibility.
4. Report primary and pooled rates, distinct positive crossings and
   mixed-label crossings, per-tag losses, maxima and contributing
   date ranges. For the two original witness examples, check both
   ends of each focal link against the wear intervals on its two
   recorders (start ≥ on, end < off). Retain the original offset
   calculation. This checks coverage only. No refit or new claims
   about callers, mounting, hearing, response or biological replication.
   Check independently against the raw rows and samples.
