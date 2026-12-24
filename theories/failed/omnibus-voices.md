# T-866 · Do the other voices' clicks tell us when the tag wearer calls next?

[PR #866](https://github.com/DenisSergeevitch/whales2human/pull/866) · @maxoon-netizen · 2026-12-21 · exploratory reanalysis · [frozen plan](../../experiments/omnibus-granger-plan.md) · [reproduce](../../experiments/README.md#omnibus-other-voices)

**The clicks themselves added no gain of 0.02 bits in this model, and the combined test failed its threshold without excluding a gain. On the development dates the timing signal is another voice having just started, which does not by itself show a reply.**

1. Add everything the other whales just did to the tagged whale's own history: how often they called, when they called and what they called. The forecast of when the tagged whale starts its next coda does **not** improve. The gain was −0.0002 bits per wearer gap against a planned minimum of +0.02. The comparison **fails its threshold**. That is not evidence of no gain. The mean depends on the smallest date, 2014-04-24 (23 gaps, −0.332); without it the mean is +0.055. Resampling the seven dates gives a 95% interval of about −0.12 to +0.10, and the reused dates scored +0.117 (7/7). A gain well above 0.02 bits is not excluded. *(Corrected 2026-12-22 after review; the earlier text said only that the forecast "does **not** improve".)*
2. The **form** of the other voice's last coda (its click count and duration) added nothing beyond its timing. The gain was −0.004 bits (date-resampled 95% interval −0.023 to +0.014), and 30 of 200 within-recording form shuffles did as well (share 0.150). The comparison **fails**. On the reused later dates it gained +0.009, still below the minimum.
3. **When** the other voices called carried a small, real-looking timing signal. It gained +0.022 bits on 5 of 7 dates, and 0 of 200 circular shifts matched it. It passes the frozen rule. But it disappears under the planned misattribution check. Removing other-voice codas that start within 0.5 s of a wearer start leaves +0.004 bits (12 of 200 shifts as high). Those codas are not duplicates. Only 1 of 358 had gaps within 10 ms of the wearer's coda. They are overlapping starts. *After review (2026-12-22):* that removal check selects codas by the outcome, and removing codas 4.0–4.5 s before a wearer start also cuts the gain to +0.006, so on its own it does not isolate overlap. A post hoc nested test that uses only past information supports the same reading on the development dates. Another voice starting in the last 0.5 s adds +0.024 to M1 (share 0.000), and the other timing features then add −0.003. On the reused dates the remaining timing still adds +0.028 (see below). The signal says that the tagged whale tends to start a coda **while another whale's coda has just started**. That is chorusing or a shared trigger. It does not show a reply to something heard. *Corrected in [#902](https://github.com/DenisSergeevitch/whales2human/pull/902):* the tag rides on the wearer, so when the other voice's onset is recorded first on the wearer's tag, it had already reached the wearer. A follow-up test of that arrival order ([T-902](https://github.com/DenisSergeevitch/whales2human/pull/902)) found the excess larger after the wearer's start than before it (#902 is still open). (Earlier version: "because at 0.1–0.5 s the sound may not yet have reached the wearer.")

*Later check, 2026-12-22:* the same test [finds people talking](../current/human-control.md) in 99 of 100 samples of this size. It also reports a response where there is none if a quarter of the calls are credited to the wrong voice.

*Later check, 2026-12-23:* with [each date weighted by what it can tell](../current/date-weights.md) everything together gains +0.044 bits on these gaps (95% −0.057 to +0.145) and +0.072 on all 14 dates without codas credited to two whales (+0.021 to +0.123). It is all timing, and the clearest part is that whales start together. Click count and duration still add nothing. The verdict here stays: the weights were chosen after these gains were public.

## What was asked, for someone new to whales

Sperm whales exchange short click patterns called codas. A tag on one whale (the "wearer") records its own codas and those of nearby whales ("other voices"). More than twenty earlier tests here each picked **one** feature of the other voice and asked whether it predicts the wearer's next call. Examples include tempo, coda type, click count and the identity coda. All failed or stayed inconclusive. This test asks the question once for **everything** at the same time, in the spirit of Granger causality. Does the other voices' past help forecast the wearer's next start, beyond what the wearer's own past already tells us? Three nested steps then ask where any help comes from: the overall calling rate, exact timing, or the click pattern.

## Design (frozen before scoring)

- **Data:** [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged Dominica table with the source authors' `Focal` flag. Primary: the 7 development dates (13 tags, 151 tag-recordings, 1,116 wearer codas, 1,876 other-voice codas). Secondary: 6 previously scored later dates and sw103a, reused.
- **Opportunity:** a gap between two consecutive wearer codas in one recording, 0–30 s (991 gaps; 18 longer gaps excluded; none overlapping). The gap is cut into 0.25 s bins (17,417). In each bin we forecast whether the wearer starts, using only codas that had **started before** the bin.
- **Models:** M0 is the wearer's own history (time since its last coda, that coda's count and duration, its previous gap, its 60 s rate). M1 adds the other voices' 30 s rate. M2 adds their fine timing (a coda in progress, last end 0–1, 1–2, 2–4 or 4–8 s ago). M3 adds the form of their last coda. Each is a fixed-penalty logistic hazard, scored by held-out log-likelihood with one date left out per fold.
- **Nulls:** within-recording circular shifts of the whole other-voice stream (they keep its rhythm and break its alignment). Within-recording shuffles of coda form (they keep timing and break content).

## Results

Gains in bits per wearer gap, held-out date by date (positive means the larger model forecast better).

| Date | Gaps | Omnibus M3−M0 | Timing M2−M1 | Form M3−M2 | Slow rate M1−M0 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 73 | +0.086 | +0.139 | −0.047 | −0.006 |
| 2014-04-24 | 23 | −0.332 | −0.303 | −0.023 | −0.006 |
| 2014-04-29 | 98 | −0.025 | +0.009 | +0.030 | −0.063 |
| 2015-03-02 | 376 | +0.022 | +0.038 | +0.012 | −0.028 |
| 2015-03-19 | 88 | −0.030 | −0.026 | +0.010 | −0.014 |
| 2015-03-26 | 176 | +0.112 | +0.141 | −0.021 | −0.009 |
| 2015-03-31 | 157 | +0.165 | +0.156 | +0.011 | −0.001 |
| **Mean of dates** | 991 | **−0.0002** | **+0.0219** | **−0.0040** | −0.0182 |
| Dates > 0 | | 4/7 | 5/7 | 4/7 | 0/7 |
| Without 2015-03-02 | | −0.0040 | +0.0192 | −0.0067 | −0.0165 |
| Null 95th percentile | | +0.0031 | +0.0044 | −0.0023 | |
| Null share ≥ observed (200) | | 0.105 | 0.000 | 0.150 | |
| **Frozen verdict** | | **fails** | supported (exploratory) | **fails** | descriptive |

For scale, the wearer-history forecast M0 scores −4.0 to −5.3 bits per gap. A 0.02 bit gain is at most 0.5% of that.

**Planned misattribution sensitivity.** 358 of 1,876 other-voice codas start within 0.5 s of a wearer start. Removing them changes the timing gain to **+0.0043** (5/7 dates, null 95th percentile +0.0044, share 0.060). It now **fails** the 0.02 minimum. The omnibus gain is −0.0173 and form is −0.0080. Both still fail.

**Fitted pattern.** The timing coefficients agree across all seven folds. The hazard is *higher* while another voice's coda is in progress (+0.18 to +0.24 standardised). It is *lower* 1–2 s after another voice's coda ends (−0.25 to −0.47). The second pattern alone did not carry a gain above the minimum once the near-coincident starts were removed.

### Post hoc, after review (2026-12-22): does the removal check isolate overlapping starts?

The planned check removes codas selected by their closeness to a wearer start, which uses the outcome. Review showed that other removals cut the gain too. We ran three post hoc checks (`--review`). None of them changes a frozen verdict.

**1. Other removal windows.** Timing M2−M1 after removing other-voice codas whose start lies at the stated offset from a wearer start (offset = wearer start − other start):

| Removed | Codas | Timing M2−M1 |
| --- | ---: | ---: |
| \|offset\| < 0.5 s (planned) | 358 | +0.004 |
| 0.5–1.0 s before | 104 | +0.010 |
| 0.5–1.0 s after | 89 | +0.018 |
| 1.0–2.5 s before or after (4 windows) | 26–46 | +0.023 to +0.040 |
| 3.0–3.5 s before / after | 90 / 86 | +0.046 / +0.007 |
| 4.0–4.5 s before / after | 142 / 131 | +0.006 / +0.011 |
| 358 random codas (200 draws) | 358 | +0.018 (95% range +0.005 to +0.035) |

The planned removal cuts the gain more than a random removal of the same size usually does, but windows several seconds away cut it nearly as much. **The removal check does not isolate overlapping starts.**

**2. Nested test using only past information.** We added one feature to M1: *another voice started within the 0.5 s before this bin* (only starts before the bin). As a control, a second version used *started 4.0–4.5 s before*. Nulls are 200 circular shifts.

| Comparison | Gain | Dates > 0 | Null 95th pct / share |
| --- | ---: | ---: | ---: |
| Started in the last 0.5 s, added to M1 | **+0.024** | 6/7 | +0.003 / 0.000 |
| Control: started 4.0–4.5 s ago, added to M1 | +0.007 | 4/7 | +0.003 / 0.005 |
| Remaining timing features after the 0.5 s feature (M2+s − M1+s) | **−0.003** | 3/7 | +0.005 / 0.375 |

On the development dates the single "just started" feature carries the whole timing gain, and the in-progress and time-since-end features add nothing beyond it. That supports the overlapping-starts reading, now from a test that does not select codas by the outcome. **On the reused dates (fitted on development, not confirmation) it is less clean:** the 0.5 s feature adds +0.093, the 4.0–4.5 s control +0.046 and the remaining timing +0.028, so there other timing information remains above 0.02 bits.

**3. Date-level uncertainty** (10,000 resamples of the seven date gains; mean without each date in brackets for the most influential): omnibus −0.000 (95% −0.123 to +0.096; without 2014-04-24 +0.055), timing +0.022 (−0.100 to +0.117; without 2014-04-24 +0.076), form −0.004 (−0.023 to +0.014). With seven dates, only form is narrow enough to bound a 0.02 bit gain.

### Secondary score on reused dates (not confirmation)

The models were fitted on the seven development dates and scored once on 256 wearer gaps from the six already spent later dates and sw103a. These recordings were used before by other tests. They are out of sample only for this model.

| | Omnibus | Timing | Form |
| --- | ---: | ---: | ---: |
| As planned | +0.117 (7/7 dates) | +0.107 (7/7) | +0.009 (5/7) |
| *Post hoc:* near-start codas removed | +0.045 (6/7) | +0.029 (4/7) | +0.017 (6/7) |

The timing association recurs on the reused dates and is larger there. It again shrinks by about three quarters once overlapping starts are removed. Form stays below the minimum in both versions.

### What the removed codas are (post hoc diagnostic)

| | Development | Reused |
| --- | ---: | ---: |
| Other-voice codas | 1,876 | 477 |
| Start within 0.5 s of a wearer start | 358 | 123 |
| Other voice started first | 161 | 63 |
| Same click count as the wearer's coda | 204 | 76 |
| Every gap within 10 ms of the wearer's coda | 1 | 7 |
| Offset under 10 ms / 10–100 ms / 100–500 ms | 8 / 79 / 271 | 4 / 34 / 85 |

These codas are almost never the wearer's own coda credited a second time. Most start 0.1–0.5 s apart and often share the click count. That looks like overlapping, possibly matched codas of the kind described in the Dominica literature. *Corrected in [#902](https://github.com/DenisSergeevitch/whales2human/pull/902):* the earlier text said that, without ranges, we could not show the other voice's start had reached the wearer. On the wearer's own tag, an onset recorded first had reached the wearer, because the tag rides on it. What the range would add is the emission time, not the reception time.

## Counterexamples

The ten gaps where adding the other voices hurt the forecast most all come from sw061b on 2015-03-02. Examples are S19A rows 34→38 (12.6 s gap, −2.35 bits), 1264→1268 (15.0 s, −2.14) and 394→396 (1.4 s, −1.97). In these long or quick gaps another voice's recent activity pointed the wrong way. The smallest date (2014-04-24, 23 gaps) lost 0.30–0.33 bits with any other-voice features.

## What this rules out, and what it does not

- **Ruled out on these annotations, in this model only:** a gain of 0.02 bits per gap or more from the *content* of the other voices' codas (count and duration) in forecasting *when* the tag wearer calls next, beyond the voices' timing and the wearer's own history (date-resampled 95% interval −0.023 to +0.014). Smaller effects, and effects this model family cannot represent, are not excluded. *(Corrected 2026-12-22 after review. The earlier text ruled out "a forecastable effect" of content and said it bounded the single-cue failures as a group.)*
- **Not shown either way:** whether everything the other voices do together improves the forecast. The omnibus comparison failed its threshold, but its date interval (about −0.12 to +0.10) includes gains well above 0.02 bits.
- **Not shown:** a listener response. The only timing gain came from codas starting within half a second of each other. The planned check removes it. Overlap alone cannot separate a response from a shared trigger. ([#902](https://github.com/DenisSergeevitch/whales2human/pull/902) tests the arrival order on the wearer's tag. Earlier version: "and the cue may not have arrived in time.")
- **Not tested:** the form of the wearer's next coda (type, tempo), movement, or identified individual callers. "Other voices" pools every non-focal whale.

## Limits

- This is an exploratory reanalysis of annotations already used by many earlier tests. No independent encounter was scored. Focal labels are the source authors' and are not re-verified. Forecasts are conditional on the next wearer coda being annotated within 30 s. A missed wearer coda inside a gap would corrupt the outcome.
- The 0.02 bit minimum and fixed penalty were chosen without a power analysis. The timing result sat near that line (+0.022), which is why the sensitivity check decides the interpretation.

## Next decisive test

Use paired tags or an array with **independent localisation** of who called and how far apart the whales were. Then ask whether the wearer's start after another voice's start exceeds the acoustic travel time. Use a hazard model of the same form, scored on new encounters. If co-onsets persist only within the travel time, the shared-trigger explanation wins.

[Experiment log](../../LOG.md) · [Sources](../../SOURCES.md) · [Failed theories](README.md)
