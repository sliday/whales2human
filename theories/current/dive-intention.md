# T01 · Does a whale signal an upcoming dive?

**Question.** When two animals are at similar stages of a surface interval, does one whale's fast five-click opening help predict the other one's departure?

A within-tag test was inconclusive: the fast opening did not predict the recipient's departure, but the whole positive signal was two dives on one date, zero fast departures had probability 0.56 under the test's own shuffle, and the caller's own behaviour was never measured ([within-tag listener test](../failed/within-tag-listener.md)). That design records only the tagged whale's movement, so it cannot exclude a common cause. The two-tag test below stays open.

[W02](../../discoveries/dive.md) tested the caller after it was already submerged. [F02](../failed/descent-command.md) shows why even a listener whose depth is nearly constant might already be turning. A useful next test needs observations before departure.

[F05](../failed/fast-listener.md) asked whether the listener would be at least 3 m deeper 20 seconds after click five. That happened in 0/9 fast and 2/28 slower cases. Both movements came from one date. The fast opening added no forecast benefit. [#2](one-minute-departure.md) asked whether a wearer in the top 10 m reaches 30 m within 60 s of another voice's fifth click and found 0 departures in 154 screened openings, including 0/26 on these seven dates. A [stricter 60 s crossing check](../../discoveries/t01-deeper-endpoint.md) (T-239, [PR #239](https://github.com/DenisSergeevitch/whales2human/pull/239)) finds zero outcomes on 37 F05 windows: the maximum depth at 60 s is 27.2 m. 32 of those 37 windows are among #2's screened openings; the other five come from 078a, where #2 used 078c. Four later 30 m reaches are one shared sw061b crossing. The onset question on this page stays open; [#14](paired-descent.md) already scored an onset rule.

The [five-second pitch check](../failed/recipient-pitch.md) used the same development archive. One second after the first arrival it predicted the signed change in body angle over the next five seconds. Its 0.239° gain over history was below the planned 0.25° minimum. Holding the current angle constant did better. None of the lower endpoints began at or above horizontal and finished below it. A sustained departure test on independent paired tags remains open.

## What two tags showed

In the [paired descent check](paired-descent.md), all 28 windows with later
downward movement came from four excursions on one date. The potential
listener was already descending ten seconds before click one in each case.
Only six openings qualified for the onset test. No date had both speeds,
so there were **zero matched pairs**. The test still needs new encounters.

A [20-minute stay check](calf-stay.md) found the potential recipients
already 589 and 890 m deep in both cases where tempo beat their speed.
The 12 outcomes also matched a forecast from prior depth and speed.

## Can motion on other dates explain both speed errors?

[@aumkara's #1364](https://github.com/DenisSergeevitch/whales2human/pull/1364)
used [#211's rule](../failed/long-return.md) on the same
[12 recipient trips](../failed/paired-stay.md). Five trips from
other dates voted, chosen by the recipient's speed, depth, pitch
and time since its last shallow visit. The vote got 12/12, as did
the opening, against 10/12 for speed. Six recipient trips also
occur in #211. Every comparison excluded the recipient's whole date.

Both speed errors were deeper than the deepest example at 330 m.
At [line 2061](../../experiments/stay-witness.md#what-changed-when-we-removed-one-day)
the recipient was already rising. Removing March 2 changed four
votes for staying down to two. At line 1532 all five votes held
across the [possible clock shifts](../../experiments/stay-witness.md#missing-time-on-078c).
Neither opening has a matching mark on the second tag. On new dates
with verified arrivals, compare both tempos at similar depths and
stages of a dive. Check whether each training date can be left out
without changing the forecast.

## What the one-minute test added

In the [one-minute forecast](one-minute-departure.md), six shallow windows ended in just two 30 m crossings on one date. The wearer had already tilted down before the first click in all six. The forecast missed its target. All six eligible openings on the later primary tags were slow, and the one fast opening on the alternate tags had no departure.

The two studies share [one fast opening on 19 March 2015](one-minute-departure.md#a-fast-opening-on-two-tags), S01 rows 1350 and 1501. The [paired test](paired-descent.md) found no new descent in 30 s. The same wearer reached only 1.44 m in 60 s. These are two measurements of one encounter.

The [review index](dive-windows.md) compares 10 m and 30 m crossings on the same dives. The [available clips](annotation-coverage.md) cover none of the 70 ascents without a marked fifth click. Checking for missed calls requires continuous audio for the [blind review](../../experiments/recipient/README.md#blind-audit).

[Remote rhythm change](../failed/remote-rhythm-vertical.md) raised pressure-speed forecast error on nine reused Dominica dates. Verify source and arrival on new paired recordings.

[T01 pitch cycles](../failed/pitch-cycles.md) tested ongoing movement. A fast opening failed to predict more regular pitch in a ten-second window. The separate date had no eligible fast opening.

[Pitch rhythm on paired tags](../failed/paired-pitch-rhythm.md) also lost on all four dates. After an evenly spaced opening, adding the caller's earlier movement made the timing of the other tag’s next rises and falls harder to predict.

[Switches over four codas](../failed/turns-motion.md) raised single-wearer
speed error. Three paired dates left joint motion unresolved. In 41 of
49 windows with both wearers moving down later, both already had positive
downward speed at the fourth start.

In the [five-click order test](../failed/depth-order.md), knowing which half of the opening was quicker worsened five-second depth forecasts relative to movement and the same sorted gaps. Both models gave the same up or down prediction in all 371 cases. Most movement was already underway. Seek comparable openings before a new tilt on independently identified pairs.

The [vertical braking forecast](../failed/vertical-braking.md) fixed direction
before the opening and tested slower travel during the ongoing rise or descent.
Opening speed increased forecast error on both reused date panels. Compare the
next rule with the recipient's speed and the sender's own motion on synchronized tags.

The [turn-pause calibration](../../experiments/turn-pause-resolution/README.md) used planted motion in the S06 sensor windows. At two seconds the trailing readout recovered 43.0% of yaw interruptions, compared with 0.0% for causal low-pass and 43.5% after allowing for its delay. Both the long-interruption and continuation requirements failed. A listener test still needs motion and arrival evidence that can place the pause relative to the cue.

The [search pace audit](pace-before-tilt.md) found 25 decisions with late movement inputs on revised clocks. At the first eligible warning before detectable tilt, only one date supplied departures, one after each pace.

The signal-aligned [phase availability audit](../../experiments/recipient-phase-plan.md) found 468 differences among 2,133 S19A non-wearer onsets in the original 17-file run. Restoring four matching S06 files gave 582 differences among 2,313 onsets (25.16%) on 14 dates and 11 encounters, with 49.78% when each date counts equally. Full-record phase rules use the eventual excursion maximum and the last downward pitch. This comparison measures how often those future samples change phase by the coda onset. The [transition table and replay](../../experiments/README.md#recipient-phase-at-a-coda-onset) give both panels and the tag-position sensitivity. Testing response still requires a real-time phase definition, verified arrival and continuous movement.

The [paired-tag baseline-mask audit](../failed/buzz-target-coverage.md) excluded eight next-minute targets among 1,760 eligible windows. Seven had finite depth with `fitBool_baseline = 0`, and one had no consecutive next row after a buzz on 241b. The matched difference disappeared without 241a/b and was under one percentage point in the depth-only sensitivity. Future paired tests should track prior eligibility, target-mask exclusions and measured-depth gaps.

## Proposed test

- Find independently identifiable callers and listeners with synchronized clocks and movement records. Document the uncertainty in role and propagation time. Use an existing observational recording.
- At click five, compare openings under 500 ms with slower openings. Use a listener near the surface. Choose a measurable endpoint in advance, for example the onset of a sustained descent within 60 seconds that ultimately crosses 30 m. Fix the depth, duration, recovery and coverage rules before viewing the outcome.
- Make the first prediction from the listener's prior speed, pitch, depth, time near the surface and recent activity. Include the sender's motion and shared context where observable. Make a second prediction adding just the sound. Keep all dates and simultaneous recordings of one encounter together.
- Compare on unseen encounters using a specified score such as mean squared error of the predicted probabilities. Shift the cue within comparable behavior periods. Check for the same change *before* the cue and exclude movements already underway.

**What would change our minds?** If the acoustic model fails to improve on movement or the listener has started turning first, retain the simpler explanation. If it helps on independent encounters, show the unsuccessful cases and the strongest remaining common cause. A useful forecast would still leave intentional signaling open.

[Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md) · [Participation rules](../../AGENTS.md)

**The same rival in another species.** In meerkats, where caller and companion are both known, companions came towards a caller 1.14 times as often as expected (0.98 to 1.29) when only its walk before the call was matched, and 1.01 times when its walk after the call was matched as well ([T-2629](../failed/voice-or-mover.md)). So compare a calling whale with itself doing the same without the call, and show both rows. Nothing about whales follows from it.

[Paired recording inventory and proposed endpoint](paired-data.md). The proposal is untested.
