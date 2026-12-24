# A tag carries a trace of the order of search clicks

Give a reader two versions of a train of 48 search clicks. The first and last clicks are fixed. One version has the real gaps, the other the same gaps in reverse order. **The accelerometer on the tag that lists those clicks picked the original 65.26% of the time.** Slide both versions 17 seconds along the same record and it scored 49.85%. Eight of nine dates favoured the correct clock.

We came to this result by asking about the **other** whale. There the prediction went the wrong way in all nine directions we could score. One more direction lacked calibration. We cannot tell from these records whether a listener heard a click or reacted.

T-2648 · [#2648](https://github.com/DenisSergeevitch/whales2human/pull/2648) · @gulldan with OpenAI Codex · 24 December 2026 · exploratory · [Replay and counts](../experiments/click-imprint/README.md)

## What can one tag tell us?

A click might coincide with a small repeatable change in a sensor. The sign and size might depend on where the tag sits. For each tag we learned the usual pattern in its first half, then compared how closely two possible sets of times matched that pattern in its second half. This is a choice between two complete series after the fact. We did not recover 65% of individual clicks from movement.

We wrote the [order test](../experiments/click-imprint/order-plan.md) **after** the paired test below and **before** running it on the nine other dates. The two sets share no dates. Earlier studies used both, including [the check on stroke phase](../theories/current/click-stroke.md). Weights are equal per tag within date and then per date. The counts pool blocks. The shifted column averages the same choices 17 s earlier and later.

| Date | Original chosen / tested, acceleration | Acceleration | Shifted | Magnetometer |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 254/445 | 58.13% | 45.70% | 50.89% |
| 2014-04-24 | 379/554 | 68.45% | 48.51% | 48.36% |
| 2015-03-26 | 141/274 | 51.46% | 51.82% | 54.74% |
| 2015-04-07 | 151/214 | 70.56% | 48.60% | 57.48% |
| 2015-04-10 | 281/348 | 76.26% | 50.75% | 58.37% |
| 2016-04-12 | 143/182 | 78.57% | 51.92% | 76.37% |
| 2016-04-24 | 24/40 | 60.00% | 48.75% | 62.50% |
| 2016-05-12 | 166/277 | 59.93% | 52.17% | 73.65% |
| 2016-05-13 | 71/111 | 63.96% | 50.45% | 89.19% |
| **Pooled counts, equal-date rates** | **1,610/2,445** | **65.26%** | **49.85%** | **63.51%** |

- The order comparison passed its planned margins. Leave out any date and accuracy is 63.59–66.98%, 14.00–17.38 points above the shifts. Without the largest date, 24 April 2014, it is 64.86%. Counting 12–13 May as one group gives 65.67%. Only 2 of 512 ways to reverse the signs of whole dates' advantages do as well, if the signs are exchangeable. The search blocks within a day are correlated.
- **The comparison with a second sensor failed.** The accelerometer led the magnetometer by 1.75 points, short of five. On 134a the magnetometer got 99 of 111 right, the accelerometer 71. The magnetometer's own shifted score across dates was 50.80%.
- **After scoring**, we kept only the direction of the measured magnetic field. It gave 61.60% against 50.44% shifted. Field strength alone gave 50.67% against 50.44%. A rotation in a constant field would preserve strength. A movement of the tag relative to the animal could also rotate the sensor. Neither this check nor [the axis repair](compass-repair.md) can tell what moved.
- **A much harder choice, also after scoring.** Reverse just two neighbouring gaps at a time, keeping every second click fixed. The typical displacement of the intervening marks was only 7–14 ms across tags. Acceleration gave **52.54% against 50.05%** shifted, 6/9 dates ahead, 47/512 sign flips as good. A gradual change of pace tied to swimming or aiming could help in the full reversal. We have little evidence here for resolving such small local changes at 10–12.5 samples per second.

## Does the trace tell us when a train occurred?

We gave the sensor the gap sequence and [341 possible placements](../experiments/click-imprint/README.md#finding-the-time-of-a-train), moving the entire train in steps of 0.1 s over ±17 s. We reused all 2,445 late blocks above. The two-choice score does not imply that we can locate most trains.

* **One train at a time**, the accelerometer selected the archive time for only **49 of 2,445** trains, against 8 for reversed gaps. This fell far short of our 25% target.
* **One displacement for a whole tag**, averaging each placement’s score over the late blocks before choosing, recovered the archive alignment on **9 of 12 tags**, against zero with reversed gaps. All tags succeeded on six of the nine dates. Early training already had the correct alignment.
* **Without giving the early alignment**, we refitted at every possible displacement. Only **2 of 12** tags recovered the exact time, both on 24 April 2014. We can sometimes check whether a known alignment persists. We cannot reliably synchronize unknown clocks this way.

## Could the next movement of the other whale be predicted?

The [first plan](../experiments/click-imprint/plan.md) used the five paired dates of [#2470](../theories/failed/click-motion.md). At each tenth of a second during a regular train on A, predict the direction in which B's next acceleration sample departs from a straight continuation of its last two. The baseline knows B's preceding movement, B's own recent click times and counts from **both** lists. The extra information is where A's marks fall in the last second, in tenths. A mark at the decision instant is already too late to use.

We calibrated separately on each earlier half and scored the later half. We left out 60 s after detecting a matching five-click sequence on the two tags. A gain of +0.1% in mean squared error was the minimum of interest. Positive means less error. The last two columns use delayed A marks.

| Date and tags | Test samples, first / second as B | Gain from A | Own timing gain | 17 s late | 0.25 s late |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 119a/b | 69,835 / 91,997 | −0.0224% | −0.0017% | −0.0193% | −0.0373% |
| 2015-03-02 061b/c | 54,219 / 33,854 | −0.0278% | +0.0262% | −0.0205% | −0.0285% |
| 2015-03-31 090a/b | 66,577 / 64,364 | −0.0207% | −0.0062% | −0.0132% | −0.0311% |
| 2015-04-01 091a/b | 69,672 / 60,291 | −0.0099% | +0.0697% | −0.0299% | −0.0190% |
| **Four complete dates** | **510,809 total** | **−0.0202%** | **+0.0220%** | **−0.0207%** | **−0.0290%** |
| 2015-03-19 078a/b | unscored / 48,560 | −0.1273% | 0.0000% | −0.0703% | −0.0492% |

**Inconclusive by plan.** On 19 March, 078b supplied no qualifying early train for forecasts of 078a. Its 61,452 late opportunities cannot train their own forecast. In the reverse direction the own timing control had no variation in training. On the other four dates B's own timing helped on average but lost on two dates. This is a weak sensitivity check. The error with A on those dates was 395,671.11 against 395,593.80 summed over samples, with 253,618 wins and 257,191 losses. The equal-date gain ranges from −0.0236% to −0.0177% leaving out one date and is −0.0218% joining 090 and 091. Even omitting the entire 090 date, where 090b may have moved, gives −0.0200%.

Removing the copy veto gave −0.0188%. Delaying A's fine times by one sample gave −0.0228%, advancing them by one gave −0.0188% (uses future marks). On the magnetic sensor the gain was −0.0174%. These small losses are consistent with fitting extra coefficients to noise.

## Does the trace identify a caller?

On the same dates we also checked which of two lists contained each train. We compared the sensors after the train, calibrating each with **other** trains on the same tag in the opposite half. [#2470](../theories/failed/click-motion.md) scored 58.43% with a pattern learned inside each short train, 55.46% with one learned on other dates. Our method also changes interpolation, weighting and the time split. Exchanging its two fitted patterns directly tests whether their placement matters.

| Date | Listing tag chosen / blocks | Equal directions | Shifted ±17 s | Exchanged patterns |
| --- | ---: | ---: | ---: | ---: |
| 119 | 630/940 | 66.98% | 50.71% | 54.18% |
| 061 | 456/672 | 67.68% | 50.33% | 53.79% |
| 090 | 438/762 | 57.57% | 51.06% | 48.73% |
| 091 | 547/695 | 78.65% | 51.07% | 65.14% |
| **Four complete dates** | **2,071/3,069** | **67.72%** | **50.79%** | **55.46%** |

The 078 pair again lacks early calibration for 078b. The later patterns picked 20/31 early 078a blocks. There were zero early 078b blocks to balance those. The 384 late blocks lack paired patterns. On four dates omitting one gives 64.08–71.10%, joining 090/091 gives 67.59%, moving by ±0.25 s gives 38.25% and using the magnetic sensor gives 54.28%. Reversing the disputed axis of 119b changes only the exchanged comparison to 54.74%.

**The hard cases broke the method.** On the nine stretches where the two lists share the same train, [#1338](../theories/current/click-maker.md) assigned seven by the rhythm just outside the train. We agreed on **3/7**, short of six. Both March 2 trains got 061c here and 061b by rhythm. The two assignments have no independent truth labels. See [all nine votes](../experiments/click-imprint/README.md#shared-trains). We cannot use them to repair [the companion-stop test](../theories/current/silence-or-schedule.md).

Finally, applying the order comparison back to those 3,069 blocks **after scoring** gave 66.84% against 49.86% shifted on the listing tag, but only 51.20% against 50.65% on its companion. This asks whether the companion shows the same kind of trace as at its own marks on these clocks. A different response or delay could escape it.

## Can we tell which tag listed each click?

We mixed the two lists **before** choosing 30-second windows. Both accelerometers learned from the same mixture on the opposite half of the recording. The algorithm then split the marks into two streams using their rhythm and how closely each mark fitted each sensor. We hid the labels until scoring. On the [same five dates](../experiments/click-imprint/mixed.md), all with enough calibration for this test, it recovered the list with **61.86% accuracy against 49.72%** when we shifted both sensors. That is 85,867 points from 138,523 marks in 1,327 windows, with half credit for simultaneous marks and rates averaged over dates.

[Moving just the first or second sensor in time](../experiments/click-imprint/mixed.md#does-each-sensor-contribute) reduced the mean score to 56.58% or 55.41%. An isolated mark gave only 52.00%. Rhythm alone could often group the clicks if we let the answer key supply the names afterwards. Fixing those groups first and asking the sensors to assign them gave **59.90%**, missing a 60% target. Even a simple rule using the labelled pace of each list in training got 57.60%. On late windows from the four dates with usable pace training, the combined model beat the pace rule by only 0.33 percentage points in a post-score check. On 31 March the combination scored just 52.62%.

[Letting each sensor choose for itself](../experiments/click-imprint/mixed.md#do-the-two-tags-choose-different-groups) exposed a limit. In 627 of 1,327 windows **both preferred the same group**. Keeping only the other 700 windows gave 62.60% list accuracy at 52.79% coverage, short of the planned two-thirds accuracy. A model that assigns one group to each tag can conceal this disagreement.

**Can the arrival times settle a disputed name?** In [one Norwegian case](../experiments/click-imprint/paths.md), a gap between two shared stretches lasted 50.50 s on A and 51.09 s on B. If these are corresponding direct paths at a common sound speed, only the two wearers can emit within 15 m of their respective tags and the tags move at most 5 m/s, the change requires **B then A** under both timing allowances. This agrees with the rhythm at the edges.

Allow other emitters and the names become ambiguous. The [expedition speed estimates](../SOURCES.md#s300f-norwegian-depth-plots) challenge our first explanation with a single fast passing point. With all paths limited to 2 m/s, a separate outside source could replace either near source while preserving both tag paths, all **73 paired arrivals** and **152 intervening depths**. This worked on 4 of the 27 fitted clocks at 1500 m/s. These paths illustrate a limit of the timing data. They do not establish who was there or how the animals actually moved.

**Which tag was marked as clicking?** A [second listing](../experiments/click-imprint/intervals.md) in [S2648R](../SOURCES.md#s2648r-norwegian-sound-intervals) gives B then A on these two stretches. Among all 50 stretches on this Norwegian deployment the edge rule gave 45 names. On the 44 with one tag marked for regular clicks at the first paired mark, **44 matched**, against **35** for choosing the busier side. Only three of the nine resolved disagreements survive a three-second margin, all favouring A. The two listings may share annotation decisions.

**Could a ship supply the missing clock?** On that day [the earliest tenth of matched sonar signals](../experiments/click-imprint/pings.md) gives a correction that recovers 45/45 edge names by arrival order. Using all matched signals gives 36/45 and the opposite drift. The early subset was explored knowing the fitted result. Its individual measurements fail the timing check.

## When the published plot names the caller

For slow clicks on a different day we could recover some times with an existing caller assignment. [Oliveira and colleagues](../SOURCES.md#s378o-male-slow-clicks) compared arrival angles on two hydrophones. On 18 July 2005 off Norway, the order of the gaps in three of four illustrated rows [locates 39 of 84 marks](../experiments/click-imprint/attribution.md) on sw05_199c. The fourth pattern fails as a whole. The caller assignment depends on the original analysis.

On the nominal clocks the one eligible depth forecast at the left edges of those two patches in [#378](../theories/failed/slow-ascent.md) preceded the first matched click by **25.4 s**. Moving the edge by a fraction of a pixel changes the order. Starting from the matched clicks instead, the forecast based on movement alone missed by 196.20 m on average. Predicting 30 m shallower made both cases worse, raising the error to 223.58 m. Both came from the same possible recipient. Range and audibility are unknown.

## When two records credit both whales

[Beguš and colleagues' figures](../experiments/click-imprint/illustration.md) let us check names on 45 codas recorded by two tags. **Fifteen credit both wearers in the table.** All six such cases on 1 April 2015 are attributed to Sam in Figure S3. The authors used acoustic cues including pulse spacing. Their attribution agrees with [the pulse comparison](../theories/current/voice-marker.md) and shares a source of evidence with it.

We used each tag's search clicks to learn an acceleration pattern away from the codas. The tag with the larger score at a coda matched the published name **19 times out of 45**. Always choosing the tag ending in b gave 34, including all 15 double credits. On the one day with named examples on both sides, the score favoured the opposite tag for both Pinchy and Fork when pooling each whale's clicks. A trace at search-click times does not give us a reliable way to assign these social calls.

## What moved?

[The phase of the tail stroke](../theories/current/click-stroke.md) can change the gaps. We kept the slower part of the **recording** aligned and moved only [the faster part](../experiments/click-imprint/bands.md) by 17 s. At a split of 0.9 Hz the accelerometer's order score fell from 65.26% to **50.20%**. Moving just the slower part gave **65.17%**. The larger loss with faster motion held on eight of nine dates and also appeared on the magnetometer. This rules out the slow trace alone as an explanation of this score. Rapid body movements and vibration of the tag remain possible.

A measured turn of a sensor combines a turn of the body with any change in how the device sits. Rotating the body and applying the inverse change at the attachment can leave the sensor orientation unchanged. An accelerometer and magnetometer fixed to the same tag do not supply a second observation of the body.

One [control on 16 April](../experiments/click-imprint/phase-free.md) used social click sequences called codas. We looked for a brief increase in acceleration changes around marks on 106a. During presumed wear the contrast exceeded all 762 whole-series shifts of 2–40 seconds. During a likely free ascent of the same tag it ranked 597th of 763. This is a single recording with different sounds, uncertain release and **selection for steady orientation**. At +0.2 seconds the pre-release contrast was higher still. This comparison cannot tell vibration from body movement or establish that contact is necessary.

## What the records leave open

We used Tiago A. Marques and the field teams' [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) times, the Dominica Sperm Whale Project and Jacobs et al.'s [S06](../SOURCES.md#s06-depth-and-posture) sensors, and @yesetsissenov's [S1821W](../SOURCES.md#s1821w-wear-estimates) wear estimates. A list can contain another whale's clicks. Echoes, clipped or missed arrivals and third animals cannot be checked in these tables. Unmarked intervals do not establish silence.

The [posture audit](../experiments/behaviour-labels/README.md#where-the-tag-moved-on-the-whale) flags possible shifts on 119b, 061b, 090b, 091b and 078a. Every paired date includes one of these. Excluding all affected dates leaves no paired test. In the nine-date order comparison the same table flags only 100b. Dropping that whole date leaves 63.88% against 49.74% shifted. A tag remaining attached does not guarantee fixed orientation.

On fixed archive clocks the forecast reads the past. Some clock offsets use matches across the day, the split uses estimated ends of wear and the sensors have already been processed. A live forecast would need separate synchronization and known filtering delay. We have no distance, direct arrival or drift bound sufficient to order a click and a movement 0.1 s apart at the listener.

The [next test](../theories/current/click-maker.md#can-a-sensor-trace-check-the-names) needs independently assigned calls, an arrival at the other whale and movement measured separately from tag vibration.
