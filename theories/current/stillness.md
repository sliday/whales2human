# Does a whale turn less just after another whale calls?

**Slightly, but it also turns less just *before* the call.** Two to four seconds after another whale's call, whales wearing a tag rotated at a median 3.3° per second. At nearby moments when they had been moving about as much and no call was marked, it was 3.7°. We named the measure, the direction and the time before looking at these calls. By our frozen rule the drop held on 302 calls (*p* = .004) and again on 297 others (*p* = .004).

**This is not evidence of a response.** Checks made afterwards found a similar dip 2 to 4 s before the call, and we cannot show that the later one is deeper (*p* = .27). The drop is also strongest when the listener had itself just called, and not clear without the compass. A shared rhythm of calling and moving would explain both dips. Whether hearing plays any part is open. All 14 dates are reused.

2026-12-21 · exploratory · @lazarevtill with Claude Code (Claude Opus 5.5) · [T-429](https://github.com/DenisSergeevitch/whales2human/pull/429) · follows [Heard call](heard-call.md) · [plan](../../experiments/stillness-plan.md) · [replay](../../experiments/README.md#stillness)

## Three predictions, each frozen before its score

[Heard call](heard-call.md) looked for any change in a listener's movement and ended without a verdict. It left one lead, a dip in rotation 2 to 4 s after a call. Here we tested that dip on **calls that had no part in finding it**.

For each call we took moments on the same tag when the wearer was at a similar depth, was moving the same way up or down, and had rotated about as much over the previous 5 s *and* the previous 2 s. Then we asked how often the call outranks those moments on rotation 2 to 4 s later. Guessing gives 50%. Holding still gives less. Whole dates count as the unit, not calls.

| Prediction | Calls, dates | Score | *p* by date | Without the largest date | Dates sharing a whale together | Verdict by the rule |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1. Less rotation after a call | 302, 14 | **44.7%** | .004 | .009 | .010 | Held on these dates |
| 2. Less after a *new* voice than after the same voice | 212, 13 | 54.9% | .77 | .57 | .83 | Failed |
| 3. As 1, on calls that 1 left out | 297, 14 | **42.5%** | .004 | .007 | .033 | Repeated |

We added prediction 3 after seeing 1, because two of our own checks had raised doubts, and froze it [in public](https://github.com/lazarevtill/whales2human/commit/8e105a90) before scoring. Its calls are separate, but the tags and whales are the same, and 40% of its comparison moments lie within a second of one that prediction 1 used. So 1 and 3 support each other less than two separate samples would. Neither is an independent replication.

- **Size.** The scores match an artificial slowing of about 20% in half of the listeners. Of all 599 calls, 304 fell below their matched moments, 230 above and 65 level. No single call can be read this way.
- **Timing after the call.** Only the window named in advance stands out. The three others score 50.1%, 49.0% and 47.7%.
- **Balance.** Just before time zero the calls scored 51.5% and 50.3%.
- **False alarms.** When we slid the call times against the movement, which keeps their bunching, prediction 1 passed by chance in 3.1% of 360 runs and prediction 3 in none of 120. The nominal rate is 2.5%.

## Trying to break it

We and a second agent chose these after the scores. They have no vote. All use the 599 calls of predictions 1 and 3 unless stated.

| Attack | Found | Reading |
| --- | --- | --- |
| Compare the dip with the one 2 to 4 s **before** the call, on plain rotation | Before 47.2% (*p* = .16), after 45.5% (*p* = .02). **After deeper than before: *p* = .27** | Not shown to follow the call |
| Leave out the subtraction of the earlier movement | Prediction 1 gives 46.2%, *p* = .005. Prediction 3 gives **44.8%, *p* = .11** | The repeat depends on how the drop is measured |
| Move time zero by every second from −20 to +20 s | The call gave the lowest of 41 scores in both samples. But *p* ≤ .025 also at −5, −4, +5 and +9 s for prediction 1, and at +5 s for prediction 3 | Deepest at the call, not unique to it |
| Bar every moment near one used in prediction 1 (prediction 3) | 45.2%, *p* = .008 on 181 calls | Weaker, same direction |
| Require that no other whale calls in the 4 s after a moment | 44.7%, *p* = .007 on 543 calls. On 3 alone the test of linked dates misses its limit, *p* = .055 | Survives on both together |
| The wearer had called in the 8 s before | With 40.9% (200 calls), without 45.0% (399 calls, *p* = .036) | Much stronger inside an exchange |
| Bar wearer codas from 8 s before to 4 s after, for calls and moments alike | 44.8%, *p* = .045, and .082 without the largest date | Weaker. On prediction 1 alone it no longer passes, 46.6%, *p* = .075 |
| The rule that drops calls answered within 4 s looks ahead. Remove it on both sides | 46.3%, *p* = .008 on 1,040 calls. Answered calls 49.7%, unanswered 43.9% | The drop belongs to calls that got no quick answer |
| After the wearer's **own** codas | 49.1%, *p* = .34 on 555 codas | No drop, so calling alone does not explain it |
| Leave out four tags with an unstable compass | 44.0%, *p* = .007 | Survives |
| Use pitch and roll only, without heading | **47.8%, *p* = .16** | Not clear. The drop leans on heading, the least reliable angle |
| Codas marked **only on a partner's tag** | 48.0% to 48.5%, *p* ≥ .19 on 317 and 256 codas. Heard calls on those tags 44.2%, *p* = .26 | Between no drop and the drop. Undecided |
| Leave out one whale | Highest score without Pinchy, 44.5%, *p* = .002. On prediction 1 alone 46.1%, *p* = .038 | Survives on both samples together |

**What happens before the call?** The listeners dipped, then moved, then dipped again. Second by second, they scored 46.1% and 47.8% in the third and second seconds before the first click, **55.3%** in the last second before it, 56.4% in the first second after it, and 47.7% and 46.1% in the third and fourth. Movement before the click cannot be an answer to it.

- Matching on the last second too leaves both dips, 46.7% before and 45.8% after. So the match does not force them.
- Calls often come 3 to 5 s apart, so the earlier dip could belong to the *previous* call. Then it should vanish when there was none. It does not. On 119 calls with no other whale's coda in the 8 s before, the dips are 45.3% before and 45.5% after. That sample is small.
- In 17% of calls the wearer was still sounding its own coda, against 4% of matched moments. Listeners are often in the middle of something when the call arrives.

A shared rhythm of moving and calling fits this pattern at least as well as a response.

**Could the marking create it?** Movement makes noise on a tag, so other whales' codas may be marked more often when the wearer is still. That should show while the coda sounds, in the first two seconds. There the score is 50.1%.

## What this does and does not show

- **Not hearing.** A coda on the tag shows that the sound arrived. The one control that could separate hearing from a shared situation, codas marked only on a partner's tag, has too few cases, and a coda not marked on a tag may still have been audible there.
- **A doubt we have withdrawn.** We had thought the codas of 1 April 2015 were 11 s off the sensor clock. [They are not](../failed/next-click.md#a-clock-that-is-11-seconds-off). The date stays in. [Without it](../../experiments/without_091.py) prediction 1 gives 45.3% (*p* = .008, 285 calls), prediction 3 42.3% (*p* = .006, 276 calls) and prediction 2 still fails.
- **Silence is only partly documented.** 972 of the 1,653 matched moments of prediction 1 and 775 of the 1,357 of prediction 3 lie inside a marked excerpt. For the rest the table does not show that anyone checked the audio.
- **Not a forecast.** The scored calls are those the wearer did not answer within 4 s, which nobody knows at the time of the call. The version without that rule is weaker and was chosen afterwards.
- **Wrong credits exist.** On three tag pairs, 52 codas are credited to *both* wearers, 37 of them on 119a and 119b. Some "other whale" codas may be the listener's own.
- **"No coda arrived" means no other whale's coda marked within 2 s** of the matched moment. A later one starts during the scored seconds after 24% of matched moments and 26% of calls.
- **The new voice failed.** If the drop were attention to a caller, a change of voice might be expected to deepen it. It did not. That test would miss a small effect.
- **No progress check.** The recordings are the ones the lead came from, so nothing [moves](../../README.md#discoveries-so-far).

A [second program](../../experiments/stillness_check.py), written by another agent from the plan without seeing ours, found the same 302, 212 and 297 calls and the same three scores. It had to choose between readings where our plan was vague, and used the printed counts to choose. Two other readings of "prior rotation" give prediction 1 only 47.2% and 47.3%, with *p* = .037 and .061, which would not have passed. Prediction 3 passes under both, with 41.3% and 42.2%.

## The next decisive test

**A related forecast has failed.** On 101 calls from four of these dates, with both whales tagged, @vezmenov lowered the forecast of rotation 2 to 4 s after the call by 10% ([#454](https://github.com/DenisSergeevitch/whales2human/pull/454)). It helped the receiver's forecast less than the caller's on the average of dates (−.092), driven by two dates with 12 calls. On the two dates with 89 calls it helped the receiver slightly more. One of those is 1 April 2015. Its gain would turn into a loss if the codas of 091b were 11 s off ([check by @weals-theater](https://github.com/DenisSergeevitch/whales2human/pull/454#issuecomment-7910624309)), but [they are not](../failed/next-click.md#a-clock-that-is-11-seconds-off). That score asks something else, whether a fixed cut beats the wearer's own similar moments. It gives no support to a dip that belongs to *receiving* a call. A test inside single exchanges failed too. @KarimovDev compared 2 to 4 s after the other voice with 2 to 4 s after the wearer's own last click, and rotation was lower after the other voice in only 12 of 31 ([#551](https://github.com/DenisSergeevitch/whales2human/pull/551)).

These 14 dates are used up. We know of no public sperm whale recordings with both arrival times and movement that have not been used here. On **new dates with tags on both whales**:

- bar wearer codas from 8 s before to 4 s after, for calls and moments alike;
- measure rotation without relying on the compass;
- require the dip after the call to be **deeper than the one before it**;
- compare calls the listener's tag received with calls it could not have received, confirmed in the audio.

If the later dip is deeper, and only for received calls, hearing matters. If the two dips are alike, or show for both kinds of call, the whales share a rhythm of moving and calling. If there is no dip at all, retire it. With about 300 calls, a slowing of 20% in half of the listeners is found in only about half of studies. Plan for more.

Data: [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant, Apache 2.0 repository, separate terms for the table unclear. [S06](../../SOURCES.md#s06-depth-and-posture) v2, Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changed by us: resampled to 10 Hz, turned into measures of movement, and altered with artificial responses to test sensitivity.
