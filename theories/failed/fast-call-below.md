# T-2084 · After a fast start the caller goes or stays steeply under the boat

**The forecast failed. After a fast start the caller was steeply under the boat's hydrophone 10 to 60 s later on 6 of 11 trips, after a slower start on 4 of 8 (one-sided p .61).** The bar was two thirds against one third. No progress check moves.

[W02](../../discoveries/dive.md) says: when the first five clicks of a call take less than 0.5 s, the caller stays down long. We asked the same of 24 recordings made from a boat off Dominica in February and March 2023 ([S62R](../../SOURCES.md#s62r-remote-codas)), of whales without a tag. The [plan](../../experiments/fast-call-below/plan.md) with all rules was [public](https://github.com/DenisSergeevitch/whales2human/commit/bc8438273da4e43a428d40dcaff9d766fc3dcab7) before we read any echo of these recordings.

**What "under" means.** A click reaches the hydrophone directly and once more off the sea surface. We call the caller *under* when that echo comes 6 ms or more after the click. **This is a steep angle, not a depth.** With the hydrophone at 15 m, a whale 50 m away at the same depth reads *not under*, and one right beside the boat can read *under* while it is above the hydrophone. The plan says "below the hydrophone". That was too much.

## Result

| | Fast start, under | Slower start, under | One-sided p |
| --- | ---: | ---: | ---: |
| **Trips, as planned** | **6 of 11** | **4 of 8** | **.61** |
| Recordings | 7 of 12 | 4 of 11 | .26 |
| Trips on days with both starts | 2 of 5 | 2 of 4 | |
| With the three recordings beside an opened one | 7 of 14 | 4 of 8 | .67 |
| Third call, where the first three start alike | 4 of 6 | 2 of 5 | .39 |

The shares differ by .05, with a 95% interval from −.34 to +.42 (Newcombe).

[Our program](../../experiments/fast-call-below/score.txt) ran once. A [second program](../../experiments/fast-call-below/second.txt), written by another agent from the text of the plan alone, finds the same 19 trips with the same outcomes. It also tried seven other readings of the text, and none changes the count. After publication [siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2084) downloaded the recordings and counted again with a reader of their own and a further one by a second analyst: the same first call, start, states and outcome in all 23 recordings. They also asked for the next section and for softer words, and they were right.

One recording, `181`, has no call that could be judged.

## Where the caller already was tells more

| State at the call | Fast start, under later | Slower start, under later |
| --- | ---: | ---: |
| Under | 5 of 7 | 2 of 2 |
| Not under | 1 of 3 | 2 of 9 |
| Unclear | 1 of 2 | |

- **The place at the call forecast 17 of 23 recordings, the start 14 of 23.**
- **Fast starts came more often from callers already under:** 7 of 12 against 2 of 11 (p .060). Once we know where the caller is, the start adds nothing we can see. This is the rival the plan named.

## What went against the rule

- **Fast, but not under:** `070`, `184`, `205`, `213`, `239`. In `184` and `205` the caller was under when it called and was no longer read there at its last call within a minute.
- **Slower, but under:** `109`, `116`, `192`, `221`. In `116` and `221` the caller was not under when it called and was read there at its last call within a minute.
- **Within long recordings the start says little.** In `225` 11 of 12 fast calls and 21 of 22 slower ones were followed by *under*. In `222` to `224` it was 2 of 54 and 8 of 231.

## What this shows and what it does not

- **Next to a boat, a fast start did not tell in 19 trips where the caller would be a minute later.** A tie as strong as the one we expected from tags (.46 to .63 between the shares) is unlikely here. A smaller one is not excluded.
- **It does not refute the tie on tags.** Tags give depth, the echo gives an angle. A whale that dives and swims away from the boat is read as *not under*. That may be so in `184` and `205`, but we cannot check it, and they count as misses.
- **The chance to pass was modest:** .37 to .70 in the plan, .33 to .65 with the 11 and 8 trips we got.
- **The caller is known by its pulse interval only,** 0.15 ms either way. In 22 of the 23 recordings more than one later call matched (2 to 23, middle 4), and the last one decides. In six of them (`086`, `093`, `131`, `184`, `205`, `213`) the matching calls do not agree among themselves on *under*. Whales with close intervals can be mixed up: `109`, `116`, `205` and `225` all lie between 2.70 and 2.72 ms.
- **Trips are not independent encounters.** `213` and `213b` follow each other on one day and count as two only because their outcomes differ. 13 March gives 6 of the 19 trips. There are at most about ten dates, and for 6 of the 19 trips the day is known only as one of two. Leaving out any date, or joining `213` and `213b`, keeps p between .37 and .72 (siriusfreak's count).
- People chose when to start each recording.
- [T-2054](https://github.com/DenisSergeevitch/whales2human/pull/2054) tested the rule on tags of May 2018: 5 of 5 against 1 of 6 by the words of its plan, a miss by its program. It is still under review, and so is its parent, [#1947](https://github.com/DenisSergeevitch/whales2human/pull/1947).

## What to keep

The reading of the echo. Seen from a boat, *under* or *not under* holds nearly throughout a recording, and in `157` the delay grew call by call as the whale sank. All public S62R recordings are now used for this question.

**Next:** depth itself, from a tag or from two receivers at different depths, on dates nobody has scored. The rule fails there if callers sink as often after slower starts as after fast ones.
