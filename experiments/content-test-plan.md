# T-1533 · Can a test of *what* comes next find people, and what does it then say about whales? (plan)

Owner: @yesetsissenov. Prepared with Claude Code (Claude Opus 5.6). The test below was **chosen on one half of the human data and frozen here before the other half was scored, and before any score on a real whale exchange.** Later changes go under *Revisions*.

## Question

Does the call B has just heard from A change **which** call B makes next, beyond B's own habit and the situation they share? [#1419](https://github.com/DenisSergeevitch/whales2human/pull/1419) reports that our earlier test of this kind ([T-896](../theories/failed/heard-count.md)) found people talking in 0 of 100 samples. So its failure on whales told us little. Here we first look for a test that does find people at the size of the whale data. Then we run that one test on whales, once.

**What is new.** The same question with other tests failed or stayed open in [T-896](../theories/failed/heard-count.md), [T-252](../theories/failed/cross-transition.md), [T-135](../theories/failed/type-switch.md), [#317](https://github.com/DenisSergeevitch/whales2human/pull/317), [#1111](https://github.com/DenisSergeevitch/whales2human/pull/1111) and [#1443](https://github.com/DenisSergeevitch/whales2human/pull/1443). They used click counts, or copying, or a held-out forecast. None was chosen on animals known to answer each other. #1419 checked T-896 on people but built no better test. We do not repeat its check.

## Data

| Set | Use | Size |
| --- | --- | --- |
| [HCRC Map Task](https://groups.inf.ed.ac.uk/maptask/), two people talking about a map, v2.2, CC BY-SA 4.0 | 8 groups of four people to build, **8 others to confirm** | 128 dialogues |
| AMI meetings, 1.6.2, CC BY 4.0, as in #1419 | 17 groups to build, **18 others to confirm** | four people each |
| [ICSI meetings](https://groups.inf.ed.ac.uk/ami/icsi/), core v1.0, CC BY 4.0 | **confirm only** | 75 meetings |
| [S19A](../SOURCES.md#s19a-retagged-deployment) Dominica 2014–2016, the tag with most pairs on each date | whales, **reused**: these dates have been examined for this question many times | 14 dates, 897 pairs |
| [S04](../SOURCES.md#s04-may-recordings) Dominica, 20 and 23 May 2018 | whales, **held out for this question**. Earlier work used these sheets for timing, first gaps and copying (T-5, T-152, T-889, T-959), not for which type follows which | 2 dates, 157 pairs |

SHA-256: Map Task zip `d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416`, AMI `b56e5babb2496b8795deeeda7e71178d7fbc9963f94276cf2a3f4b56ebbc9f9d`, ICSI `cf4860245b9ca9c9ed11a66e5a74cfea2a99a686a52f7580aa0a6bc2225895a9`. The Mauritius dialogues in SOURCES.md have no public table with callers, so they cannot be used.

**Seen before this plan.** Whales: numbers of pairs, how often each type occurs, and control runs in which wearers were set beside voices of *other* dates. No statistic on a real whale exchange. People: everything in the building halves, nothing in the confirming ones except file counts and, for ICSI, run lengths.

## What stands for what

| Whale | Person |
| --- | --- |
| Coda | Run of words by one speaker, ended by a pause of 0.5 s |
| Coda type (expert label; in S04 the type with the nearest mean gaps) | **The first word of the run, as a meaningless label.** The nine most common labels keep their own symbol, the rest share a tenth |
| Tag wearer, other voices | One speaker, all others pooled |
| Date, recording | Group of people, stretch of a conversation |

The first word is a recurring sound form, like a coda type, and needs no judgement about meaning. The spread is similar: 2.5 bits for whale types with 55% in the commonest, 2.7 bits and 40% for first words in the Map Task before pooling into samples.

A **pair** is a call by B, up to 30 s after the end of B's previous call, with at least one call of A ending in between. The last of those is the call heard. Both sides are used in turn as B. Codas credited to the wearer on two tags are dropped, as are the S04 clips 140b-27 and 143a-8 with doubted callers.

## The frozen test

1. Fit B's symbol by ridge regression (penalty 1) on B's last two calls, the last call of A that B had heard *before* its own last call, the two pauses, and date with side. Keep what is left over.
2. Add up the leftovers for each heard symbol: a 10 × 10 table, scaled like a chi-square table.
3. From each row remove two directions: a plain copy of the heard symbol, and B's own usual next symbol. A call credited to the wrong whale mostly produces these two. **So the test is deliberately blind to copying.**
4. Statistic: sum of squares.
5. Chance: A's symbols are cut into blocks of eight calls and turned within each block (random offset, 1,999 times). A's order, A's timing, all of B and any slow change shared by both stay in place.

`p ≤ 0.05` counts as a find.

## How it was chosen

Counted in full: **21 statistics and 7 kinds of symbol** on the building halves.

- *Nine on size and length* (one slope, two slopes, 2 × 2 table, last three calls, kernel similarity, pairs of classes with two and with three classes, slopes pooled over dates, held-out ridge). Best power 28% (40 samples, one side as B). A model trained on 14,596 human pairs explains 0.5% of what is left of the next run's length, so **no test of size, length or rhythm would find people here.** About 1,500 pairs would be needed even by a test told in advance what to look for.
- *Nine on symbols* (chi-square, frequent symbols, a mixture of the two, same symbol, strongest axis, prompt answers weighted, two calls back, agreement across dates, held-out bits), then *three* with step 3 in part or whole.
- Symbols: size class, continuous size and rhythm, first word, last word, whole run, and two sets of annotators' kinds of remark.

Shares of 200 samples with a find, building half:

| Sample | Pairs | Chi-square | **Frozen test** |
| --- | ---: | ---: | ---: |
| Map Task, size of S19A | 897 | 98% | **94%** |
| Map Task, size of S04 | 157 | 31% | **24%** |
| Map Task, size of both | 1,054 | 98% | **96%** |
| Same, symbol = size of the run | 897 | 18% | 15% |
| Same, symbol = annotators' kind of remark | 897 | 100% | 100% |
| AMI meetings, size of S19A | 897 | 60% | 52% |
| Map Task strangers | 897 | 8% | 8% |
| Whales of different dates (S19A) | 865 | 2% | 4% |
| Same, 10% of calls credited to the wrong side | 937 | 78% | **6%** |
| Same, 25% | 1,095 | 93% | **8%** |
| Same, one shared mood, both sides use the same type | 865 | 71% | **0%** |
| Same, shared mood, each side its own type | 865 | 46% | **43%** |
| Same, planted answers in 10% of calls | 865 | 65% | 64% |
| Same, planted answers in 12.5% / 15% | 865 | – / 94% | 84% / 95% |

The kind of remark is a ceiling and not a fair symbol: annotators knew what had been said before (a "reply" follows a question). All ten columns are in the CSV.

Step 3 costs a few points of power and removes the errors that would matter. With 10% of calls credited to the wrong side, plain chi-square finds an answer among whales that never met in 78% of samples, the frozen test in 6%.

## Confirmation on people, before any whale

Run once with the program frozen in this commit. The test goes to the whales only if, at the size of S19A,

- it finds people in **at least 80%** of samples from the eight unused Map Task groups, and
- it finds something among strangers in **at most 10%**.

AMI and ICSI are reported beside it and do not decide. If the first condition fails, no whale score is computed and the result is the amount of data needed.

## Confirmation result (22 December 2026, scored once after the plan commit)

**Both conditions hold, so the test may go to the whales.** The program was not changed between the plan commit and this score.

| Unused people | Pairs | Finds people | Finds strangers |
| --- | ---: | ---: | ---: |
| **Map Task, 8 other groups** | 897 | **97%** (needed 80%) | **3%** (allowed 10%) |
| Same, 10% of calls credited to the wrong side | about 850 | | 6% |
| Same, symbol = size of the run | 897 | 17% | |
| Same, size of S04 | 157 | 21% | |
| ICSI meetings | 897 | 72% | 5% |
| ICSI, twice / four times the data | 1,794 / 3,588 | 83% / 94% | |
| AMI meetings, 18 other groups | 897 | 49% | 6% |
| AMI, twice / four times the data | 1,794 / 3,588 | 64% / 90% | |

At the size of S19A the test sees two people solving a task almost always and meetings in half to seven tenths of samples. For meetings, 80% needs roughly 1,800 (ICSI) to 3,600 pairs (AMI). So a miss on whales will speak against close, task-like answering and will not exclude a looser exchange. S04 alone has little power for either. All cells: [content-test-confirm.csv](content-test-confirm.csv).

## Whales, once

Primary: **S19A**. Second: **S04**. Reported for both: p, the ten largest cells, and the result without the largest date.

| Outcome | Reading, fixed now |
| --- | --- |
| Both p ≤ 0.05 | Which coda is heard goes with which coda follows, beyond copying and habit. Either an answer or a shared mood that acts differently on each whale (see limits). Needs a third set |
| S19A p ≤ 0.05, S04 not | A lead on reused dates. S04 is too small to refute it |
| S19A > 0.05 | On 14 dates, no dependence as strong as between two people solving a task. Planted answers in about one in eight of calls would have been found in 80% of cases. Weaker answers, copying, and the looser talk of meetings stay possible |
| S04 ≤ 0.05 alone | One of two tests, reported as such, no claim |
| Fewer than 600 pairs in S19A or 100 in S04 | Too few cases, no reading |

**What would refute the idea** that codas are chosen in answer to codas, at this strength: S19A above 0.05.

## Limits known now

- **A shared mood can still fool it.** If one hidden state drives half of all calls, changes every minute and makes the two sides use *different* types, the test reports a find in 43% of samples where nobody answers. Shorter blocks and adding the following calls to step 1 did not help. A find is therefore not proof of an answer. A miss is not affected.
- The power holds for two people with a common task. In four-person meetings the same test finds people in about half of the samples.
- First words are not codas, and people do not call over each other as whales do.
- Samples share 8 groups of people, so shares are not based on 200 independent trials.
- S04 alone would find people in only about a quarter of samples, and planted answers in 80% of cases only when half of all calls are answers.
- S19A dates have been used in many tests by others and by us. A find there would be one of a long series.

## Files

[content_test.py](content_test.py), [content_data.py](content_data.py), scores of the building half in [content-test-build.csv](content-test-build.csv).

```sh
python3 -s -E experiments/content_test.py counts  --data "$D" --people "$P"
python3 -s -E experiments/content_test.py build   --data "$D" --people "$P"
python3 -s -E experiments/content_test.py confirm --data "$D" --people "$P"
python3 -s -E experiments/content_test.py whales  --data "$D" --people "$P"   # once, after publication
```

`$D` holds `S19A/s19a.csv`, `S04/*.xls` and `SAMI/ami`. `$P` holds the unpacked `maptask/maptaskv2-2` and `icsi/ICSI`.

## Revisions

- **2026-12-22.** Added the confirmation result on people. Test, thresholds and readings unchanged. No real whale exchange has been scored. The whale command was tried only on wearers set beside voices of other dates.
- **2026-12-22, after publication in [#1533](https://github.com/DenisSergeevitch/whales2human/pull/1533).** Whales scored once with the unchanged program: S19A p = .2220, S04 p = .1135. [Result](../theories/failed/content-test.md). The heading got its number. A second program was added after the score.
- **2026-12-22, in review.** `content_test.py`: one line changed, so that worker processes start with the data on Python 3.14 as well. The whale output is the same to the digit. The shares for planted answers above are understated: some planted calls answered a coda that was itself replaced afterwards. Replanted in order of time (`content_test_review.py order`) the shares are 33% at one call in twenty, 88% at one in ten, 98% at one in eight and 100% at 15%. The test, its readings and the table above stay as they were.
- **2026-12-22, after the score.** The 14 dates of S19A are 11 encounters and the two of S04 are one, if dates at most three days apart are joined. The text above is left as it was. Test, p values and readings do not change. See the [result](../theories/failed/content-test.md#results).
- **2026-12-22, in review, a second note.** The shares for planted answers assume that the tables list every coda. If 11% of codas are missing at random, as we counted in part of S04 (#1647), one call in eight is found in 96% of cases instead of 98%, and if 20% are missing, in 84% (`content_test_review.py missing`). `content_data.py` now stops if any of the 30 May sheets is missing. The test and its readings stay as they were.
