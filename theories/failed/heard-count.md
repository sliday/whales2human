# T-896 · Does the coda a wearer just heard predict what it clicks next?

[PR #896](https://github.com/DenisSergeevitch/whales2human/pull/896) · @maxoon-netizen · 2026-12-21 · exploratory reanalysis · [frozen plan](../../experiments/omnibus-form-plan.md) · [reproduce](../../experiments/README.md#heard-coda-and-next-count)

**No. The heard coda made the forecast of the wearer's next click count worse. Once the overfitting was reduced, a coda the wearer had not yet heard did better.**

- Adding the latest complete coda from another voice to the wearer's own history changed the held-out score by **−0.140 bits per wearer coda**. It was positive on 2 of 7 dates, and the planned minimum was +0.02. 188 of 200 within-recording circular shifts of the other voices did at least as well (share 0.940). The frozen verdict is **fails**.
- The **placebo**, the next other-voice coda that starts *after* the wearer's coda and so cannot have been heard, scored −0.167. At the frozen penalty it scored slightly worse than the heard coda. At every stronger penalty in the post hoc check below, it scored better. So what little the other voices share with the wearer's choice is not specific to something just heard. It may come from shared repertoire or bout state, or from the other whale responding to the wearer's coda, since the placebo coda starts after it (wording corrected 2026-12-22 after review; it first named only shared repertoire or bout state).
- The reused later dates agree: −0.031, positive on 2 of 7.

*Later check, 2026-12-22:* the same test [misses people talking](../current/human-control.md) in 100 of 100 samples of this size. It can detect strong copying. With copies planted in these recordings, on the same 991 gaps and with the other voices shifted in time, it found them in 0 of 20 samples when 30% of the heard codas were copied, in 10 of 20 at 60% and in 18 of 20 at 70%. So its failure here excludes only copying of about 70% or more, as @yesetsissenov found in review, not a message.

## For someone new to whales

Sperm whale codas come in types, and the simplest label is the number of clicks. Here 807 of the 991 wearer codas had five clicks. A tag on one whale (the "wearer") records its own codas and those of nearby whales. If whales answer or echo each other, the coda the wearer just heard should help predict which type it makes next. Earlier tests checked fixed rules such as "copy the count" ([T-15](count-copy.md)) or "switch when the other switched" ([T-135](type-switch.md)). This test let one model family learn a broad relationship between the heard coda and the wearer's next coda, including copying, avoiding or a regular transition. The question was whether that adds anything to the wearer's own history.

## Design (frozen before scoring)

- **Data:** [S19A](../../SOURCES.md#s19a-retagged-deployment) Dominica retagged table with the source authors' `Focal` flag. Primary: the 7 development dates (13 tags), with one date left out per fold. Secondary: 6 spent later dates and sw103a, scored once.
- **Opportunity:** each wearer coda whose previous wearer coda in the same recording ended 0–30 s earlier. That gives 991 (18 longer gaps excluded). These are the same gaps as T-866.
- **Heard cue:** the latest other-voice coda that **ended** after the wearer's previous coda and before the new one started. 406 opportunities had one and 585 did not.
- **Target:** the click-count class of the wearer's next coda (≤3 / 4 / 5 / 6 / 7 / ≥8: 5 / 30 / 807 / 49 / 14 / 86).
- **Models:** multinomial logistic, with L2 penalty 1 on standardised features. M0 uses the wearer's last two classes, the gap and the last duration. M1 adds the other voices' 60 s rate and a no-cue flag. M2 adds the heard coda's class, its duration, whether it matched the wearer's last class, and the time since it ended. Placebo P is M1 plus the same features from the other voice's **next, not yet heard** coda.

## Results (bits per wearer coda, held-out date)

| Date | n | Heard coda M2−M1 | Omnibus M2−M0 | Placebo P−M1 |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 73 | −0.660 | −0.748 | −0.876 |
| 2014-04-24 | 23 | −0.006 | −0.007 | −0.002 |
| 2014-04-29 | 98 | −0.034 | −0.008 | −0.106 |
| 2015-03-02 | 376 | −0.256 | −0.251 | −0.186 |
| 2015-03-19 | 88 | +0.015 | +0.005 | +0.020 |
| 2015-03-26 | 176 | −0.054 | −0.055 | −0.021 |
| 2015-03-31 | 157 | +0.011 | +0.014 | +0.002 |
| **Mean of dates** | 991 | **−0.140** | **−0.150** | **−0.167** |
| Null 95th pct / share ≥ observed | | −0.023 / 0.940 | −0.081 / 0.480 | |

Without 2015-03-02 the heard-coda gain is −0.121. The wearer-only forecast M0 scores between −0.33 and −2.68 bits per coda by date.

**Post hoc, after review (2026-12-22): disputed wearer credits.** On 2014-04-29 and 2015-03-31 some codas are marked `Focal = 1` on both tags of the day with matching intervals (for example S19A rows 3495 on sw119a and 3590 on sw119b), so at least one credit is wrong. The rules in [Which recordings count](../../experiments/README.md#which-recordings-count) say wearer studies must exclude them; the frozen plan did not. They supplied **76 of the 991 targets** (64 of 98 on 2014-04-29, 12 of 157 on 2015-03-31). Matching rule: equal click count and every gap within 2 ms on another tag of the same date. Dropping those targets (`--drop-disputed`) leaves 915 opportunities (398 with a heard cue). Heard coda M2−M1 **−0.135** (2/7 dates; 200 shifts, 95th percentile −0.020, share 0.945), placebo −0.152, sensitivity −0.081. On the reused dates 16 targets were dropped (240 left) and the heard-coda gain is −0.010 (2/7). The verdict still **fails**. The table above keeps the original 991-target scores.

**Planned sensitivity.** Possible double credits and cues that started within 0.5 s of the wearer's previous start were removed, leaving 260 cues. The gain was −0.073, positive on 3 of 7 dates. It still fails.

**Post hoc: is the loss just overfitting?** Rare classes make the one-hot features easy to overfit, so we reran with stronger penalties. These runs are not part of the frozen rule.

| L2 penalty | Heard coda M2−M1 | Placebo P−M1 |
| ---: | ---: | ---: |
| 1 (frozen) | −0.140 | −0.167 |
| 10 | −0.049 | −0.047 |
| 100 | −0.006 | +0.002 |
| 1000 | +0.002 (5/7) | +0.005 (6/7) |

Even under the heaviest penalty, the heard coda reaches only a tenth of the planned minimum, and the unheard placebo does better.

## What the wearer actually did (development dates)

| | Next = wearer's own last class | Next = heard cue class | Neither |
| --- | ---: | ---: | ---: |
| All 406 with a heard cue | 0.808 | 0.611 | |
| 156 where the cue class differed from the wearer's last class | **101** | **21** | 34 |

The wearer repeated itself far more often than it copied. Persistence explains most of the agreement with the cue, because most codas on both sides were five-click codas. The ten worst losses are all cases where a heard 4- or 6-click coda pulled the forecast away from what the wearer did. For example, S19A rows 735→738 on 2015-03-02 (heard 5, wearer 5 then 4, −7.47 bits) and 3333→3336 on 2014-04-16 (heard 6, wearer 4 then 4, −7.25 bits).

## What this rules out, and what it does not

- **Found on these annotations:** this model family found no gain of 0.02 bits per coda from the last coda a wearer could have heard, beyond its own history, for the click count of its next coda. That is a failed threshold, not evidence that no relationship exists: one overfitted model family with 406 cues and no detectable-effect estimate cannot exclude smaller or differently shaped effects. (Corrected 2026-12-22 after review. This bullet first said "ruled out: any learnable relationship" and that, with T-15, T-135 and T-317, it "closes" click-count copying.)
- **Not tested:** rhythm or tempo within a click count, later codas in a bout, identified callers, or movement.

## Limits

This is an exploratory reanalysis of annotations already used many times. No new encounter was scored. Click count is coarse, and five-click codas dominate. "Other voices" pools every non-focal whale. Hearing is inferred from a coda ending before the wearer's start, and travel time is unknown. Intercepts carry a 1e-3 penalty for numerical stability, which the plan called "unpenalised". See [Revisions](../../experiments/omnibus-form-plan.md#revisions-after-the-plan-commit-688f4056).

## Next decisive test

Use rhythm classes within five-click codas, such as the Dominica clan types, on paired tags with independently confirmed callers. Pre-register a placebo built from the unheard next coda. A heard-coda gain must beat the placebo before it counts.

[Experiment log](../../LOG.md) · [Sources](../../SOURCES.md) · [Failed theories](README.md)
