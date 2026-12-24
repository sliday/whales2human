# Several voices did not precede a listener's dive, but the test could see only a large effect

**Retired as frozen, with a design lesson.** Meerkats move off once about three group members have given move calls (Bousquet, Sumpter & Manser 2011, [doi:10.1098/rspb.2010.1739](https://doi.org/10.1098/rspb.2010.1739)). We asked whether a sperm whale at the surface dives sooner after hearing at least two *distinct* other whales (told apart by their pulse intervals) in the last two minutes. Over 21 tags and 232 surface intervals, none of the 21 such moments was followed by a dive to 30 m within two minutes. The listener's own matched moments predicted 0.67. Under the frozen rule that is a **failed prediction with low sensitivity**: the outcome is rare at the moments the rule picks, so the test could have passed only with a large excess.

## What we tested

The [plan](../../experiments/voice-quorum-plan.md) was frozen in commit `f7fb0d9` (kept on the fork under the tag `archive/voice-quorum-pre-takeover`), before any departure was computed against voices. The frozen plan cites the coda table as S22; that ledger entry is now [S19A](../../SOURCES.md#s19a-retagged-deployment), the same file. **Exploratory:** every encounter here was already examined in earlier work, so this is a test on reused recordings, not new evidence. For every tag in [S19A](../../SOURCES.md#s19a-retagged-deployment) with a 10 Hz [S06](../../SOURCES.md#s06-depth-and-posture) sensor file (15 of 27 files used here for the first time):

- **Candidate moments.** Every 10 s in surface intervals (≤ 10 m for ≥ 60 s), with the listener not already tilted down or descending.
- **Cue.** The first moment per interval with at least 2 distinct other voices in the previous 120 s. Voices are pulse-interval clusters 0.10 ms apart, excluding codas that sound like the wearer ([#71](https://github.com/DenisSergeevitch/whales2human/pull/71)).
- **Outcome.** Depth reaches 30 m within 120 s.
- **Comparison.** Moments of the same tag in the same stratum with at most one voice. Strata: time since surfacing, own recent coda, recent stroking ([#106](https://github.com/DenisSergeevitch/whales2human/pull/106)).
- **Placebo.** The voices were heard 2–4 minutes earlier, not recently.

| | Cues | Dives observed / expected | p |
| --- | ---: | --- | ---: |
| Quorum (≥ 2 voices in the last 2 min) | 21 | 0 / 0.67 | 1.00 |
| Placebo (voices 2–4 min earlier only) | 21 | 0 / 0.35 | 1.00 |

A further 21 quorum moments abstained: their stratum had fewer than 20 comparison moments. 161 of 207 surface intervals had no annotated other voice. That is not silence: annotation is often missing while a tag is shallower than 1 m ([T-1487](../current/deaf-surface.md)). A second implementation written only from the plan reproduced every number.

**Counts.** The script runs all 21 tags and finds 232 surface intervals. Three tags (sw078b, sw114a and sw115b) have no wearer pulse signature; without them there are 18 tags and 207 intervals, the figure in earlier drafts. Excluding them changes no cue. The 21 cues are concentrated: 9 come from 2015-03-31, only 4 fall on dates from 2015-04-01 on, and 13 fall at the first grid point of a surface interval.

## Why this says little

- **The outcome is rare where the cues fall.** Quorum moments come early, often within two minutes of surfacing, because voices heard while coming up still count. Dives come at the end of a surface interval. At the cue moments the matched base rate was 0.032. Even a real effect would have needed at least 3 dives out of 21 (4.5 times the base rate) to reach p < 0.05. This power calculation was added after the result.
- **Two tags lose most of their surface moments to the pitch rule.** sw114b and sw106a fail the pitch > −20° rule at most surface grid points. The cause may be tag orientation.
- **Missing annotation near the surface.** The S19A table often lacks codas while a tag is above 1 m ([T-1487](../current/deaf-surface.md)). In the maintainer's recount at review, between each tag's first and last time below 20 m, other-whale codas are listed at 0.03 per minute above 1 m against 1.1 per minute at 1 to 10 m. In 43% of the comparison moments for the 21 cues the tag spent most of the previous two minutes above 1 m. Cues that fall early in a surface interval may therefore partly reflect where annotation exists, not where whales called. The failed verdict stands, but the voice counts here are counts of annotated voices.
- **Not a bound.** At least 3 dives among the 21 cues (observed-to-expected about 4.5) would have been needed to pass. That is a pass threshold, not a confidence bound on the effect. Cues share dates and whales, so no simple bound is offered. Read the zero as a failed prediction with low sensitivity, not as evidence of no effect.
- **The same test on meerkats** (23 December 2026, [#2406](https://github.com/DenisSergeevitch/whales2human/pull/2406)). With 21 cases it notices the link between [move calls and leaving in meerkats](../current/meerkat-control.md), 1.5 times the expected number, in 11.5% of studies at 15 m and 4.2% at 30 m. The prediction stays failed, and the zero says little about a link of that size. For something as rare as these dives it would take about 1,000 independent cases, or 300 for a ratio of 2.

## Next test

Anchor on the *dive*, not the call, following Quick & Janik (2012, *Proc R Soc B*, [doi:10.1098/rspb.2011.2537](https://doi.org/10.1098/rspb.2011.2537)). For each surface interval that ends in a dive, compare the number of distinct voices heard in the last 2 minutes before fluke-up with the same-length window at matched times earlier in the interval, and in intervals of the same length that end without a dive. That puts every dive in the sample instead of waiting for rare dives after a cue. It would inherit the same surface bias, so it must either use only segments with documented annotation coverage or exclude time above 1 m from every window. Freeze it before looking.

[Plan](../../experiments/voice-quorum-plan.md) · [Replay](../../experiments/README.md#voice-quorum) · [T01](../current/dive-intention.md) · [Log](../../LOG.md)
