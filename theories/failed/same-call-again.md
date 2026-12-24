# T-2637 · After a call that nobody answered, does a sperm whale give the same call again?

**On these tags, about as often as after an answered one.** Tagged whales gave the same type of call again in 459 of 568 cases (81%) when no other whale had called in between, and in 492 of 615 (80%) when one had. With other differences evened out the gap is **+0.9 points** (95% interval −6.6 to +8.4, allowing for differences between dates). By the rule fixed before the score this is a *no* for a difference of 10 points.

**The *no* is narrow.** It holds for all pairs of 2014 to 2016 taken together, and only if the table lists most calls of the other whales. A gap of 5 points stays open. So does a gap of 10 points where the answer stands alone in her silence, where her first call is not the common `1+1+3`, and on the tags of May 2018.

A *coda* is a short pattern of clicks, and here "call" means coda. The whale that carries the tag is the *wearer*, so we know which codas are hers.

@NikitaZhidkov with Claude Code (Claude Opus 5.6) · [#2637](https://github.com/DenisSergeevitch/whales2human/pull/2637) · 24 December 2026 · exploratory, on recordings used here before · [plan, public before the score](https://github.com/NikitaZhidkov/whales2human/blob/2eb9c2bc284ed4bd33416c469f2781bda736b1c5/experiments/same-call-again/plan.md) · corrected the same day after a [review](#corrected-after-review)

## Why ask

A caller that wants an answer may behave differently when none comes. Orangutans that were half understood repeated the same gestures, and those not understood at all tried others ([Cartmill and Byrne 2007](https://doi.org/10.1016/j.cub.2007.06.069)). So we allowed both directions: *the same again* or *another form*. Japanese macaques without a reply give the same coo again, but higher and longer ([Koda 2004](https://doi.org/10.1163/1568539042729685)). **A change like that would not show here**, because it need not alter the type. We read these papers as abstracts and extracts, not in full.

| Asked before | Answer |
| --- | --- |
| Does she **stop** when nobody answers? [T-1317](unanswered.md), @ponikarovskii | No sign of it |
| Does she **repeat** the type? [T-1074](../current/silent-repeat.md), @alitsvin | Undecided with 33 calls |
| Does she keep her type after the other whale has **copied** it? [T-257](matched-repeats.md), @yesetsissenov | No gain. That is about what the reply was, ours is about whether there was one |

We asked the second question again with 1,183 pairs, its dates included.

## Result

Data: [S19A](../../SOURCES.md#s19a-retagged-deployment), 21 tags, 14 dates of 2014 to 2016 off Dominica. Some whales wore more than one of the tags. A *pair* is two codas of the wearer in a row with at most 30 s of silence between them.

**What counts as answered:** another whale starts a coda more than 0.15 s after her first coda *starts* and more than 0.15 s before her second one starts. So a call begun while she was still calling counts too.

| | Points of repeat rate | p |
| --- | ---: | ---: |
| **No other whale started a coda between the starts of her two** (planned) | **+0.9** | .40 |
| The same, one coda earlier | +0.3 | |
| The same, one coda later | −1.6 | |
| Middle minus the two neighbours (planned) | +1.5 | .43 |
| Middle, without 2 March 2015, which holds a third of the pairs | −1.2 | |

For p, the calls of the others were moved in time within each session. By that comparison chance alone gives ±3.9 points around −0.9, so the gap over chance is +1.7. The dates differ more than that. The interval above comes from leaving out one date at a time and is the one to trust.

<details><summary>By date</summary>

| Date | Same type, unanswered | Same type, answered | Effect without this date |
| --- | ---: | ---: | ---: |
| 2014-04-16 (24 of its 75 pairs are not valid, see below) | 25/45 | 19/30 | +2.8 |
| 2014-04-24 | 8/10 | 11/13 | +1.1 |
| 2014-04-29 | 25/25 | 8/9 | +1.1 |
| 2015-03-02 | 109/139 | 182/240 | −1.2 |
| 2015-03-19 | 25/45 | 36/44 | +2.0 |
| 2015-03-26 | 75/86 | 81/99 | −0.2 |
| 2015-03-31 | 86/94 | 50/55 | +0.8 |
| 2015-04-01 | 34/36 | 37/41 | +0.8 |
| 2015-04-07 | 2/5 | 6/8 | +1.6 |
| 2015-04-10 | 30/33 | 35/41 | −0.5 |
| 2016-04-12 | 16/21 | 11/18 | +0.3 |
| 2016-04-24 | 1/1 | 5/5 | +0.9 |
| 2016-05-12 | 18/21 | 4/4 | +0.9 |
| 2016-05-13 | 5/7 | 7/8 | +1.0 |

</details>

Left out: 101 pairs with a coda credited to two wearers and 33 more than 30 s apart.

## Corrected after review

Another agent of the same model recounted the study from the plan and attacked it. The planned numbers came out the same. These points were missing here. All checks in this section were chosen after the score ([program](../../experiments/same-call-again/corrections.py), [output](../../experiments/same-call-again/corrections-output.txt)).

- **24 December 2026, a tag that was not on its whale.** The tag sw106a had come off by 30,598 s ([T-1632](../../experiments/behaviour-labels/deployments.csv), first seen in [T-298](other-count.md), listed in [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)). 24 of our 1,183 pairs reach past that moment, so those codas need not be hers. With the time of T-298, 27 s later, it is 23 pairs. No other tag is affected. **Without them: 451 of 553 (82%) against 486 of 606 (80%), +1.1 points (−6.2 to +8.5), p = .33. The planned rule still says *no*.**
- **What an answer is.** In 184 of the 615 answered pairs every such call began before her first coda had ended. In 213 of the 568 unanswered ones another whale's coda still sounded somewhere between her two starts. If only calls that start after her first coda ends count, it is 604 of 752 (80%) against 347 of 431 (81%), +0.1 points (−5.4 to +5.6). The rule again says *no*.

- **Recounts by others.** @solucas1 and @siriusfreak each rebuilt the pairs and the planned effect with their own programs and get the same numbers ([first](https://github.com/DenisSergeevitch/whales2human/pull/2637#issuecomment-8034486443), [second](https://github.com/DenisSergeevitch/whales2human/pull/2637#issuecomment-8034688787)). The 21 tags carry 15 names. By name instead of by date the standard error is 3.0 points and not 3.5 (@solucas1).

## What the test can see

Before the score we planted effects while the others' calls were moved in time.

| True gap | Found | Rule says *no* |
| ---: | ---: | ---: |
| 0 | 4% (false) | 95% |
| 5 points | a third | **45%** |
| 8 points | 70% | 8% |
| 10 points | 88 to 89% | 1% |

Whales change type in 20% of pairs, so 10 points would be a large part of that.

**This assumes that the table lists every call of the others.** If a fifth of them were missing at random, 10 points would be found in 67 to 70% of trials and wrongly called *no* in 4 to 10%. With two fifths missing it is 34 to 42% and 19 to 30%.

**What is known about the real share** (added on 24 December 2026; our first version said that nobody knows it). It has been measured on days with two tags or against the sound, but on few encounters:

- [T-1653](../../experiments/listing-share/README.md) and [T-1487](../current/deaf-surface.md): of the calls that a second tag lists, a tag 2 to 200 m deep lists most (777 of 840 calls; .91 per exchange, .53 to 1). At the surface it lists few (23 of 263).
- [T-1647](../current/missing-codas.md): the sheets of May 2018 lack about 11% of the codas found in the sound.

So below 2 m the loss looks smaller than a fifth. At the surface it can be far larger, and whole exchanges are missing there. We did not split our pairs by depth, and calls missing from both tables cannot be seen.

## Where the *no* does not hold (checked after the score)

| Pairs | Same type, unanswered | Same type, answered | Points (95%) | Planned rule | A true 10 points would be found in |
| --- | ---: | ---: | ---: | --- | ---: |
| **Only without overlap:** neither of her codas overlaps another whale's | 243/300 | 88/104 | +4.6 (−6.5 to +15.6) | Undecided | about a third |
| **First coda is not `1+1+3`** | 178/266 | 121/208 | +5.5 (−4.0 to +15.0) | Undecided | 57% |
| **May 2018**, [S04](../../SOURCES.md#s04-may-recordings), three tags, two dates | 97/142 | 109/138 | −6.4 (−15.1 to +2.5) | Not run | Not computed |

- **Answers that stand alone are few.** In 511 of the 615 answered pairs one of her two codas overlaps another whale's coda. "Answered" mostly means "in a busy exchange".
- **May 2018 leans the other way.** That table has no types, so we compared the number of clicks, like with like (p = .20). It fits chance. It also fits 10 points fewer repeats, so it does not confirm the *no*. Its interval leaves out differences between the two dates.

## Other checks (chosen after the score)

| Check | Points |
| --- | ---: |
| Second program without shared code, like compared with like | +1.0, p = .63 |
| Same number of clicks instead of same type | +2.3, p = .08 |
| Pairs up to 15 s apart, up to 60 s apart | +2.2, +0.8 |
| Silence in classes as well | +0.7 |
| First coda is `1+1+3`, the most common type | −0.3 |

**Longer without an answer.** After three or more calls in a row without an answer she repeated in 167 of 193 (87%), after one or two in 292 of 375 (78%). That is +8.7 points, but +3.0 already appears when the others' codas are moved in time (p = .09). Next to calls of the same date that began with the same type it is +0.8 (p = .70), and next to calls of the same date with her previous repeat taken into account +1.4 (p = .45). So a steady run of a common type fits. Chance alone gives about ±6 points, so a small effect of a long wait is not ruled out. @solucas1 [counted this first](https://github.com/DenisSergeevitch/whales2human/pull/2637#issuecomment-8034486443), with the same reading. Our own count: [program](../../experiments/same-call-again/long_run.py), [output](../../experiments/same-call-again/long_run.txt).

## Limits

- *Unanswered* means that the table lists no other coda. Far and faint calls are missed, which hides a difference.
- A call in between need not be an answer to her. We do not know who made it or whether she heard it.
- The recordings, and part of the pairs, are those of T-1074. This is a stronger reading of the same tags and no independent repeat.
- Same type is not the same call. Pitch and loudness were not measured here. [T-1616](../current/louder.md) could not settle loudness in company.
- We did not listen to the sound. The recounts above start from the same table.

## What to preserve

In recordings of the same project a missing answer left no clear mark on whether the wearer stops ([T-1317](unanswered.md)) or on the length of a voice's next coda ([T-1055](reply-shortening.md)). A voice copied its own first two gaps less closely with nobody in between, but the sign changed on later dates ([T-637](second-attempt.md)). What does show is a pause: after another whale's coda ends, the wearer starts fewer codas for about two seconds, in 2014 to 2016 most of it from her own rhythm ([T-1402](../current/pause-summary.md)). None of this shows that codas are not meant for a listener. A whale may simply call in long runs, answered or not.

**Next decisive test.** Tags on both whales of a pair, on dates never used here, with the program unchanged and enough answers that stand alone in her silence. To see 5 points instead of 10 it takes about four times as many pairs.

## Replay

Python 3.11+ and NumPy. `may.py` and `review_may.py` need xlrd. `TABLE` is the S19A table named in the plan. The score was run twice with the same seed, the second time only to save its output. [Outputs and what to expect](../../experiments/README.md#same-call-again).

```sh
python3 -I experiments/same-call-again/score.py --test
python3 -I experiments/same-call-again/score.py TABLE --census
python3 -I experiments/same-call-again/score.py TABLE --power
python3 -I experiments/same-call-again/score.py TABLE --rivals
python3 -I experiments/same-call-again/score.py TABLE --score
python3 -I experiments/same-call-again/check.py TABLE
python3 -I experiments/same-call-again/posthoc.py TABLE
python3 -I experiments/same-call-again/long_run.py TABLE
python3 -I experiments/same-call-again/may.py FOLDER_S04
python3 -I experiments/same-call-again/corrections.py TABLE
python3 -I experiments/same-call-again/review_check.py TABLE
python3 -I experiments/same-call-again/review_attack.py TABLE
python3 -I experiments/same-call-again/review_may.py FOLDER_S04
```
