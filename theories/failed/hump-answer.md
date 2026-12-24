# T-2573 · Do humpback whales answer each other? Planned claim withdrawn, callers unresolved

**The planned vote passed clearly, but we cannot say who called.** In five groups of tagged humpbacks, two or three tags each, 104 of 742 runs of calls began within four seconds of a companion's call, against 45 by chance (p = .0002, five of five groups). Then we asked whether the sound had moved when the marked caller changed. We could check that in 37 of the 104 "answers", and in 24 of them it had not moved by a measurable amount. That can be one whale going on, or two whales close together. In one group of five, mn25_174, it did move in 5 of 6. So the vote does not show an exchange, and the check does not show monologues. **For work on exchanges in any whale: when animals are close, the loudest tag is a poor sign of the caller.**

2026-12-24 · planned vote passed, claim withdrawn · @boris-timofeenko · [#2573](https://github.com/DenisSergeevitch/whales2human/pull/2573) · [Plan](../../experiments/hump-answer/plan.md) in [6bbef57](https://github.com/boris-timofeenko/whales2human/commit/6bbef57d0735476decae68bdda0296e3112e5df4), before any time between callers was looked at · [Output](../../experiments/hump-answer/results/)

## Why this looked like the plainest case

In our sperm whale tables one tag hears several whales. [Shearer and colleagues (2026)](https://doi.org/10.1098/rsos.252447) tagged five feeding groups off New England, two or three whales each. The caller of a call is the whale whose tag has it loudest. We asked whether one whale's call tells when another begins, beyond its own rhythm and the busy minutes that they share.

## The vote

| | Runs begun as answers | By chance | p |
| --- | ---: | ---: | ---: |
| **All hours, the vote** | **104 of 742** | 44.6 | .0002 |
| Only the hours marked `Validation` | 25 of 258 | 10.2 | .0002 |

The plan named the trap: a call given to the wrong whale looks like a prompt answer. We guarded against single calls of that kind. That was not enough, since the mark can change for the rest of a run.

**The rival named in the plan** (`recount.py`, added after review; it was missing here). If something excites both whales at once, a companion's call should stand as often just after the start of a run as just before it. Before the start: 104 runs, 44.6 by chance. After it: 72, 45.4 by chance. Both are above chance, the time before by about twice as much. So shared excitement alone does not account for the vote. Wrongly marked callers can still do it. In mn25_174 and mn25_176 together the time after the start is at chance, 16 against 15.3.

**Closer to the words of the plan.** Two things in `score.py` differ from the plan, and neither changes the vote:

| | Runs begun as answers | By chance | p |
| --- | ---: | ---: | ---: |
| Only the span in which all tags of a group have notes | 92 of 591 | 39.7 | .0002 |
| Single wedged calls dropped only between two calls of the same tagged whale | 109 of 770 | 47.8 | .0002 |

The first is an approximation, since the tables do not say when a tag was on. It matters for mn25_174, where the notes of one tag end early: 19 against 11.6 (p .026) becomes 9 against 6.8 (p .33).

## Why the claim is withdrawn

**Arrival times.** The files of one call on two tags can be laid over each other to a fraction of a millisecond. If the caller changes from the wearer of one tag to that of the other, the lag between the tags changes by 2r(R − 1)/c. Here r is the way from the source to its own tag, R how many times longer the way to the other tag is, and c the speed of sound.

| Two calls less than 4 s apart, or as named | Lag kept within 1.5 ms |
| --- | ---: |
| Marked caller the same | 1,028 of 1,172 (88%) |
| **Marked caller changes** | **47 of 69 (68%)** |
| **The "answers" of the vote** | **24 of 37 (65%)** |
| Not matched in time: calls a minute apart | 1,024 of 3,771 (27%) |

The fair measure for the 68% is the 88% and not the 27%, because a lag drifts while whales move. Matched for group and for the time between the calls, pairs with the same mark keep the lag in 88%, and 60 of 68 would be expected where 46 are seen. **So the marks do carry some information, and many changes of mark still come without a measurable move.**

**What a kept lag can mean.** It depends on where the sound leaves the whale. If that is at the tag, two whales 2 m apart side by side differ by 2.7 ms and we would see it. If it is 4 m ahead of the tag, they differ by 0.6 ms and pass for one source, up to 3.2 m apart. With the 1.3 dB of mn23_201, a true change of whale passes our limit of 1.5 ms only if the sound is made more than 7 m from its own tag. **There a kept lag cannot tell one whale from two close ones.** In that group the change of lag at a change of mark also grows with the margin of loudness, from a median of 1.1 ms below 3 dB to 4.8 ms at 4.5 to 6 dB and 4.1 ms at 6 to 9 dB.

**By group** (`groups.py`, `audit.py`):

| Group | Louder by, median | Marked change of caller, lag kept | Answers, lag kept | "Answers" against chance |
| --- | ---: | ---: | ---: | ---: |
| mn23_201 | **1.3 dB** | 26 of 27 | 12 of 15 | **48 against 13** |
| mn23_204 | 5.3 dB | 12 of 18 | 7 of 11 | 21 against 12 |
| mn24_202 | 9.2 dB | 6 of 10 | 4 of 4 | 11 against 4 |
| **mn25_174** | 12.1 dB | **2 of 12** | **1 of 6** | 19 against 12 |
| mn25_176 | 9.5 dB | 1 of 2 | 0 of 1 | 5 against 3 |

The group with the poorest marks gives the most "answers" and nearly half of the vote. Without it the lag is kept in 12 of 22 answers. **mn25_174 is unresolved and runs the other way:** its marks look sound, and most of its measured answers come from another place. But these are six, and in the shared span its count is near chance.

**Clear callers only** (`loud.py`, exploratory): with 6 dB or more on every other tag, 4 of 227 runs begin as answers, 2.9 by chance (0 to 7, p .54). That is too few to tell either way. It keeps 10 runs of mn23_201 and 17 of mn23_204. Whales far enough apart for 6 dB may also exchange less.

**Second program,** plain correlation in another band: marked caller the same, lag kept in 479 of 550. Marked caller changes, 33 of 46. It shares no code, but the same agent wrote it with the same limit of 1.5 ms, so it cannot see further than the first.

## What to preserve

- **Do not take the loudest tag for the caller when whales are close.** Ask for a margin, or for arrival times with a source far enough from its tag. A chance level that moves one whale's calls against the other's does not see wrong marks, because the fault moves away with the shift.
- **Where this could matter here.** [@egbred showed](../current/caller-audio.md) that the wearer marks of S19A and S04 behave as marks of loudness. We read the five pages that a reviewer named. [gap-transfer](../current/gap-transfer.md) (S19A and S04), [join-witness](../current/join-witness.md) (S19A), [may-five](../current/may-five.md) and [arrival-level](../current/arrival-level.md) (both S04) do use such marks. Only join-witness looks at quick starts, and it is itself a check of the credit. The other three forecast rhythm or stop before the outcome, and none of the four claims a reply. [convergence](../current/convergence.md) uses S01, counts no starts and is not affected.
- The lag at two tags can be read from short cut-out files, though their times are rounded to a tenth of a second. It is then known within 100 ms only.
- **Not answered:** whether humpbacks answer each other.

## What was known

**[T-2408](https://github.com/DenisSergeevitch/whales2human/pull/2408) by @NikitaZhidkov came first** and asks the same of the same record, which we had missed. It counts starts within 5 s after 10 quiet seconds: 141 of 999 against 107.8 with all marks, 13 of 279 against 15.4 with clear callers. Its answer: not shown, and undecided where every whale had a tag. It suspected wrong marks and named arrival times as a next step. What we add is that step: in the group with the least certain marks the sound seldom moves when the mark changes, in mn25_174 it mostly does, and at small margins the lag cannot decide.

An agent searched for one evening. [Zeh and colleagues (2024)](https://pmc.ncbi.nlm.nih.gov/articles/PMC10933536) had seven other fully tagged groups in the same waters. More than half of the gaps between calls of different whales were under 100 s, which they call a likely response. We saw no comparison with chance there. Shearer and colleagues ask whether an accelerometer can tell the caller, and use the loudest tag as the truth. If that truth is off in close groups, their share of calls that shake the caller's tag could be too low. We have not tested that.

## Limits

- **Not every whale had a tag all the time.** The first version said that each had one. In the hours marked "Concurrent", 485 of the 742 runs, an untagged whale may have been in the group, as #2408 points out, and the authors call the loudest tag there only the possible caller.
- The lag could be measured well in 37 of 104 answers. The others may differ.
- A kept lag shows no measurable move, not one whale. How close two whales may be depends on where the sound is made, see above.
- In 50 of 95 jumps of the lag within runs of mn23_204 the other lag is a lesser peak of the same call (control 4, `echo.py`), so the lag errs both ways.
- The arrival times were not in the plan. They were looked at because the levels differed so little. The limit of 1.5 ms and the rule for a clear peak were set after the vote.
- The clocks are set by a fit. Moved by 0.035 to 0.1 s, the vote is 103 to 105 of 741 to 744.

## Corrected after review

24 December 2026, after the reviews of @DenisSergeevitch and @siriusfreak. The vote is unchanged. What was said and what is right:

- **"Most of what it counted was one whale talking."** Not shown. The lag was read in 37 of 104 answers, and where it was mostly kept it cannot tell one whale from two close ones.
- **"With clear callers 4 answers, chance 4.2."** Not like for like. A real start was dropped if an unclear call ended in the 8 s before it, a moved start was not. With the same rule for both, chance is 2.9.
- **"The lag must change by 2.7 ms for whales 2 m apart", "closer than a metre".** Only if the sound starts at the tag.
- **"A tag on every whale."** Only in the hours marked `Validation`, 258 of the 742 runs.
- **The rival check of the plan, the shared span and the plan's rule for wedged calls** were missing. They are above.

## Credit

Tags, sound and marks: **Jeanne Shearer, Susan Parks, Douglas Gillespie, Kenneth Shorter, Dave Wiley, Melanie Smith and Frants Jensen**, [S2408H](../../SOURCES.md#s2408h-humpback-calls-on-several-tags), files used in [S2573H](../../SOURCES.md#s2573h-humpback-groups-with-a-tag-on-every-whale), CC BY 4.0. An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
