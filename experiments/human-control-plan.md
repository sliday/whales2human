# T-1419 · Would our listener tests notice a language? (plan)

Owner: @solucas1. Prepared with Claude Code (Claude Opus 5.6). **Frozen before any score on real human exchanges.** Later changes go under *Revisions*.

## Question

Two broad tests asked whether other whales' codas help forecast a tagged whale's calls. [T-866](../theories/failed/omnibus-voices.md) asked **when** it calls next, [T-896](../theories/failed/heard-count.md) asked **what** it calls next. Both failed. Nobody has run them on animals known to answer each other. This plan runs both on people talking, with the words removed and with the same amount of data. If the tests miss a real language, their failures on whales say little about whether codas carry a message.

## Data

- **People:** AMI Meeting Corpus, manual annotations 1.6.2 (CC BY 4.0), SHA-256 `b56e5babb2496b8795deeeda7e71178d7fbc9963f94276cf2a3f4b56ebbc9f9d`. Only the 35 scenario groups, four different people each, up to four meetings per group. Three groups (ES2002, IS1000, TS3003) were used to build the program. The other **32 groups are scored**.
- **Whales:** [S19A](../SOURCES.md#s19a-retagged-deployment), the seven development dates of T-866, 991 gaps.

**Seen before this plan:** counts of runs and gaps per person, run lengths, gap lengths and act counts in the three trial groups; which scored groups have enough gaps. Scored groups were also used with *strangers'* voices to test the program. No score has been computed on a real exchange between people.

## What stands for what

| Whale | Person |
| --- | --- |
| Coda | Run of words by one speaker, ended by a pause of 0.5 s or more |
| Click count | Number of words. Which words is never shown |
| Tag wearer | One participant |
| Other voices | The other three, pooled as the whale tests pool them |
| Recording, date | A stretch of a meeting, one group of people |

Each **draw** is an artificial data set with the shape of the whale one: seven groups for seven dates, with the same number of recordings per date and of eligible gaps per recording (991 in all). Person and starting point are random. 100 draws, seed in the program. Draws reuse the same 32 groups, so they are not independent, and 100 is not a sample size.

## Tests

Models, penalty, leave-one-date-out score, 0.02 bit minimum, 5 of 7 dates, largest date left out and circular shifts follow the frozen T-866 and T-896 plans. The program was written without importing theirs. It returns their whale figures (−0.0003, +0.0220, −0.0040 and −0.1403 bits; published −0.0002, +0.0219, −0.0040, −0.140). One change: 39 shifts per draw instead of 200.

| Test | Cue and target |
| --- | --- |
| **When** (T-866) | Omnibus, timing and form, unchanged |
| **What, by size** (T-896) | Size class of the last run heard, size class of the next own run. Six classes with sixths of the trial groups: 1, 2, 3, 4–7, 8–17, 18+ words |
| What, whale classes | The same with ≤3, 4, 5, 6, 7, ≥8 |
| **What, by act** | The same model, but the class is what the run was doing according to the corpus annotators: backchannel, stall or fragment, inform, assess or comment, suggest or offer, ask. Cue is the last act of the heard run, target is the first act of the next own run |

The act test shows whether a miss by size comes from the hidden content or from the amount of data.

**Growth.** The *what* tests are repeated with 14 and 28 groups (2 and 4 per whale date), 40 and 20 draws.

**No-reply control.** 100 draws where the other voices come from another group's meeting. A test counts only if it is supported in at most 10 of 100.

**Sensitivity.** Pause of 1.0 s. Removing other runs that start within 0.5 s of an own start, as T-866 did.

## Decision rule

For the omnibus *when* test and for *what, by size*, count draws with the verdict "supported":

- **≥ 80 of 100:** the test sees people talking at this amount of data.
- **≤ 50 of 100:** the test is blind to people talking at this amount of data.
- Otherwise: partly blind.

Reading, fixed now:

1. *When* sees people and the whale gain is below the 5th percentile of the draws: the whale exchange is less predictable from other voices than a human meeting is. That is a difference from meetings, not proof that whales do not answer.
2. *When* is blind: the T-866 failure says nothing about answering.
3. *What, by size* is blind: the T-896 failure cannot be used as evidence that codas carry no message.
4. *What, by act* is supported in at least 20 more draws than by size: the missing piece is the content label.

**Prediction:** *when* sees people (≥ 80). *What, by size* is blind (≤ 50). By act does better than by size by at least 20 draws. The idea fails if *what, by size* reaches 80: then T-896 would have found a language and its failure on whales is informative.

## Program checks done before the score

Replies planted among strangers: with 30% of gaps answered 0.4 s after the other voice, omnibus supported in 4 of 4. With 30% of runs copying the last class heard, supported in 3 of 5 by size and 4 of 5 by act. With nothing planted: 0 of 6 and 0 of 8.

A second program will recount one draw and refit it with a different optimiser.

## Limits known now

People in a meeting see each other and share a task. A word count is not a coda type. Whales may answer in ways that meetings do not. This tests our instruments. It is no evidence about what whales say.

## Revisions

- **2026-12-22, numbers the plan left open.** The pause and near-start checks used 20 draws for *when*. The pause check used 40 for *what*. The near-start check was run for *when* only.
- **2026-12-22, added after the score.** Gains weighted by gaps and without the smallest date, stronger penalties, swapped labels among people and strangers, and the odds of a start by what the other voice is doing (`human_control_after.py`). None changes a verdict under the rule above.
- **2026-12-22, after review.** The plan missed that 45 codas on 2014-04-29 and 2015-03-31 are credited to both wearers. The page now gives the whale figures with them (991 gaps) and without (915), and 100 more human samples cut to 915 gaps. These were run without shifts, because only their gains are compared. No verdict changes. "Blind" in the rule above means that a test misses ordinary conversation. It can still detect strong copying.
- **2026-12-22, after review.** "30% of gaps" and "30% of runs" under *Program checks* mean 30% of the gaps in which something was heard, about 13% of all gaps. Those checks were repeated with the unchanged program: answers found in 8 of 10, copies in 25 of 40 by size and 32 of 40 by act.
- **2026-12-22, after a second review.** Added: the *what* tests on all gaps of the 32 groups, and planted copying at several strengths in people and in whales. The reading "too little data" was wrong for *what, by size*: with all 49,852 gaps the gain is +0.005 bits.
- The scorer `human_control.py` is unchanged since the plan commit, except for line endings.
