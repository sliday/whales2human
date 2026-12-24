# Plan: after a fast start the caller is below the boat's hydrophone, in recordings nobody has read this way

> **Result, added after scoring.** Failed. 6 of 11 fast trips went or stayed below and 4 of 8 slower ones, p .61. A second program from this text gives the same trips. See the [result page](../../theories/failed/fast-call-below.md). The text below is unchanged. Where it says "below the hydrophone", the measure is a steep angle: an echo of 6 ms or more.

23 December 2026, [@ponikarovskii](https://github.com/ponikarovskii). Written and pushed before the echoes of any test recording were read. The programs were written by Claude Code (Opus 5.6), which also chose the question and the rules.

## Question

[W02](../../discoveries/dive.md) says that a call whose first five clicks take less than half a second comes from a whale that will stay down long. It rests on tags of 2014 to 2016. We ask the same of recordings made from a boat in 2023, by other people, of whales that carry no tag.

The boat recordings ([S62R](../../SOURCES.md#s62r-remote-codas)) have no depth. **But the sound says whether the caller is above or below the hydrophone.** A click reaches the hydrophone directly and once more after a bounce off the sea surface. If the whale is near the surface, both paths are almost equally long and the echo comes within a few milliseconds. If the whale is far below the hydrophone, the echo has to go up past it and back down, and it comes late, at most by twice the depth of the hydrophone divided by the speed of sound. The hydrophone hung at about 15 m ([Gubnitsky et al.](https://arxiv.org/abs/2407.17119)), so the latest possible echo is about 20 ms.

**When the first five clicks of a recording's first call take less than 0.5 s, does the caller go or stay below the hydrophone over the next 10 to 60 s, and does it not when they take longer?** This is about the caller only. No listener is involved.

**Expected.** Fast start: below. Slower start: not below.

**Strongest rival.** The whale is already on its way down when it calls, and the call adds nothing. This test cannot rule that out. It asks whether the tie between call and caller exists in recordings, on dates and with a method that did not suggest it.

**Closest results.** W02 and [T-1947](https://github.com/DenisSergeevitch/whales2human/pull/1947) (same tie, tags of 2014 to 2016), [#2054](https://github.com/DenisSergeevitch/whales2human/pull/2054) (our test on tag clips of May 2018: held by the words of the plan, missed by its program), [F04](../../theories/failed/dive-state.md) and [T-1572](../../theories/current/caller-depth.md) (depth from a call, on tags). S62R has served many tests of rhythm and turn. None read where the caller was.

## Data

| Part | Recordings | Use |
| --- | --- | --- |
| Rule | W02's 45 trips | Seen. The first call and the 0.5 s are its rule, unchanged. |
| Outcome | First call of each exchange on 22 tags, 2014 to 2016 ([S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture)) | Seen. We passed their depths through the geometry of a boat to choose the outcome. |
| Reader | `CETI22-027`, `CETI23-157`, `164`, `203`, `203b`, `203c` | Seen, with their echoes. The reader was built on them ([rehearse.py](rehearse.py)). Not in the test. |
| **Test** | The 24 other recordings: `037` and `038` 26 February, `070` 28 February or 1 March, `086` 2 March, `093` and `093b` 2 or 3 March, `104` 3 or 4 March, `109` and `116` 4 March, `131` 5 March, `181` and `184` 9 or 10 March, `190` and `192` 10 March, `205`, `213`, `213b` and `221` to `225` 13 March, `232` and `239` 15 March 2023 | Files as in [this manifest](../paired-opening.sha256) |
| Second line | `163`, `163b`, `163c`, 7 to 9 March | Unread, but the take before `164`, which we had opened. Not in the main count. |

Dates come from the take numbers in the [S120](../../SOURCES.md#s120-dominica-pulse-intervals) workbook, by the name itself or by the dated takes on both sides. The opened recordings are from 7 March (`157`), 7 to 9 March (`164`) and 11 March (`203`) 2023 and 9 July 2022. So only `181` and `184` may share a day with one of them, `164`, 17 takes earlier.

**What we already know of the test recordings:** the marked times, so also which first calls are fast (`070`, `086`, `093`, `131`, `184`, `205`, `213`, `225`, `232`, `239`) and that every recording has a later call at the right distance. We compared checksums. We looked at no sound, pulse interval or echo of theirs.

**What we do not have.** No tag, so the caller is known only by its pulse interval. These are the same waters as in W02 and may be the same families. New are the years, the dives, the platform and the people who marked the clicks. The recordists chose when to press the button, often when a whale dived. And the echo gives the angle to the whale, not its depth.

## Rules

Programs: [below.py](below.py) (steps 1 to 4), [score.py](score.py) (steps 5 to 7).

**1. Calls.** Every row of the first worksheet with at least three cells that read as numbers is a call, and these numbers are its clicks in seconds. Calls are ordered by first click, then by number of clicks. **Fast** means that the fifth click comes less than 0.5 s after the first, **slower** is all else.

**2. Echo row of a call.** First channel, filtered forwards and backwards with a Butterworth band-pass of order 4, 2 to 24 kHz. Each click is moved to the largest absolute sample from 6 ms before to just before 6 ms after its mark. The piece from 0.4 ms before this sample to just before 0.8 ms after it is the click's own copy. We correlate it with the sound that follows, for delays of 0 to 22.5 ms, and divide by its energy, so that delay 0 gives 1. A click too near the start or end of the file for this is left out, and a call needs three clicks that remain. The **signed row** is the median of these correlations over the clicks. The **echo row** is the median of their envelopes (absolute analytic signal), as the maximum in each of 220 bins of 0.1 ms, bin *b* holding delays from *b*/10 ms up to but not including (*b*+1)/10 ms.

**3. Pulse interval.** The delay of the maximum of the signed row from 1.9 ms up to but not including 6.5 ms. A call has a pulse interval if this maximum is at least .10.

**4. Where is the caller?** We search bins 60 to 199, delays of 6 to 20 ms. A late pulse of the same click could pass for an echo. So a bin counts only if it is at least as high as all bins no more than 3 bins away from the point one pulse interval earlier (*b* minus ten times the interval in ms; parts of that stretch below bin 0 are ignored). The highest bin that counts is the echo.

- **Under**: the echo is at least .10 high and at least twice the median of the 140 bins. Its delay is the middle of its bin.
- **Not under**: no such echo, and the median of the 140 bins is at most .05.
- **Unclear**: all else.

With the hydrophone at 15 m, a delay of 6 ms or more means that the whale is at least 8 m deep if it is 20 m away, 11 m at 30 m, 17 m at 50 m and 33 m at 100 m. So *not under* means near the surface or far away.

**5. Judged calls and outcome.** A judged call has at least five clicks and a pulse interval. The same caller's later calls start 10 to 60 s after it, both ends included, and have a pulse interval no more than 0.15 ms away from its own. For all of them step 4 uses the pulse interval of the judged call. The last one that is not unclear decides. The caller **goes or stays below** if it is under there and, when it was under at the judged call too, its delay has not shrunk by more than 1 ms. A shrinking delay is what a rising whale gives. Without a clear later call the call is not judged.

**6. One case per recording, one per trip.** As in W02 the first judged call speaks for its recording. In the order of the names, a recording joins the one before if the take numbers differ by at most 1 and start and outcome are the same. What is left are **trips**: at most 10 with a fast start and 8 with a slower one, unless outcomes differ within a run of takes.

**7. Decision.** Trips with a fast start against trips with a slower start.

- **Held** if at least two thirds of the fast trips go or stay below, at most one third of the slower trips do, the one-sided Fisher p is at most .05, and on the days that have both starts, 9 to 10 March and 13 March, taken together, the fast share is above the slower share.
- **Not testable** if so few trips can be read that even a perfect split would not reach p = .05.
- **Failed** otherwise.

**Why two thirds and not the 80% of #2054.** On the tags 32 of 41 fast first calls were followed by depth. The others were made near the surface, and we expect such cases here. In the opened recordings with a fast first call, two went below and two did not.

**Also reported, whatever comes out:** each recording; each day and start; the count with `163`; the outcome without the condition on the shrinking delay; the state at the call itself as a forecast; the third judged call where the first three start alike; every judged call by recording; the search from 5 and from 8 ms; recordings without a judged call and why.

**Second program.** Another agent writes the whole calculation from this text, without seeing ours. Differences are listed, and a verdict that depends on the program is reported as such.

If it holds, the claim is the second check of the caller stage: a rule recorded in advance held on recordings not used to choose it. Whether other recordings of the same population also count as *transferred* is for the maintainer.

## Does the reading work?

There is no pressure to compare with. What we can say comes from the six opened recordings:

| Recording | Calls under | Not under | Unclear | First judged call | Its outcome |
| --- | ---: | ---: | ---: | --- | --- |
| `157` | 16 | 1 | 1 | fast | below, echo from 7 to 16 ms |
| `164` | 13 | 2 | 0 | fast | below, 13.2 to 12.6 ms |
| `203` | 1 | 79 | 0 | slower | not below |
| `203b` | 0 | 27 | 0 | slower | not below |
| `203c` | 1 | 16 | 1 | fast | **not below** |
| `CETI22-027` | 1 | 70 | 1 | fast | **not below** |

So recordings are nearly all one or the other, and the reader gives a stray *under* in about 1 of 70 calls. In `157` the delay grows from 7 to 17 ms within 16 s, call by call, as it must for a whale that sinks away under the boat. The rule for the start was right in four of these six.

**Within a recording the start did not tell anything.** In `164` slower calls came from below as well, in `203` fast ones from the surface. What this test can show is a tie between how an encounter opens and where the caller goes, not a tie call by call.

## Chances

On the tags, seen from a simulated boat at 20 to 150 m, the outcome came out in 76% of the fast first calls and 30% of the slower ones. With 10 and 8 trips the test would then hold with probability .37. If slower callers near a boat are at the surface more often, as in the opened recordings, 78% and 15% give .70. Without any tie it holds with probability .01. So a failure would weaken the rule for boats but not refute the tags.
