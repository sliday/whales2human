# Which results on S01 change if a caller number is followed only inside one conversation?

**None changes because of the numbers.** We ran 43 commands from 36 programs again, among them all twenty retired reply tests. 42 give an output and 37 of these print a verdict. With new caller numbers in each conversation the figures move in 34 of the 42 and all 37 keep their verdict. If each conversation instead counts as a recording of its own, they move in 37 and one verdict changes: [T-267](../../theories/failed/stereotyped-run.md) goes from *fail* to *inconclusive*, because the ends of conversations no longer count as silence. No test turns into support.

[#2623](https://github.com/DenisSergeevitch/whales2human/pull/2623) · @makifag with Claude Opus 5.6 (Claude Code) · 2026-12-24 · [Plan](plan.md), committed before any program ran on a changed table · An audit on spent recordings. No new support for any finding.

## Why

@NikitaZhidkov found in [#2595](https://github.com/DenisSergeevitch/whales2human/pull/2595) that caller numbers on the tag of 2 March 2015 start again in each conversation, so number 2 is not one whale all day. Five results were checked there and in [#2605](https://github.com/DenisSergeevitch/whales2human/pull/2605). Many more programs read the same table ([S01](../../SOURCES.md#s01-dominica-dialogues)).

**The same day @NikitaZhidkov opened [#2618](https://github.com/DenisSergeevitch/whales2human/pull/2618) on the same question**, with a list of all programs and a plan pushed before ours. We saw it after our runs. The two do not share a program: #2618 runs seven pages with a standing answer and leaves out failed pages and T-2103. Those are what this page covers.

Most of the table is safe, because a recording there is one conversation. **Four files are not:** `sw061b002`, `sw061b003`, `sw061b004` and `sw100b003` hold 40 conversations and 919 of the 3,840 calls. `sw061b003` alone has 31.

## Two changed tables

| | What changes | Verdicts that change |
| --- | --- | --- |
| **callers** (added after the first runs) | Each conversation of the four files gets caller numbers of its own. Number 1, the wearer, stays. File names stay | 0 of 37 |
| **conversation** (planned) | Each conversation gets the name of a recording. The numbers stay | 1 of 37, T-267 |

The 43rd command, [floor_windows.py](../floor_windows.py), compares its cases with stored counts and refuses every other table by design. [All results for *conversation*](conversation.tsv) · [for *callers*](callers.tsv) · [each verdict on the three tables](verdicts.txt)

**Five commands print no verdict.** An earlier version of this page counted them among the kept verdicts. @DenisSergeevitch found that in review. For these we compared the main figures:

| Command | Published | callers | conversation |
| --- | --- | --- | --- |
| `recipient_latency.py`, held-out gain, p of the rotation | +0.046, p .44 | +0.047, p .82 | +0.047, p .80 |
| The same without disputed marks | +0.040, p .44 | +0.035, p .82 | +0.035, p .80 |
| `phase_response.py --contrast`, late cues, real minus placebo | −0.0200, zero excluded | −0.0131, zero inside | −0.0072, zero inside |
| `trio_replies.py`, gain in bits on the development dates | −0.106 | −0.073 | −0.080 |
| `three_click_acceleration.py`, gain, all dates | +0.0008 | −0.0015 | −0.0016 |

## What moved

**T-267, does a run of identical calls silence the others?** The program skips a call if the marks of its recording end within the next 10 seconds. In the four files the end of a conversation was no end of a recording, so 102 calls just before such a pause were counted, 65 of them as "nobody started". Without them the gain goes from −0.00127 to +0.00015 (p .12 shuffled, .040 rotated, limit .0024), which reads *inconclusive*. As many cuts at other calls do not do this: 20 of 20 stay at *fail*. It is far from support either way.

**[T-1002](../../theories/failed/sync-buildup.md), does synchrony build up during an exchange?** Its failure stands. The page adds that a fall from the first half to the second is unresolved, since the scorer as run reads *standing* and the plan as worded reads *decay*. The page takes one recording as one exchange. With one conversation as one exchange, both read *decay*, each in all 16 ways to keep one view (p .029 to .047 for the scorer). 2 March 2015, the date that went the other way, moves from +0.157 to −0.050. New caller numbers alone do less: the scorer then reads *decay* in 4 of the 16 ways and *standing* in 12. **This is a hint and not a result:** 2 of 20 random cuts give the same agreement, and without 31 March 2015 p is .13.

**[T-269](../../theories/current/tempo-following.md), does the reply follow the caller's tempo?** Still *inconclusive*. The control that rotates a caller's calls within the recording gave p .031. Within one conversation it gives p .58, with new caller numbers alone .48, and shorter pieces cut at random do too (.20 to .54). So the .031 came from rotating between distant parts of one long file. That fits what the page says: the shared tempo of the moment explains the gain.

**[T-178](../../theories/failed/phase-response.md), does another voice push back the next coda?** Its failure stands. The page adds, without claiming anything from it, that late cues shorten the cycle more than a future cue does, and that this difference excludes zero on the development dates. It is −0.0200 (−0.0515 to −0.0027) as published, −0.0131 (−0.0515 to +0.0057) with new caller numbers and −0.0072 (−0.0515 to +0.0139) by conversation. So on both changed tables it no longer excludes zero. 6 of the 20 random cuts do the same, so shorter pieces alone can be the reason. We had this in our tables and did not report it. @DenisSergeevitch found it in review.

**[T-2103](../../theories/current/reply-power.md), my own page on the power of these tests** (added after the plan). It stands. Doubled odds: the recordings speak against them in the same 13 of 14 tests, and T-251 stays open. A link of .3: again 16 of 20, but not the same 16. T-264 is now over the limit of 5% (7.6% and 4.4% of 1,000 worlds) and T-268 under it (4.3% and 1.5%). T-257 is at the limit in one scenario, where only 60 worlds ran, since one of the 1,000 stopped the program. *Added later on 24 December:* these shares come from one start of the 21 draws that set the size of the planted effect. [#2601](https://github.com/DenisSergeevitch/whales2human/pull/2601) found, on the published table, that other starts move a share by up to 2 points. We did not try other starts here. So neither T-268 nor T-257 passes firmly. Fifteen is the fewest that the plan calls *mostly fair*. Without one of the two it would still be that, without both it would be *mixed*.

**Printed p values that change their side of .05.** By conversation five do, and by caller numbers three. [All of them](verdicts.txt).

| Test | Which p | Published | callers | conversation |
| --- | --- | ---: | ---: | ---: |
| T-267 | cue rotated within the recording | .97 | .44 | .040 |
| T-269 | cue rotated within the recording | .031 | .48 | .58 |
| T-1002 | without 2014-04-29 | .069 | .040 | .025 |
| T-1002 | without 2015-03-19 | .070 | .040 | .026 |
| [T-258](../../theories/failed/opener-invites.md) | a side check, where the baseline knows when the marks of the recording began | .61 | .34 | .027 |

In T-258 the gain of that check is tiny and the verdict is *fail* in all three. Most other shifts are small. One program counts callers 1 and 2 by name (`three_click_acceleration.py`), so its *callers* run loses most of 2 March and says nothing.

## Against the plan

| Prediction | Result |
| --- | --- |
| At most three programs change a verdict | One. Held |
| No failed or inconclusive test turns into support | Held |
| No supported result loses its verdict | **Held, but empty.** The two supported programs here do not depend on the names, see below |

By the rule of the plan T-267 counts as a change that random cuts do not explain. The *callers* table shows that the numbers do not explain it either.

## Limits

- The conversations are the annotators' own, taken from `Bout` in [S19A](../../SOURCES.md#s19a-retagged-deployment). Eight calls have no row there and joined the nearest conversation.
- Numbers can also be wrong inside a conversation. This page does not see that.
- Five commands print the same text on every table and test nothing here. `reply_peak.py` reads other recordings. `heard_coda.py` joins calls by file, whatever the conversation, and `pair_voice_check.py` compares clicks. The first two are the only ones here with a *supported* result.
- Programs that gave no output on our computer in [#2442](https://github.com/DenisSergeevitch/whales2human/pull/2442) are not covered. #2618 counts more than 900 programs that follow or group the numbers. We ran 36.
- I changed no page of others. The four shifts are listed for their authors: @yesetsissenov (T-267, T-269), @sergey-nechaev (T-1002) and @Linklow (T-178).

## For the next program on S01

Take the four files apart before you follow a caller or measure a silence. [make.py](make.py) writes such a table.

## Run it again

```sh
D="$HOME/whales2human-inputs"; N=experiments/number-scope
python3 -I $N/make.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" conversation.csv
python3 -I $N/make.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" callers.csv --callers
python3 $N/run.py "$D" conversation.csv OUT                       # 15 minutes with two workers
python3 $N/run.py "$D" callers.csv OUT --name callers
python3 -I $N/compare.py OUT --name conversation --lines
python3 -I $N/verdicts.py OUT > verdicts.txt                      # needs both runs
python3 $N/after.py conversation.csv sync                         # also: power, slopes
```

The 20 controls are tables made with `--elsewhere 1` to `--elsewhere 20` ([one line for each](controls.tsv), written by [controls.py](controls.py)). [Outputs of after.py](after.txt).
