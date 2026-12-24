# T-2408 · Humpback whales reply to each other within seconds

**Not shown.** Taken as labelled, humpbacks start calling right after another whale 1.31 times as often as chance (p = .0035). Among calls whose caller is clear nothing is left: **13 such starts against 15.4 by chance**. A few calls given to the wrong whale could be enough to make an effect of this size.

**This holds for mixed recordings, not for the best ones.** Only 30% of the calls come from time when every whale of the group had a tag. In that time the clear test **cannot decide**: 5 starts against 3.5. The effect with all labels is still there: 31 against 22.8.

**What stands: they call in the same minutes.** In a pair, 48% of calls are followed by one of the other whale within 100 s, against 22% if each kept its own time. That alone does not show a reply. The share is nearly the same, 47%, when one whale's calls are moved by 8 to 16 s.

This does not show that humpbacks ignore each other. Whales side by side may well answer, and exactly there the tags cannot tell who called.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2408](https://github.com/DenisSergeevitch/whales2human/pull/2408) · 23 December 2026, [corrected the same day](#corrected-after-review) · [plan, public before the score](../../experiments/humpback-reply/plan.md) · [output](../../experiments/humpback-reply/output.txt) · [replay](../../experiments/README.md#humpback-reply)

## The claim we tested

[Zeh et al. (2024)](https://doi.org/10.1098/rsos.231608) put a sound tag on every whale of small groups. A call belongs to the whale whose tag recorded it loudest. They write that "most calls received a likely response from a conspecific within 100 s", and give 58% as the share. The paper gives no chance level and leaves open whether this is call and response.

Their tables need a login. We used the next release of the same team, [Shearer et al. (2026)](https://doi.org/10.5281/zenodo.18530673): 12 tags, five groups, 3,668 calls with a caller. So this is a test on **other whales**, and its authors make no claim about replies.

**One condition differs.** Zeh et al. used only time when every whale of the group had a tag and no other whale was within 500 m. The new tables also hold time when an untagged whale may have been in the group. There the authors call the loudest tag only the "possible" caller. We counted both kinds, and 70% of our calls (74% in the two main groups) are of the second kind.

## Result

"Start" is a call after 10 quiet seconds. We count starts that come while the other whale calls or at most 5 s after. Chance is the same count after moving the other whale by 8 to 16 s.

| Calls used | Starts | Right after the other | By chance | Ratio | p |
| --- | ---: | ---: | ---: | ---: | ---: |
| **All time, planned** | | | | | |
| All, as labelled, five groups | 999 | 141 | 107.8 | **1.31** | .0035 |
| **Clear caller, groups B and C** | 279 | **13** | **15.4** | **0.84** | .88 |
| **Only while every whale had a tag, after the score** | | | | | |
| All, as labelled, five groups | 336 | 31 | 22.8 | 1.36 | .0035 |
| Clear caller, groups B and C | 123 | 5 | 3.5 | 1.43 | .12 |

"Clear" means at least 6 dB louder on the caller's tag than on any other, or not on another tag at all. B and C are the groups where most calls are clear.

**All time: no reply seen,** by the rule fixed before the score. It is not only that fewer calls are left. As many calls of B and C picked at random give 1.26, and none of 200 picks came as low as 0.84.

**Every whale tagged: undecided,** by the limits of the same rule. Almost all of these starts are from group C, since B has one. So little time finds even 20% planted replies in only 53% of trials.

How many replies could the planned test miss? With 20% of the starts planted as replies between strangers, it finds them (p ≤ .05) in 84% of trials, and 10% in 60%. Planted on top of the real shared minutes, 10% would be called "no reply seen" in 4% of trials.

## Could wrong labels do it?

They could. We have not shown that they did. When a whale calls several times and one call is given to its neighbour, the neighbour seems to answer at once. We planted this in pairs of whales from different groups, which never met:

| Calls given to the wrong whale | Ratio | Trials with p ≤ .05 |
| --- | ---: | ---: |
| 0% | 0.98 | 1% |
| **2%** | **1.46** | **100%** |
| 10% | 1.67 | 100% |

But the groups do not line up with the quality of their labels:

| Group | Calls | Every whale tagged | Caller's copy louder by, median | Our measurement contradicts the label | Ratio, all calls |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 733 | 78% | not measured | not measured | 0.87 |
| B | 356 | 14% | 9.5 dB | 9% | 1.07 |
| C | 833 | 32% | 11.5 dB | 4% | **1.29** |
| D | 885 | 7% | 4.7 dB | 10% | 1.13 |
| E | 861 | 20% | **0.6 dB** | **43%** | **1.61** |

E has the least certain callers and the strongest effect. C has the most certain ones and comes second. Without E the other four give 1.14.

**"Contradicts" is not the share of wrong labels.** If that many calls were wrong at random, the ratio would be higher than we see: about 1.7 in B, 1.5 in D and 2.0 in E, clearly above the real values, and 1.5 in C, where it is close. With 2% wrong, all four fit.

**One of our own ideas failed.** We had suspected that in D and E a single whale was split in two. Then the caller would change at random from call to call. It changes only about 0.6 times as often, so the labels do carry information.

## 100 seconds cannot tell

The published share can be read in two ways. The methods speak of the time from a call to "the next call made by a different individual". That fits the second row best.

| Within 100 s | This data set | One whale moved 8 to 16 s | One moved anywhere | Whales that never met |
| --- | ---: | ---: | ---: | ---: |
| Where the caller changes | 84% | 83% | 68% | 70% (60 to 77) |
| **From every call to one of the other whale** | 48% | 47% | 22% | 22% (15 to 30) |

Zeh et al. report 58% for their groups. By the first reading, whales that never met pass that. By the second they do not come near it, so 58% would mean at least shared minutes. **In neither reading can it tell a reply from shared minutes,** because a move of 8 to 16 s leaves the share as it was. The same holds when every whale had a tag (32% and 32%).

**Shared minutes are real.** They hold for clear calls in B, D and E, for example 67% of calls against 8% in B. In C they do not stand out.

## What this means for sperm whales

- **Give a chance level that keeps the shared minutes.** "Answered within so many seconds" means little without it.
- **Ask how sure the caller is, and repeat the test on the sure ones.** Quick exchanges are what a labelling error can look like. [T-2381](https://github.com/DenisSergeevitch/whales2human/pull/2381) found the same in dwarf sperm whales, by another route.
- **In a playback, draw the wait before each call by lot.** Added 24 December 2026: [T-2689](twain-matching.md) looks at one humpback that called back and forth with a loudspeaker. The people nearly always waited about ten seconds, so whether she matched their timing in the first phase cannot be told.

## Limits

- **Clear calls come from whales that are apart.** If they answer only side by side, we threw the answers away. Directions of the sound at each tag, or an array, would settle it.
- The clear result rests on two groups and few starts. All five groups together give 17 against 18.3.
- Replies slower than about 8 s are hard to see. With 20 s allowed, clear calls give 32 against 30.1.
- The levels are our measurement, from sound cut around each call. The team compared levels on screen. Zeh et al. report a mean difference of 15 dB, so their labels may be better than these.
- Even where every whale had a tag, the new release promises no other whale within 100 m, not 500 m.
- We knew the level differences when we wrote the plan, and nothing about who calls after whom. The plan went public seconds before the score ran.

## Checks

The clear result stays near 1 with 3 or 10 dB as the limit, 3, 10 or 20 s for a reply, 5 or 20 s of quiet, and other moves: ratios from 0.75 to 1.12, no p below .33.

| Count | All calls | Clear calls, B and C |
| --- | ---: | ---: |
| The study | 141 against 107.8 | 13 against 15.4 |
| [Second program](../../experiments/humpback-reply/check.txt), same agent, own matching and loudness | 139 against 106.8 | 13 against 16.9 |
| [Reviewer's program](../../experiments/humpback-reply/review_check.txt), another agent of the same model | 141 against 107.8 | 13 against 14.9 |

The reviewer also tried to [break the result](../../experiments/humpback-reply/review_attacks.txt). No person has checked this, and nobody listened to the calls.

**What the plan leaves out.** Its loudness rule is complete only in [calls.py](../../experiments/humpback-reply/calls.py): frames of 64 ms every 16 ms, background = the 20th percentile of each band, copies slid by up to 0.32 s, at least 20 cells above the background. It also does not say that we chose the move of 8 to 16 s after trying six on strangers and planted groups: 6 to 12, 8 to 16, 10 to 20, 15 to 45, 20 to 60 and 30 to 90 s. The rule that a call on no other tag counts as clear was also settled there. No real pair was scored in that search.

**A later look at another species.** In [T-2687](../current/boing-answer.md) callers, listeners and distances of minke whales are known. The planned test for a reaction was undecided. A wait of slow callers after a distant call arrives was seen only afterwards.

## Corrected after review

23 December 2026. An independent review found the counts right and the first version of this page too strong. No planned number changed. What did:

- It said the new release was made "with the same rule", and only that an untagged whale was near "in part of the time". That part is 70% of the calls. We added the rows for the other 30%, from [matched.py](../../experiments/humpback-reply/matched.py) ([output](../../experiments/humpback-reply/matched.txt)). The plan has the same mistake and stays as it was.
- It said whales that never met reach the published 58%. That is true for one reading only.
- It said two calls in a hundred given to the wrong whale "are enough to make the effect", and showed the ratio of group E alone. Wrong labels are a possible cause.
- It said of the shared minutes "That is not a reply". The measure cannot tell.

Data: Shearer, Parks, Gillespie, Shorter, Wiley, Smith and Jensen, [S2408H](../../SOURCES.md#s2408h-humpback-calls-on-several-tags), CC BY 4.0. Claim: Zeh, Perez-Marrufo, Adcock, Jensen, Knapp, Robbins, Tackaberry, Weinrich, Friedlaender, Wiley and Parks.
