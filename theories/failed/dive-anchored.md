# Calls were not more common just before a dive

**Retired as a test of A for these tags.** We anchored on every dive instead of every call (Quick & Janik 2012, *Proc R Soc B*, [doi:10.1098/rspb.2011.2537](https://doi.org/10.1098/rspb.2011.2537)). For each surface stay that ended in a dive to 30 m, we counted the distinct other voices heard in the last 2 minutes. That was compared with the same stretch of surface time in other stays on the same tag that continued at least 2 more minutes. **The pre-dive windows held no more voices than the matched windows** (78 dives, S = +3.2, upper p = 0.27, lower p = 0.78). The positive sum comes from one dive.

## Result

The [plan](../../experiments/dive-anchored-plan.md) was frozen in commit [`557fc16e`](https://github.com/siriusfreak/whales2human/commit/557fc16ef), before the script (`4f7901eb`) and before any voice count around a dive; both are kept on the fork under the tag `archive/dive-anchored-pre-takeover`. **Exploratory for these encounters:** every recording here was already examined in earlier work, and 24 of the 78 dives fall on dates from 2015-04-01 on, which were already scored. Tags, voices and the usable record are as in [#128](https://github.com/DenisSergeevitch/whales2human/pull/128); the script carries its own copy of that tag list and voice rule.

| | Pre-dive windows | Matched windows (expected) | p (upper / lower) |
| --- | ---: | ---: | --- |
| Distinct other voices | 12 | 8.77 | 0.27 / 0.78 |
| Any other voice (0/1) | 2 of 78 | 2.75 | 0.83 / 0.44 |
| Wearer's own codas (descriptive, post hoc) | 5 codas, in 1 of 78 windows | 27.18 (0.35 per window, over the same 78 dives) | lower p 0.084 |

- **Dives.** 141 surface stays of at least 3 minutes ended in a dive. 63 abstained for lack of 2 longer matched stays. In 67 of the 78 scored dives no other voice is annotated in the pre-dive window or any matched window, so only 11 dives can move the score.
- **By date.** Of 10 dates with at least 3 dives, the sum is positive on 1 and negative on 4.
- **Driver.** The positive total comes from one dive on sw061b (2 March 2015), with 47 codas in its last 2 minutes. Without that tag, S = −2.4. Without the tag with the most dives, as the plan asks (sw078c, 9 dives): S = +3.23, upper p 0.28.
- **Verdict:** **B** under the frozen rule (no excess beyond time at the surface). This is a **low-sensitivity null**, not support for the surface-clock explanation: annotated calls precede only 2 of 78 dives, and nearly every matched window is empty.
- **Dive accounting.** This implementation scores 78 dives. The second implementation, written only from the plans, scored 72, because it dropped the three tags without a voice signature (sw078b, sw114a, sw115b, 6 dives, all with zero voices in both windows). Both give S = +3.23 and the same verdict.

## What this does and does not show

- **Shown.** Distinct voices in the coda annotation are no more common in the 2 minutes before a dive than at the same surface time in stays that continued.
- **Not shown.** That whales are silent before diving. The coda table is an annotation, and a missing annotation is not silence. Calls in the last 2 minutes were annotated before only 2 of 78 dives, so the test sees almost nothing in either window.
- **A hint, not a result.** The wearer's own codas were rarer before its dives than at matched times. This is descriptive and was added after the planned result (5 codas against 27.18 expected, lower p 0.084, printed by the script as `DESCRIPTIVE`). It needs its own frozen test.
- **Bearing on #128.** Together with [#128](https://github.com/DenisSergeevitch/whales2human/pull/128), neither a call-anchored nor a dive-anchored design finds that several voices precede departure in these annotations.

**Next test.** Measure coding coverage first: when were the tag audio files annotated? Then repeat the dive-anchored count only in segments with documented annotation, or with an automatic coda detector (Gubnitsky et al. 2025) run on raw tag audio.

[Plan](../../experiments/dive-anchored-plan.md) · [Replay](../../experiments/README.md#dive-anchored-voices) · [Quorum test (#128)](https://github.com/siriusfreak/whales2human/blob/308143000/theories/failed/voice-quorum.md) · [T01](../current/dive-intention.md) · [Log](../../LOG.md)
