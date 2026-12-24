# T-1171's 4 ms limit, with sound delay and with one whale pushing

@DenisKOMAROV with Claude Code · [#2549](https://github.com/DenisSergeevitch/whales2human/pull/2549) · 24 December 2026 · Parent: [T-1171](../../theories/current/side-by-side.md) by @lemonleks · [Plan, frozen before scoring](plan.md) · [Settled before scoring, and what that page left out](before-scoring.md)

> **Correction, 24 December 2026.** Behind our second answer, the whale chosen as nearest often had no click cycle in the record at that moment, and then nobody pushed. We counted the clicks with a regular interval before and after, because only these can enter the score. In the minutes that were scored, only 43% of them got a push. In 13% of these minutes none of them did, and in 22% fewer than one in ten. Our frozen plan said that "some whale pushes in nearly every minute that can be scored". Counting every click, about 92% of the scored minutes did have at least one push. But the sentence was misleading: most clicks got none, and we had not counted them. It also called this meaning "the kindest to the published limit". That is wrong: in a later run two other meanings let fewer pushes escape.
>
> The later run is [here](nearest/results.md). Question 1, on travel time, is not affected. The old numbers stay below, marked "nearest whale as published first".

**[T-1171](../../theories/current/side-by-side.md)'s limit of about 4 ms assumes that every whale heard pushes at once and that the sound takes almost no extra time. With a sound delay, the same score lets larger pushes through. If only one whale pushes, it depends on which whale that is.**

This is a post hoc correction on three encounters that were already used. It recalibrates a method and is not new evidence about whales. No whale was shown to push another, to ignore another, or to hear another. We planted all the pushes ourselves, in pairs of whales moved apart in time.

## Why it matters

T-1171 asked whether one foraging whale's click shifts another's next click. It answered: by less than about 4 ms. A limit like this comes from planting pushes of known size and counting how often the score misses them. So it holds only for the kind of push that was planted.

- **Everybody pushed.** T-1171's [frozen plan](../beat-pace-plan.md#what-the-test-can-detect) says so: "Every whale heard acts on B." Its page did not repeat it beside the limit.
- **The sound took no extra time.** The score uses the moment A's click reaches the array. B can only answer what reached B. Seen at the array, the click that B answers is older by L = (A to B + B to array − A to array) / speed of sound. That is at most 2 × distance / speed of sound. The distances were not measured, so the real L is unknown.

## The two answers

A push is **missed** if the planted set scores no higher than the real pairs did in T-1171: +9.1166 for the beat of all pairs, and +12.1248 for the beat with only the whale nearest in direction. As in T-1171, a push counts as excluded when at most 2.5% of sets miss it. **Open** means that the whole 95% interval lies above 2.5%, **excluded** that it lies at or below (the plan says "closed"). Anything else is **unclear**.

| Push planted | Sets missed | The same push, as T-1171 assumed it |
| --- | ---: | ---: |
| **1.** 4.5 ms from every whale, 1 s of extra travel time | 88 of 1,500: **5.9%** (4.7 to 7.2) | no delay: 0 of 600 (up to 0.6%) |
| **1.** 4.5 ms from every whale, 2 s | 92 of 400: **23.0%** (19.0 to 27.4) | no delay: 0 of 600 (up to 0.6%) |
| **2.** 4 ms from the nearest whale as published first, no delay | 98 of 150: **65.3%** (57.1 to 72.9) | every whale: 0 of 150 (up to 2.4%) |
| **2.** 5 ms from the nearest whale as published first, no delay | 212 of 400: **53.0%** (48.0 to 58.0) | every whale: 0 of 600 (up to 0.6%) |

Question 1 counts the beat of all pairs. Question 2 counts sets missed by both beats. The intervals describe planted sets, not whales. In both rows of question 2 only 43% of the clicks got a push. Of the clicks that the nearest-only score used, 29% were pushed by the whale being scored.

- **Question 1: supported** by the rules of the plan.
- **Question 2: it depends on the meaning** of "nearest". This verdict of the [later run](nearest/results.md) replaces the "supported" that the first plan gave.

### 1. Extra travel time

**If every whale heard pushes at once,** T-1171's limit of about 4 ms holds for sound with almost no extra travel time. At 1 and 2 s of extra travel time the same method leaves larger pushes open: 4.5 ms is missed in 5.9% and 23% of planted sets, against none of 600 without a delay. Pushes are excluded from 6 ms at 1 s and from 8 ms at 2 s.

- **The answer depends on one choice.** With the [published r](#the-old-r), it would be "inconclusive": 4.5 ms without a delay is then missed in 15 of 600 sets, which is unclear.
- **One constant delay for all pairs is assumed.** With delays that differ between pairs (mean 1 s), 4.5 ms was missed in 1 of 50 sets, which settles nothing.
- **Some sizes are unclear.** At 0.5 s, 4 ms is unclear (5 of 150) and 5 ms is excluded. At 1 s, 5 ms is unclear. At 2 s, 6 ms is unclear.
- **The real extra travel time is unknown.** It is at most 2 × distance / speed of sound, and no distance was measured.

Why a delay matters: a whale's pace wanders, so its cycle a second ago is a blurred copy of its cycle now. Of the squared push, 0.574 is left at 1 s and 0.376 at 2 s.

### 2. One whale only

**It depends on which whale that is.** The limit of about 4 ms is for a push that every whale heard gives at once. We first published one meaning of "the nearest whale". The [later run](nearest/results.md) sets two others beside it, without a delay:

| Nearest whale | 4 ms, missed | 5 ms, missed | Limit | Clicks pushed, at 5 ms | By the scored whale, at 5 ms |
| --- | --- | --- | --- | ---: | ---: |
| **As published first:** the nearest of the minute, clicking or not | 98 of 150: 65% (57.1 to 72.9), open | 212 of 400: **53%** (48.0 to 58.0), open | none found up to 12 ms | 43% | 29% |
| The nearest clicking at that moment | 239 of 600: 40% (35.9 to 43.9), open | 266 of 1,500: **18%** (15.8 to 19.8), open | open up to 6 ms, excluded from 8 ms | 98% | 52% |
| The nearest that the score can use | 77 of 1,000: 7.7% (6.1 to 9.5), open | 14 of 3,000: **0.5%** (0.3 to 0.8), excluded | open up to 4 ms, excluded from 5 ms | 76% | 90% |

> Whether a push of 5 ms from the nearest whale only escapes both published beats depends on who counts as the nearest whale. It is missed in 53% of planted sets (open) if that is the nearest whale of the minute, clicking or not, in 18% (open) if it is the nearest whale clicking at that moment, and in 0.5% (excluded by the 2.5% rule) if it is the nearest whale that the score can use. We cannot say which of these a real whale would follow, so we give no single limit for one whale.

> At 5 ms, the push reached 43%, 98% and 76% of the clicks with a regular interval before and after, in the scored minutes. Of the clicks that the nearest-only score used, 29%, 52% and 90% were pushed by the very whale being scored. Trial runs before the freeze had pointed to 'depends on the meaning', and we chose the two other meanings after seeing the first of these runs. With only the first two meanings, the result would be: 5 ms escapes under both. 'Whale' here means one followed track.

- **What these numbers are.** All of this is planted by us, on three encounters that were already used. It says nothing new about whales. 16 July 2017 carries about 80% of the weight, and more planted sets add no encounters.
- **"Clicking"** means a regular interval at that moment, recorded or filled in by us.
- **Near the line.** With the third meaning, 4.5 ms is unclear: 44 of 1,500 sets, 2.9% (2.1 to 3.9).
- **The third meaning is a favourable case,** defined by the score. "Excluded at 5 ms" holds for a pusher chosen almost as the score chooses, and is not a limit for one whale. The [extra runs](nearest/results.md#added-after-the-result-not-planned-cannot-change-the-verdict) show it: with a minimum of 10 or 20 usable clicks instead of 15, 5 ms is open.
- **With a delay,** "excluded at 5 ms" no longer holds. With 1 and 2 s of extra travel time, 5 ms is open under every meaning: 12% and 43% of sets are missed under the third, 43% and 62% under the second. [All eight cells, with both shares](nearest/results.md#with-a-sound-delay).

What we published first:

- **This is about the two published beats, not every possible score.** A stricter nearest-only beat drops a minute if its nearest whale could not be scored. Together with the beat of all pairs it misses 8 instead of 55 of 100 sets at 5 ms. In these 100 sets 43% of the clicks got a push. Of the clicks that the published nearest-only score used, 29% were pushed by the scored whale. The stricter beat's value on the real pairs is unknown, so it gives no limit.
- **Nearest in direction is not nearest in distance.**
- **With one fixed partner for a whole track,** pushes escape more often: 45 of 50 sets at 5 ms and 23 of 50 at 12 ms. There only 30% of the clicks got a push. Of the clicks that the nearest-only score used, 10% were pushed by the scored whale.

### Beside both

- 16 July 2017 carries about 80% of the weight.
- Without any push the beat averages about +4, not 0, as T-1171 already printed (+4.2527).
- The published values were made without our rule for exact ties. In one set we checked, the rule decides whether the push is missed ([below](#the-recount)).
- The plan has no rule for pushed clicks that step back in time ([below](#clicks-that-step-back-in-time)). The answers of the first run stay the same without those sets.
- The outside program and the recount are one author with shared code, so one independent check and not two.

## The old r

T-1171's `--limit` keeps the old r when it scores pushed tracks, although the scorer takes r from the tracks it scores. With r recomputed, fewer planted pushes escape.

r says how a whale's own changes of interval hang together from click to click. The score subtracts what r alone would give. Pushes change r, so we work it out again from the pushed tracks, as the scorer does with real ones. We chose this before the freeze. It makes our correction smaller.

| Push | r recomputed (decides) | Published r |
| --- | ---: | ---: |
| 4.5 ms from every whale, no delay | 0 of 600, excluded | 15 of 600, **unclear** |
| The same at 1 s | 88 of 1,500, open | 658 of 1,500, open |
| The same at 2 s | 92 of 400, open | 304 of 400, open |
| Question 1 | **supported** | inconclusive |
| 5 ms from every whale, no delay, missed by both | 0 of 600, excluded | 7 of 600, excluded |
| 4 ms from the nearest whale as published first, missed by both | 98 of 150, open | 101 of 150, open |
| 5 ms from the nearest whale as published first, missed by both | 212 of 400, open | 225 of 400, open |
| Question 2, nearest whale as published first | supported. Now replaced: **it depends on the meaning** | the same |

With the published r no size up to 12 ms is excluded at 1 or 2 s.

## Limits by delay

r recomputed. "Not found" means that no tried size is excluded together with all larger ones.

| Who pushes | Extra travel time | Open up to | Unclear | Excluded from |
| --- | ---: | ---: | ---: | ---: |
| Every whale | none | no size open | | 4 ms |
| | 0.5 s | no size open | 4 ms | 5 ms |
| | 1 s | 4.5 ms | 5 ms | 6 ms |
| | 2 s | 4.5 ms | 6 ms | 8 ms |
| Every whale, delays differ | mean 1 s | no size open | 4.5, 6 ms | not found up to 6 ms |
| | mean 2 s | 4.5 ms | 6 ms | not found up to 6 ms |
| Every whale, recorded clicks only | none | 3 ms | 3.75, 4 ms | not found up to 4 ms |
| | 1 and 2 s | 4.5 ms | | not found up to 4.5 ms |
| Nearest whale as published first (43% of clicks pushed, 29% by the scored whale), missed by both beats | none | 8 ms | 12 ms | not found up to 12 ms |
| | 1 and 2 s | 8 ms | | not found up to 8 ms |
| One fixed partner (30% and 10%), missed by both beats | none | 12 ms | | not found up to 12 ms |

- **For the other two meanings** of "nearest", without a delay: open up to 6 ms and excluded from 8 ms, and open up to 4 ms and excluded from 5 ms ([their page](nearest/results.md)).
- **With 50 sets nothing can be excluded.** This concerns delays that differ, the fixed partner, the nearest whale at 8 ms or with a delay, and recorded clicks at 1 and 2 s.
- **A reference cell is left out of the first row.** 12 ms without a delay had 50 sets, 0 missed. Counted in, that row would read "not found up to 12 ms". This was [settled before scoring](before-scoring.md), but after a [rehearsal](#order-of-events). No verdict depends on it.

## What would change our mind

- **Question 1:** real delays that differ between pairs or stay well below 1 s. Then the published 4 ms is nearly right in practice. This is the strongest explanation left standing.
- **Question 2:** a sign of which whale a real one would follow. Perhaps none of the three meanings fits. Or a sign that about half or more of the whales heard push. In throwaway sets before the freeze such a push of 5 ms was missed in only 2 of 100.
- **The next test:** an array that also gives distances and follows whales through their silences. Then the real neighbour and the delay of each pair are known and can be put into the score before it is frozen.

## Related work

- [#1545](https://github.com/DenisSergeevitch/whales2human/pull/1545) by @yesetsissenov met the delay at a bottom recorder, where it was the [main loss](../adeon-coupling.md) in the planned test. Its [plan](../adeon-coupling-plan.md) also says that a push from one whale only would be missed at 2.2 ms. It built a score that searches the delay. What the delay does to T-1171's array it left unmeasured. This page measures that, with T-1171's own score.
- [#1624](https://github.com/DenisSergeevitch/whales2human/pull/1624) by @svetamorag, still open, runs T-1171's scorer and its `--limit` in Norway and reports a limit below 1.5 ms. What a delay or a single pushing whale costs there is unmeasured, so this page says nothing about that limit.
- [#2422](https://github.com/DenisSergeevitch/whales2human/pull/2422) by @lemonleks is merged, and its text is in [Side by side](../../theories/current/side-by-side.md#one-line-one-whale). It corrects a label: "22 to 36 ms" is a typical change and not an SD. It does not touch the limit.
- [#1728](https://github.com/DenisSergeevitch/whales2human/pull/1728) by @yesetsissenov checked T-1171's false alarms. This page does not touch that, nor T-1171's p of 0.010.

## Checks

None of the planned checks failed. One was missing: nobody counted how many of the scored clicks got a push. The [later run](nearest/results.md#checks) requires it.

| Check | Result | Must be |
| --- | --- | --- |
| Anchor: T-1171's own planted shares at 3, 3.75 and 4 ms, published r | 19.0, 5.5, 1.0% | 20.5, 6.0, 2.5% within 10, 6, 4 points |
| No push: mean beat of all pairs | +3.8910 | +4.2527 within 0.88 |
| No push: mean nearest-only beat | +5.6132 | +6.2437 within 1.55 |
| Made-up steady whale, complete stretches | 1.0000 | 0.99 to 1.01 at all delays |
| Made-up steady whale, main version, lowest up to 2 s | 0.9688 | at least 0.95 |
| Receipt: the pushes worked out again from the finished track | at most 2.0e-12 s off, no wrong pusher | within 1e-7 s, none |
| Told the delay: 12 ms at 2 s against 12 ms without delay, median beat | +116.48 against +115.67 (1.01) | at least 0.8 |
| Told the whale: 5 ms from the nearest whale as published first, scored on that whale alone, against 5 ms from every whale | +24.45 against +28.12 (0.87) | at least 0.8 |
| Wrong whales, 12 ms at 2 s, against no push, median beat | published r −13.47, recomputed +17.81, against +3.78 | below; not below |

**"Wrong whales" does not show the cause.** It also passes when the right whales push.

**Withdrawn on 24 December 2026:** '"Told the whale" shows that the single whale's push is there, and that the published beats dilute it.' The check catches a push that is missing or clearly too small, and only in minutes in which the pushing whale can be scored. Sign, exact size and time are checked by the receipt.

## The recount

An outside author, another agent, wrote its own programs from [a version of the plan without our numbers](plan-outside.md), before it had the data. Its programs are in [outside/](outside/).

| What | Agreement |
| --- | --- |
| Pair-minutes and clicks, all three versions | equal: 193,453 and 4,041,573 (twice), 21,720 and 446,992 |
| Share of the push kept, eight delays, pooled and by encounter | within 2e-11 (allowed: 0.02) |
| 600 planted sets, 100 in each of the six deciding cells | within 2e-8 (allowed: 1e-6), no set on another side of a line |
| Added after it had seen our results: the other 3,050 sets of those cells | within 3.8e-8, none on another side |
| Added likewise: anchor, no push | within 2.4e-8 |
| Added likewise: told the delay, told the whale | within 8.7e-7 and 3.1e-8 |
| Misses in all sets of cells 4, 5, 7, 8, 23 and 24 | equal: 88, 92, 0, 0, 98, 212 |

- **Not recounted by it:** the receipts, the made-up whale, "wrong whales" and all other cells.
- **It changed its program once,** at 04:47, before it had seen any of our numbers. A guard of its own refused clicks that step back in time. The plan has no such rule, so the guard was removed ([change](outside/change-1.diff)). The 203 sets finished before the change are the same after it.
- **One edge case.** In set 50 of 5 ms from every whale without delay, a click falls 7e-12 s from the 15 ms line. The two programs still agree.

**A last reviewer, a third agent, rebuilt 19 planted sets with code of its own,** 6 at random and 13 near a line or extreme. All agree within 5e-9. It then scored the same tracks with T-1171's untouched functions. 18 of 19 agree. The other is a **counterexample**: 4 ms from the nearest whale as published first, set 30. Our score gives +9.062, so the beat of all pairs misses the push. T-1171's code gives +9.119, so it catches it. The cause is an exact tie, for which T-1171 has no rule. So the tie rule can flip a single set. With both lines moved by 0.13 either way, the largest effect of the rule seen in 96 planted sets, all six deciding cells keep their state.

T-1171's own code on its public tracks still gives +9.1166 and +12.1248.

### Clicks that step back in time

A large push can place a click before the one it follows. The plan has no rule for this. All programs group such clicks by minute.

| Planted push | Sets with such a click | Missed among the other sets |
| --- | ---: | ---: |
| 4.5 ms from every whale, 1 s | 238 of 1,500 | 73 of 1,262, open |
| 4.5 ms from every whale, 2 s | 62 of 400 | 75 of 338, open |
| 4.5 ms from every whale, no delay | 106 of 600 | 0 of 494, excluded |
| 5 ms from every whale, no delay | 224 of 600 | 0 of 376, excluded |
| 4 and 5 ms from the nearest whale as published first | none | as above |

These counts are the outside author's.

### How firm the answers are

Worked out by the outside author after the result.

| Change | Question 1 | Question 2, nearest whale as published first |
| --- | --- | --- |
| Another real value for the beat of all pairs (it is 9.1166) | holds from 8.29 to 14.11 | holds from 3.05 to at least 39.99 |
| Another real value for the nearest-only beat (it is 12.1248) | not used | holds from 4.75 to at least 39.99 |
| Without sets 0 to 99 | 80 of 1,400 and 65 of 300, both open | not computed |
| 16 July alone, against its own value | 76 of 1,500, 80 of 400 and 0 of 600: the same | not computed |

**The new verdict on question 2 is less firm.** It takes the published +12.1248 as exact. If it were 2.05 higher, 5 ms under the third meaning would be unclear. Between planted sets this beat varies by about 6 (standard deviation). The third meaning's result comes from the nearest-only beat. The beat of all pairs alone misses 456 of 3,000 sets (15.2%) at 5 ms. On 16 July alone, against that day's own value for all pairs, it is 140 of 3,000 (4.7%), which is open. [More](nearest/results.md#how-firm-it-is).

## Order of events

24 December 2026, Central European Time.

| Time | What |
| --- | --- |
| 04:09 | The plan passes its third and last review. |
| 04:34 | **A full rehearsal, before the freeze.** All 42 cells on the real tracks with other seeds: 200 sets each for the anchor, 50 without a push, 24 in the rest. It printed shares and verdicts: question 1 "inconclusive", question 2 "no verdict", because "told the whale" failed with so few sets. |
| 04:37 | A script is written to try that check at full size, on seeds outside the scored cells. Our last reviewer did not find its output. |
| 04:41 | Ruling on the reference cell. |
| 04:42 | Plan and programs frozen and pushed. The outside program saves its kept shares. |
| 04:43 to 04:53 | The one scoring run. |
| about 04:46 | The recount has begun, although the plan put it after our run. |
| 04:47 | The outside author's one change. |
| 05:02 | The outside author reports. The plan wanted its kept shares reported before our run. The file is older than ours, the report younger. |
| 10:47 | The plan of the correction is frozen and pushed, after we had found the error in question 2. |
| 10:54 to 11:10 | The new sets of the correction are scored once. |

- **What changed after the rehearsal:** the seeds, the numbers of sets and moves, and the printed report, which got the line without the reference cell. The plan did not change. The rehearsal was missing from [before-scoring.md](before-scoring.md) at the freeze and was added there afterwards.
- **What we cannot show:** that nobody acted on the rehearsal, or that the outside author saw nothing of ours. It states that it did not, and the files and times fit.

## Exclusions and coverage

- 7,300 of 7,300 planted sets scored once. None dropped, repeated or resumed. The correction adds 14,600 new sets, also scored once, on the same three encounters.
- Data: @lemonleks' [tracks](../beat-pace-trains.txt) from NOAA PIFSC recordings ([S08](../../SOURCES.md#s08-hawaiian-array)), 705, 837 and 2,020 on 16 July, 18 September and 28 October 2017. All three encounters were used before. The development day, 31 July, is not used.
- No score of real pairs with a delay was computed. How the tie rule changes the published real values was not computed either.
- T-1171's results on following and converging are not touched.
- We knew most of these answers from throwaway runs before the freeze. The [plan](plan.md#11-what-has-already-been-seen) lists them.

## Repeat it

From the repository root, with Python 3.12.13, numpy 2.5.5, scipy 1.18.1 and numba 0.68.1. `D` is an absolute path outside the repository. No download is needed besides the packages.

```sh
python3.12 -m venv "$D/env"
"$D/env/bin/python" -m pip install -r experiments/travel-time-limit/requirements.txt
"$D/env/bin/python" -I experiments/travel-time-limit/test_build.py
"$D/env/bin/python" -I experiments/travel-time-limit/kept.py experiments/beat-pace-trains.txt "$D/kept.json"
"$D/env/bin/python" -I experiments/travel-time-limit/limit.py experiments/beat-pace-trains.txt "$D/cells" --first --procs 8
"$D/env/bin/python" -I experiments/travel-time-limit/limit.py experiments/beat-pace-trains.txt "$D/cells" --rest --procs 8
"$D/env/bin/python" -I experiments/travel-time-limit/verdict.py "$D/kept.json" "$D/cells" --outside experiments/travel-time-limit/outside/outside-for-verdict.json --recount agrees agrees
```

The two runs of `limit.py` took about 7 minutes with 8 processes on a laptop, `kept.py` under 2. `--recount agrees agrees` states the outcome of the recount. It does not compute it.

**Expected output**

- `test_build.py` ends with `PASS`. It uses made-up tracks only.
- `kept.py`: `recorded filled 1.000 0.886 0.757 0.574 0.452 0.376 0.287 0.250`.
- `limit.py`: one line per cell with its number of sets. `--rest` first prints the anchor (19.0, 5.5, 1.0%) and stops if it does not hold.
- `verdict.py`: every cell as in the tables below, then `QUESTION 1: supported` and `QUESTION 2: supported`. The second line is the output of the first plan. The verdict that counts now is "it depends on the meaning".

**The correction of question 2** has its own programs: 14,600 new sets, about 18 minutes with 8 processes. [Commands and expected output](nearest/results.md#repeat-it). The last one ends with `VERDICT: it depends on the meaning` and its sentences.

**The outside programs.** They import each other, so they run without `-I`.

```sh
mkdir -p "$D/made-up"
"$D/env/bin/python" experiments/travel-time-limit/outside/test.py "$D/made-up"
"$D/env/bin/python" experiments/travel-time-limit/outside/job_a.py experiments/beat-pace-trains.txt "$D/outside-kept.json"
"$D/env/bin/python" experiments/travel-time-limit/outside/job_b.py experiments/beat-pace-trains.txt "$D/outside-sets.csv"
"$D/env/bin/python" experiments/travel-time-limit/outside/recount_more.py experiments/beat-pace-trains.txt "$D/outside-rest.csv"
```

- `test.py` ends with `ALL PASS`, after about two minutes. `job_a.py` prints the counts and kept shares above.
- `job_b.py` ends with one line per cell. Its misses in sets 0 to 99, by the beat of all pairs: 8, 27, 0, 0, 92 and 81 for cells 4, 5, 7, 8, 23 and 24. By both beats: 6, 18, 0, 0, 60 and 55.
- `compare.py` and `compare2.py` made the comparison above. They are here to be read. They need our rows per set and our working page beside them, and these are not in the repository. `limit.py` makes the rows again.
- In `change-1.diff` we shortened the paths in the four header lines. Nothing else was changed.

**Steps before the freeze:** [check_published.py](check_published.py) (T-1171's own planting, same beats), [check_shared.py](check_shared.py) (two programs with different arithmetic) and [check_planted.py](check_planted.py) (each check must fail when a fault is built in).

## Share of the squared push that is kept

Relative to no delay, over all 98 moves, no noise. "Filled in" adds the clicks of A that the array probably missed and decides. "Gaps are no push" uses recorded clicks only. "Complete stretches" uses only stretches without gaps. A made-up whale that clicks steadily every 0.55 s is the comparison: nothing can blur there.

### Recorded whales

| Version | Over | 0 s | 0.25 s | 0.5 s | 1 s | 1.5 s | 2 s | 3 s | 4 s |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Filled in (main) | pooled | 1.000 | 0.886 | 0.757 | 0.574 | 0.452 | 0.376 | 0.287 | 0.250 |
| Filled in (main) | 16 July | 1.000 | 0.889 | 0.761 | 0.579 | 0.458 | 0.380 | 0.286 | 0.248 |
| Filled in (main) | 18 September | 1.000 | 0.895 | 0.771 | 0.616 | 0.484 | 0.415 | 0.333 | 0.286 |
| Filled in (main) | 28 October | 1.000 | 0.859 | 0.719 | 0.507 | 0.382 | 0.318 | 0.270 | 0.247 |
| Filled in (main) | without 16 July | 1.000 | 0.871 | 0.737 | 0.545 | 0.417 | 0.352 | 0.292 | 0.261 |
| Filled in (main) | without 18 September | 1.000 | 0.886 | 0.757 | 0.571 | 0.450 | 0.373 | 0.285 | 0.248 |
| Filled in (main) | without 28 October | 1.000 | 0.889 | 0.762 | 0.581 | 0.460 | 0.382 | 0.289 | 0.250 |
| Filled in (main) | without the heaviest 1% of pair-minutes | 1.000 | 0.878 | 0.749 | 0.575 | 0.461 | 0.387 | 0.301 | 0.262 |
| Gaps are no push | pooled | 1.000 | 0.827 | 0.664 | 0.451 | 0.337 | 0.274 | 0.205 | 0.178 |
| Gaps are no push | 16 July | 1.000 | 0.830 | 0.669 | 0.457 | 0.343 | 0.279 | 0.206 | 0.178 |
| Gaps are no push | 18 September | 1.000 | 0.819 | 0.652 | 0.451 | 0.335 | 0.281 | 0.220 | 0.186 |
| Gaps are no push | 28 October | 1.000 | 0.809 | 0.634 | 0.400 | 0.286 | 0.231 | 0.190 | 0.174 |
| Gaps are no push | without 16 July | 1.000 | 0.813 | 0.641 | 0.418 | 0.303 | 0.249 | 0.201 | 0.179 |
| Gaps are no push | without 18 September | 1.000 | 0.827 | 0.665 | 0.451 | 0.337 | 0.274 | 0.204 | 0.178 |
| Gaps are no push | without 28 October | 1.000 | 0.829 | 0.668 | 0.457 | 0.342 | 0.279 | 0.207 | 0.178 |
| Complete stretches | pooled | 1.000 | 0.949 | 0.867 | 0.704 | 0.588 | 0.508 | 0.388 | 0.335 |
| Complete stretches | 16 July | 1.000 | 0.948 | 0.866 | 0.703 | 0.589 | 0.509 | 0.388 | 0.334 |
| Complete stretches | 18 September | 1.000 | 0.959 | 0.891 | 0.735 | 0.624 | 0.553 | 0.447 | 0.369 |
| Complete stretches | 28 October | 1.000 | 0.950 | 0.869 | 0.700 | 0.569 | 0.475 | 0.362 | 0.332 |
| Complete stretches | without 16 July | 1.000 | 0.953 | 0.875 | 0.710 | 0.585 | 0.497 | 0.387 | 0.343 |
| Complete stretches | without 18 September | 1.000 | 0.949 | 0.866 | 0.703 | 0.587 | 0.506 | 0.385 | 0.334 |
| Complete stretches | without 28 October | 1.000 | 0.949 | 0.867 | 0.705 | 0.590 | 0.511 | 0.390 | 0.336 |

### Made-up steady whale

| Version | Over | 0 s | 0.25 s | 0.5 s | 1 s | 1.5 s | 2 s | 3 s | 4 s |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Filled in (main) | pooled | 1.000 | 0.996 | 0.992 | 0.985 | 0.977 | 0.969 | 0.953 | 0.936 |
| Filled in (main) | 16 July | 1.000 | 0.996 | 0.992 | 0.984 | 0.976 | 0.968 | 0.952 | 0.936 |
| Filled in (main) | 18 September | 1.000 | 0.997 | 0.993 | 0.987 | 0.980 | 0.973 | 0.959 | 0.944 |
| Filled in (main) | 28 October | 1.000 | 0.997 | 0.993 | 0.986 | 0.978 | 0.970 | 0.953 | 0.936 |
| Filled in (main) | without 16 July | 1.000 | 0.997 | 0.993 | 0.986 | 0.979 | 0.971 | 0.955 | 0.938 |
| Filled in (main) | without 18 September | 1.000 | 0.996 | 0.992 | 0.984 | 0.977 | 0.969 | 0.952 | 0.936 |
| Filled in (main) | without 28 October | 1.000 | 0.996 | 0.992 | 0.984 | 0.977 | 0.969 | 0.953 | 0.936 |
| Filled in (main) | without the heaviest 1% of pair-minutes | 1.000 | 0.996 | 0.991 | 0.983 | 0.975 | 0.967 | 0.950 | 0.932 |
| Gaps are no push | pooled | 1.000 | 0.996 | 0.992 | 0.985 | 0.977 | 0.969 | 0.953 | 0.936 |
| Gaps are no push | 16 July | 1.000 | 0.996 | 0.992 | 0.984 | 0.976 | 0.968 | 0.952 | 0.936 |
| Gaps are no push | 18 September | 1.000 | 0.997 | 0.993 | 0.987 | 0.980 | 0.973 | 0.959 | 0.944 |
| Gaps are no push | 28 October | 1.000 | 0.997 | 0.993 | 0.986 | 0.978 | 0.970 | 0.953 | 0.936 |
| Gaps are no push | without 16 July | 1.000 | 0.997 | 0.993 | 0.986 | 0.979 | 0.971 | 0.955 | 0.938 |
| Gaps are no push | without 18 September | 1.000 | 0.996 | 0.992 | 0.984 | 0.977 | 0.969 | 0.952 | 0.936 |
| Gaps are no push | without 28 October | 1.000 | 0.996 | 0.992 | 0.984 | 0.977 | 0.969 | 0.953 | 0.936 |
| Complete stretches | pooled | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| Complete stretches | 16 July | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| Complete stretches | 18 September | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| Complete stretches | 28 October | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| Complete stretches | without 16 July | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| Complete stretches | without 18 September | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| Complete stretches | without 28 October | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

## Every cell

Sets at or below the published real value: +9.1166 for all pairs, +12.1248 for the nearest whale only. Then the share, its exact 95% interval in %, the state and the median beat. **Bold** cells decide. "Recorded clicks" means that missed clicks were not filled in. In "fixed partner" one whale pushes for a whole track. In "wrong whales" the pushes come from whales heard at another moment than the one scored.

### r recomputed, the main reading

| Cell | ms | Delay, s | Who pushes | Sets | Pooled at or below | Median | Nearest only at or below | Median |
| ---: | ---: | ---: | --- | ---: | --- | ---: | --- | ---: |
| 1 | 3 | 0 | every whale, recorded clicks | 200 | 26 (13.0%, 8.7 to 18.5) open | +13.11 | 56 (28.0%, 21.9 to 34.8) open | +14.89 |
| 2 | 3.75 | 0 | every whale, recorded clicks | 200 | 7 (3.5%, 1.4 to 7.1) unclear | +17.36 | 24 (12.0%, 7.8 to 17.3) open | +19.67 |
| 3 | 4 | 0 | every whale, recorded clicks | 200 | 1 (0.5%, 0.0 to 2.8) unclear | +19.36 | 14 (7.0%, 3.9 to 11.5) open | +21.17 |
| **4** | 4.5 | 1 | every whale | 1500 | 88 (5.9%, 4.7 to 7.2) open | +15.95 | 196 (13.1%, 11.4 to 14.9) open | +19.45 |
| **5** | 4.5 | 2 | every whale | 400 | 92 (23.0%, 19.0 to 27.4) open | +12.11 | 112 (28.0%, 23.7 to 32.7) open | +15.98 |
| 6 | 4 | 0 | every whale | 150 | 0 (0.0%, 0.0 to 2.4) excluded | +19.63 | 6 (4.0%, 1.5 to 8.5) unclear | +22.09 |
| **7** | 4.5 | 0 | every whale | 600 | 0 (0.0%, 0.0 to 0.6) excluded | +23.82 | 11 (1.8%, 0.9 to 3.3) unclear | +26.73 |
| 8 | 5 | 0 | every whale | 600 | 0 (0.0%, 0.0 to 0.6) excluded | +28.12 | 1 (0.2%, 0.0 to 0.9) excluded | +31.17 |
| 9 | 4 | 0.5 | every whale | 150 | 5 (3.3%, 1.1 to 7.6) unclear | +16.11 | 23 (15.3%, 10.0 to 22.1) open | +19.97 |
| 10 | 5 | 0.5 | every whale | 150 | 0 (0.0%, 0.0 to 2.4) excluded | +21.72 | 5 (3.3%, 1.1 to 7.6) unclear | +25.51 |
| 11 | 6 | 0.5 | every whale | 150 | 0 (0.0%, 0.0 to 2.4) excluded | +29.42 | 0 (0.0%, 0.0 to 2.4) excluded | +34.07 |
| 12 | 4 | 1 | every whale | 150 | 18 (12.0%, 7.3 to 18.3) open | +14.15 | 27 (18.0%, 12.2 to 25.1) open | +16.46 |
| 13 | 5 | 1 | every whale | 150 | 1 (0.7%, 0.0 to 3.7) unclear | +18.01 | 8 (5.3%, 2.3 to 10.2) unclear | +21.16 |
| 14 | 6 | 1 | every whale | 150 | 0 (0.0%, 0.0 to 2.4) excluded | +24.06 | 3 (2.0%, 0.4 to 5.7) unclear | +27.94 |
| 15 | 8 | 1 | every whale | 150 | 0 (0.0%, 0.0 to 2.4) excluded | +36.26 | 0 (0.0%, 0.0 to 2.4) excluded | +41.13 |
| 16 | 12 | 1 | every whale | 150 | 0 (0.0%, 0.0 to 2.4) excluded | +72.20 | 0 (0.0%, 0.0 to 2.4) excluded | +80.77 |
| 17 | 6 | 2 | every whale | 150 | 6 (4.0%, 1.5 to 8.5) unclear | +17.17 | 7 (4.7%, 1.9 to 9.4) unclear | +22.93 |
| 18 | 8 | 2 | every whale | 150 | 0 (0.0%, 0.0 to 2.4) excluded | +25.98 | 0 (0.0%, 0.0 to 2.4) excluded | +31.22 |
| 19 | 10 | 2 | every whale | 150 | 0 (0.0%, 0.0 to 2.4) excluded | +37.72 | 0 (0.0%, 0.0 to 2.4) excluded | +42.53 |
| 20 | 12 | 2 | every whale | 150 | 0 (0.0%, 0.0 to 2.4) excluded | +50.50 | 0 (0.0%, 0.0 to 2.4) excluded | +59.69 |
| 21 | 0 | 0 | every whale | 50 | 49 (98.0%, 89.4 to 99.9) open | +3.78 | 47 (94.0%, 83.5 to 98.7) open | +5.53 |
| 22 | 12 | 0 | every whale | 50 | 0 (0.0%, 0.0 to 7.1) unclear | +115.67 | 0 (0.0%, 0.0 to 7.1) unclear | +117.59 |
| 23 | 4 | 0 | nearest whale as published first | 150 | 138 (92.0%, 86.4 to 95.8) open | +6.32 | 102 (68.0%, 59.9 to 75.4) open | +9.35 |
| 24 | 5 | 0 | nearest whale as published first | 400 | 329 (82.2%, 78.1 to 85.9) open | +6.94 | 219 (54.8%, 49.7 to 59.7) open | +11.60 |
| 25 | 8 | 0 | nearest whale as published first | 50 | 20 (40.0%, 26.4 to 54.8) open | +9.64 | 10 (20.0%, 10.0 to 33.7) open | +17.34 |
| 26 | 12 | 0 | nearest whale as published first | 150 | 17 (11.3%, 6.7 to 17.5) open | +12.90 | 3 (2.0%, 0.4 to 5.7) unclear | +23.96 |
| 27 | 5 | 1 | nearest whale as published first | 50 | 47 (94.0%, 83.5 to 98.7) open | +5.89 | 39 (78.0%, 64.0 to 88.5) open | +9.05 |
| 28 | 8 | 1 | nearest whale as published first | 50 | 35 (70.0%, 55.4 to 82.1) open | +7.92 | 21 (42.0%, 28.2 to 56.8) open | +13.37 |
| 29 | 5 | 2 | nearest whale as published first | 50 | 44 (88.0%, 75.7 to 95.5) open | +4.97 | 40 (80.0%, 66.3 to 90.0) open | +7.66 |
| 30 | 8 | 2 | nearest whale as published first | 50 | 40 (80.0%, 66.3 to 90.0) open | +6.03 | 35 (70.0%, 55.4 to 82.1) open | +9.62 |
| 31 | 4 | 0 | fixed partner | 50 | 47 (94.0%, 83.5 to 98.7) open | +5.71 | 47 (94.0%, 83.5 to 98.7) open | +6.44 |
| 32 | 5 | 0 | fixed partner | 50 | 48 (96.0%, 86.3 to 99.5) open | +5.61 | 47 (94.0%, 83.5 to 98.7) open | +7.33 |
| 33 | 8 | 0 | fixed partner | 50 | 39 (78.0%, 64.0 to 88.5) open | +6.90 | 37 (74.0%, 59.7 to 85.4) open | +8.62 |
| 34 | 12 | 0 | fixed partner | 50 | 28 (56.0%, 41.3 to 70.0) open | +8.71 | 31 (62.0%, 47.2 to 75.3) open | +10.68 |
| 35 | 4.5 | 1 | mixed delays | 50 | 1 (2.0%, 0.1 to 10.6) unclear | +16.06 | 3 (6.0%, 1.3 to 16.5) unclear | +20.11 |
| 36 | 6 | 1 | mixed delays | 50 | 0 (0.0%, 0.0 to 7.1) unclear | +25.73 | 0 (0.0%, 0.0 to 7.1) unclear | +29.71 |
| 37 | 4.5 | 2 | mixed delays | 50 | 5 (10.0%, 3.3 to 21.8) open | +13.23 | 12 (24.0%, 13.1 to 38.2) open | +17.34 |
| 38 | 6 | 2 | mixed delays | 50 | 0 (0.0%, 0.0 to 7.1) unclear | +20.08 | 1 (2.0%, 0.1 to 10.6) unclear | +24.47 |
| 39 | 6 | 2 | wrong whales | 50 | 24 (48.0%, 33.7 to 62.6) open | +9.31 | 28 (56.0%, 41.3 to 70.0) open | +11.00 |
| 40 | 12 | 2 | wrong whales | 50 | 3 (6.0%, 1.3 to 16.5) unclear | +17.81 | 8 (16.0%, 7.2 to 29.1) open | +23.85 |
| 41 | 4.5 | 1 | every whale, recorded clicks | 50 | 6 (12.0%, 4.5 to 24.3) open | +13.95 | 8 (16.0%, 7.2 to 29.1) open | +16.34 |
| 42 | 4.5 | 2 | every whale, recorded clicks | 50 | 23 (46.0%, 31.8 to 60.7) open | +9.36 | 21 (42.0%, 28.2 to 56.8) open | +12.65 |

### Published r

| Cell | ms | Delay, s | Who pushes | Sets | Pooled at or below | Median | Nearest only at or below | Median |
| ---: | ---: | ---: | --- | ---: | --- | ---: | --- | ---: |
| 1 | 3 | 0 | every whale, recorded clicks | 200 | 38 (19.0%, 13.8 to 25.1) open | +11.88 | 76 (38.0%, 31.2 to 45.1) open | +13.72 |
| 2 | 3.75 | 0 | every whale, recorded clicks | 200 | 11 (5.5%, 2.8 to 9.6) open | +15.56 | 40 (20.0%, 14.7 to 26.2) open | +17.64 |
| 3 | 4 | 0 | every whale, recorded clicks | 200 | 2 (1.0%, 0.1 to 3.6) unclear | +16.99 | 32 (16.0%, 11.2 to 21.8) open | +18.90 |
| 4 | 4.5 | 1 | every whale | 1500 | 658 (43.9%, 41.3 to 46.4) open | +9.95 | 644 (42.9%, 40.4 to 45.5) open | +13.26 |
| 5 | 4.5 | 2 | every whale | 400 | 304 (76.0%, 71.5 to 80.1) open | +6.12 | 261 (65.2%, 60.4 to 69.9) open | +9.86 |
| 6 | 4 | 0 | every whale | 150 | 7 (4.7%, 1.9 to 9.4) unclear | +14.78 | 28 (18.7%, 12.8 to 25.8) open | +17.50 |
| 7 | 4.5 | 0 | every whale | 600 | 15 (2.5%, 1.4 to 4.1) unclear | +17.75 | 62 (10.3%, 8.0 to 13.1) open | +20.58 |
| 8 | 5 | 0 | every whale | 600 | 11 (1.8%, 0.9 to 3.3) unclear | +20.26 | 39 (6.5%, 4.7 to 8.8) open | +23.34 |
| 9 | 4 | 0.5 | every whale | 150 | 46 (30.7%, 23.4 to 38.7) open | +11.53 | 55 (36.7%, 29.0 to 44.9) open | +15.16 |
| 10 | 5 | 0.5 | every whale | 150 | 18 (12.0%, 7.3 to 18.3) open | +14.18 | 27 (18.0%, 12.2 to 25.1) open | +18.16 |
| 11 | 6 | 0.5 | every whale | 150 | 11 (7.3%, 3.7 to 12.7) open | +17.36 | 19 (12.7%, 7.8 to 19.1) open | +22.64 |
| 12 | 4 | 1 | every whale | 150 | 67 (44.7%, 36.6 to 53.0) open | +9.65 | 75 (50.0%, 41.7 to 58.3) open | +12.13 |
| 13 | 5 | 1 | every whale | 150 | 64 (42.7%, 34.6 to 51.0) open | +10.21 | 62 (41.3%, 33.4 to 49.7) open | +13.32 |
| 14 | 6 | 1 | every whale | 150 | 37 (24.7%, 18.0 to 32.4) open | +12.47 | 32 (21.3%, 15.1 to 28.8) open | +16.95 |
| 15 | 8 | 1 | every whale | 150 | 36 (24.0%, 17.4 to 31.6) open | +14.97 | 30 (20.0%, 13.9 to 27.3) open | +20.22 |
| 16 | 12 | 1 | every whale | 150 | 13 (8.7%, 4.7 to 14.4) open | +23.40 | 10 (6.7%, 3.2 to 11.9) open | +34.59 |
| 17 | 6 | 2 | every whale | 150 | 101 (67.3%, 59.2 to 74.8) open | +6.37 | 77 (51.3%, 43.0 to 59.6) open | +12.00 |
| 18 | 8 | 2 | every whale | 150 | 111 (74.0%, 66.2 to 80.8) open | +5.01 | 84 (56.0%, 47.7 to 64.1) open | +10.23 |
| 19 | 10 | 2 | every whale | 150 | 107 (71.3%, 63.4 to 78.4) open | +4.30 | 85 (56.7%, 48.3 to 64.7) open | +10.57 |
| 20 | 12 | 2 | every whale | 150 | 109 (72.7%, 64.8 to 79.6) open | +1.71 | 66 (44.0%, 35.9 to 52.3) open | +15.17 |
| 21 | 0 | 0 | every whale | 50 | 49 (98.0%, 89.4 to 99.9) open | +3.78 | 47 (94.0%, 83.5 to 98.7) open | +5.53 |
| 22 | 12 | 0 | every whale | 50 | 0 (0.0%, 0.0 to 7.1) unclear | +68.60 | 0 (0.0%, 0.0 to 7.1) unclear | +72.39 |
| 23 | 4 | 0 | nearest whale as published first | 150 | 141 (94.0%, 88.9 to 97.2) open | +6.16 | 104 (69.3%, 61.3 to 76.6) open | +9.20 |
| 24 | 5 | 0 | nearest whale as published first | 400 | 341 (85.2%, 81.4 to 88.6) open | +6.53 | 233 (58.2%, 53.2 to 63.1) open | +11.23 |
| 25 | 8 | 0 | nearest whale as published first | 50 | 28 (56.0%, 41.3 to 70.0) open | +8.78 | 12 (24.0%, 13.1 to 38.2) open | +16.40 |
| 26 | 12 | 0 | nearest whale as published first | 150 | 48 (32.0%, 24.6 to 40.1) open | +10.46 | 10 (6.7%, 3.2 to 11.9) open | +21.68 |
| 27 | 5 | 1 | nearest whale as published first | 50 | 47 (94.0%, 83.5 to 98.7) open | +5.76 | 40 (80.0%, 66.3 to 90.0) open | +8.79 |
| 28 | 8 | 1 | nearest whale as published first | 50 | 42 (84.0%, 70.9 to 92.8) open | +7.18 | 25 (50.0%, 35.5 to 64.5) open | +12.06 |
| 29 | 5 | 2 | nearest whale as published first | 50 | 45 (90.0%, 78.2 to 96.7) open | +4.75 | 40 (80.0%, 66.3 to 90.0) open | +7.25 |
| 30 | 8 | 2 | nearest whale as published first | 50 | 44 (88.0%, 75.7 to 95.5) open | +5.13 | 35 (70.0%, 55.4 to 82.1) open | +8.98 |
| 31 | 4 | 0 | fixed partner | 50 | 47 (94.0%, 83.5 to 98.7) open | +5.63 | 47 (94.0%, 83.5 to 98.7) open | +6.28 |
| 32 | 5 | 0 | fixed partner | 50 | 48 (96.0%, 86.3 to 99.5) open | +5.51 | 48 (96.0%, 86.3 to 99.5) open | +7.28 |
| 33 | 8 | 0 | fixed partner | 50 | 42 (84.0%, 70.9 to 92.8) open | +6.38 | 38 (76.0%, 61.8 to 86.9) open | +8.06 |
| 34 | 12 | 0 | fixed partner | 50 | 36 (72.0%, 57.5 to 83.8) open | +7.65 | 36 (72.0%, 57.5 to 83.8) open | +8.97 |
| 35 | 4.5 | 1 | mixed delays | 50 | 22 (44.0%, 30.0 to 58.7) open | +10.35 | 20 (40.0%, 26.4 to 54.8) open | +13.77 |
| 36 | 6 | 1 | mixed delays | 50 | 12 (24.0%, 13.1 to 38.2) open | +13.36 | 14 (28.0%, 16.2 to 42.5) open | +18.11 |
| 37 | 4.5 | 2 | mixed delays | 50 | 38 (76.0%, 61.8 to 86.9) open | +6.94 | 29 (58.0%, 43.2 to 71.8) open | +10.88 |
| 38 | 6 | 2 | mixed delays | 50 | 27 (54.0%, 39.3 to 68.2) open | +8.97 | 25 (50.0%, 35.5 to 64.5) open | +12.04 |
| 39 | 6 | 2 | wrong whales | 50 | 50 (100.0%, 92.9 to 100.0) open | −0.49 | 44 (88.0%, 75.7 to 95.5) open | +1.43 |
| 40 | 12 | 2 | wrong whales | 50 | 50 (100.0%, 92.9 to 100.0) open | −13.47 | 49 (98.0%, 89.4 to 99.9) open | −9.46 |
| 41 | 4.5 | 1 | every whale, recorded clicks | 50 | 15 (30.0%, 17.9 to 44.6) open | +11.10 | 21 (42.0%, 28.2 to 56.8) open | +13.69 |
| 42 | 4.5 | 2 | every whale, recorded clicks | 50 | 44 (88.0%, 75.7 to 95.5) open | +6.51 | 35 (70.0%, 55.4 to 82.1) open | +9.62 |

### Missed by both beats, r recomputed

**Clicks pushed:** of the clicks with a regular interval before and after, in the scored minutes. **By the scored whale:** of the clicks that the nearest-only score used. Counted afterwards, in all sets of cells 23 and 24 and in 50 sets of the others. The cells of the other two meanings are on [their own page](nearest/results.md).

| Cell | ms | Delay, s | Who pushes | Sets | Missed by both | Clicks pushed | By the scored whale |
| ---: | ---: | ---: | --- | ---: | --- | ---: | ---: |
| 6 | 4 | 0 | every whale | 150 | 0 (0.0%, 0.0 to 2.4) excluded | not counted | not counted |
| 7 | 4.5 | 0 | every whale | 600 | 0 (0.0%, 0.0 to 0.6) excluded | not counted | not counted |
| **8** | 5 | 0 | every whale | 600 | 0 (0.0%, 0.0 to 0.6) excluded | 99% | 100% |
| **23** | 4 | 0 | nearest whale as published first | 150 | 98 (65.3%, 57.1 to 72.9) open | 43% | 29% |
| **24** | 5 | 0 | nearest whale as published first | 400 | 212 (53.0%, 48.0 to 58.0) open | 43% | 29% |
| 25 | 8 | 0 | nearest whale as published first | 50 | 7 (14.0%, 5.8 to 26.7) open | 43% | 29% |
| 26 | 12 | 0 | nearest whale as published first | 150 | 3 (2.0%, 0.4 to 5.7) unclear | 43% | 29% |
| 27 | 5 | 1 | nearest whale as published first | 50 | 39 (78.0%, 64.0 to 88.5) open | 43% | 28% |
| 28 | 8 | 1 | nearest whale as published first | 50 | 20 (40.0%, 26.4 to 54.8) open | 43% | 27% |
| 29 | 5 | 2 | nearest whale as published first | 50 | 38 (76.0%, 61.8 to 86.9) open | 43% | 27% |
| 30 | 8 | 2 | nearest whale as published first | 50 | 33 (66.0%, 51.2 to 78.8) open | 43% | 26% |
| 31 | 4 | 0 | fixed partner | 50 | 45 (90.0%, 78.2 to 96.7) open | 29% | 10% |
| 32 | 5 | 0 | fixed partner | 50 | 45 (90.0%, 78.2 to 96.7) open | 30% | 10% |
| 33 | 8 | 0 | fixed partner | 50 | 31 (62.0%, 47.2 to 75.3) open | 30% | 10% |
| 34 | 12 | 0 | fixed partner | 50 | 23 (46.0%, 31.8 to 60.7) open | 30% | 10% |

### By date

Share of sets at or below that date's own published value (+4.0460, +32.7346 and +36.8887). On 18 September most sets fall below it in nearly every cell, also without a delay. That date alone excludes little.

| Cell | ms | Delay, s | 16 July, r recomputed | 18 September, r recomputed | 28 October, r recomputed | 16 July, r published | 18 September, r published | 28 October, r published |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 3 | 0 | 7.0% | 98.5% | 56.0% | 9.5% | 99.0% | 63.5% |
| 2 | 3.75 | 0 | 1.0% | 94.5% | 35.5% | 3.0% | 96.0% | 53.0% |
| 3 | 4 | 0 | 0.0% | 93.5% | 37.0% | 1.0% | 95.0% | 55.0% |
| 4 | 4.5 | 1 | 5.1% | 94.7% | 40.6% | 22.9% | 98.0% | 77.4% |
| 5 | 4.5 | 2 | 20.0% | 96.2% | 49.8% | 54.2% | 99.2% | 81.2% |
| 6 | 4 | 0 | 0.0% | 90.7% | 34.7% | 1.3% | 96.7% | 68.0% |
| 7 | 4.5 | 0 | 0.0% | 90.7% | 22.7% | 0.7% | 97.0% | 62.5% |
| 8 | 5 | 0 | 0.0% | 83.0% | 18.8% | 0.3% | 95.3% | 64.5% |
| 9 | 4 | 0.5 | 4.0% | 96.0% | 37.3% | 18.0% | 97.3% | 66.0% |
| 10 | 5 | 0.5 | 0.0% | 90.0% | 25.3% | 6.0% | 96.7% | 72.0% |
| 11 | 6 | 0.5 | 0.0% | 80.7% | 15.3% | 2.0% | 97.3% | 80.0% |
| 12 | 4 | 1 | 8.7% | 97.3% | 43.3% | 26.0% | 98.7% | 71.3% |
| 13 | 5 | 1 | 2.0% | 92.0% | 37.3% | 16.7% | 98.0% | 86.7% |
| 14 | 6 | 1 | 0.0% | 93.3% | 23.3% | 9.3% | 98.0% | 82.7% |
| 15 | 8 | 1 | 0.0% | 64.0% | 11.3% | 6.0% | 96.0% | 94.0% |
| 16 | 12 | 1 | 0.0% | 15.3% | 1.3% | 1.3% | 86.7% | 98.0% |
| 17 | 6 | 2 | 4.7% | 90.0% | 26.7% | 46.7% | 96.0% | 94.0% |
| 18 | 8 | 2 | 1.3% | 81.3% | 21.3% | 40.7% | 99.3% | 92.7% |
| 19 | 10 | 2 | 0.0% | 66.7% | 12.0% | 35.3% | 98.7% | 96.7% |
| 20 | 12 | 2 | 0.0% | 43.3% | 4.0% | 27.3% | 99.3% | 97.3% |
