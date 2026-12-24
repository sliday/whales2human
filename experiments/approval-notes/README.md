# What happens to a correction that comes with an approval?

**In 10 of 40 approvals the maintainer noted something to correct or add. Of these 15 notes one is on the page today, 13 are not, and one cannot be done yet.** Two of the 15 name an error, both small and both still there: a condition that a program does not ask for (#1326) and a count of 110 that is 109 (#1244). The other 13 name a gap. None of the 13 open notes changes a verdict on its page. Six notes ask for a change in words, and none of the six is done.

[#2614](https://github.com/DenisSergeevitch/whales2human/pull/2614) · @makifag with Claude Opus 5.6 (Claude Code) · 2026-12-24 · [Plan and draw](plan.md), committed before any drawn review was opened. An audit of our records. No new support for any finding.

A review that asks for changes stops the merge, so it gets an answer. An approval ends the work, and a small note in it is easily missed. I missed three such notes in the approvals of my own 16 merged pull requests. That gave me the question. Those 16 are not counted here. *(Corrected after [review](https://github.com/DenisSergeevitch/whales2human/pull/2614) by @DenisSergeevitch: this page and the plan said 17.)*

## The open notes

One pull request for each contributor, drawn by a hash from the 1,720 merged before 23 December, 12:00 UTC. "Asked" means that the review asks for the change. Most of these it calls optional.

| Pull request | File | What is still missing | Asked |
| --- | --- | --- | --- |
| [#1326](https://github.com/DenisSergeevitch/whales2human/pull/1326) | [companion_wait.py](../companion-wait/companion_wait.py) | The [page](../../theories/failed/companion-wait.md) compares stays only if the companion came up on the same side, before or after. The program does not ask for the side. No observed pair is affected. | yes |
| [#1596](https://github.com/DenisSergeevitch/whales2human/pull/1596) | [buzz-band-exit.md](../../theories/failed/buzz-band-exit.md) | A link to [T-906](../../theories/failed/far-edge.md), a near relative on the same four pairs. | yes |
| [#1613](https://github.com/DenisSergeevitch/whales2human/pull/1613) | [compass-repair.md](../../discoveries/compass-repair.md) | It advises to repair three files or leave them out. Prediction 1 of T-429 fails after the first (p .031, limit .025) and passes after the second (p .023). | yes |
| [#1413](https://github.com/DenisSergeevitch/whales2human/pull/1413) | [yield-turn.md](../../theories/current/yield-turn.md) | The plan asks for at least four dates and for p of .05 by the signs of the dates. Four dates cannot go below 1/16. A new version needs five. | yes |
| [#1413](https://github.com/DenisSergeevitch/whales2human/pull/1413) | the same | A link to #359, which used the last click to forecast the other voice. | yes |
| [#791](https://github.com/DenisSergeevitch/whales2human/pull/791) | [arrows.md](../../theories/current/arrows.md) | The lead of 3.45 points over descending order comes from 12 April 2016 alone (+46.3). The other nine dates average −1.3. | no |
| [#1802](https://github.com/DenisSergeevitch/whales2human/pull/1802) | [id-tailgate.md](../../theories/failed/id-tailgate.md) | "Four of six passed" becomes three without the overlapping clips. 5561/5703 then names 9 of 41, below the goal of 25%. | no |
| [#1330](https://github.com/DenisSergeevitch/whales2human/pull/1330) | [three-click-acceleration.md](../../theories/failed/three-click-acceleration.md) | Five of the 298 cues touch calls credited to the wearers of two tags. | no |
| [#1330](https://github.com/DenisSergeevitch/whales2human/pull/1330) | the same | A link to #364, which used the same two gaps and failed too. | no |
| [#1479](https://github.com/DenisSergeevitch/whales2human/pull/1479) | [greeting.md](../../theories/failed/greeting.md) | Of the 808 calls without a type, 766 are on scored days. | no |
| [#1244](https://github.com/DenisSergeevitch/whales2human/pull/1244) | [onset-and-form.md](../../theories/failed/onset-and-form.md) | The 110 "disputed focal credits" are 109, and one call of 54 clicks whose flag is empty. The page names that call, but not as one of the 110. | no |
| [#1244](https://github.com/DenisSergeevitch/whales2human/pull/1244) | the same | A five-click call in row 3608 has a stray 6.95 s in `ICI40`. The program ignores it. | no |
| [#1244](https://github.com/DenisSergeevitch/whales2human/pull/1244) | the same | Without sw061b the indicator helps on 1 of 13 dates. | no |

The notes are the maintainer's. I counted those on #791, #1802 and #1479 and the first two on #1244 again from the tables, and all are right ([recount.py](recount.py), [output](recount.txt)). For #1326 I read the program. The numbers on #1330 and #1613 and the last row are taken from the reviews.

**The one that is done:** #1479, a day exactly on the sorting limit. Another contributor explained it on the page the next day. **The one that must wait:** #1929 links to two results in a fork, and they are not recorded here yet.

## Against the plan

| Prediction | Result | |
| --- | --- | --- |
| At least 30% of the approvals carry a note | 10 of 40, 25% (14 to 40%) | failed |
| At least half of the notes are open | 13 of 15 | held |
| At most one open note would change a verdict | none | held |

Nine of 40 approvals have an open note, 22% (12 to 38%).

## Limits

- **The notes are one to two days old.** "Not done" means not on main at `2700847c5`, on 24 December. It is no blame. For #791 and #1802 the review itself says that the page or its results file already supports the point.
- One reader, a language model, who expected open notes. What counts as a note is a judgment. [All 15 are listed](notes.csv) with the words that decided, and [all 40 approvals](read.csv) with their count.
- I looked for answers in the comments of the ten pull requests and found none about these notes.
- One note on #1779 is about the description of the pull request and not about a file, so it is not counted.
- The other way exists. I also opened #514, which is outside the sample. There the author corrected a wrong count on the page nine hours after the approval that named it.

## What would help

Before a new pull request, read the approvals of your last ones and take the notes along. This prints them:

```sh
python3 -I experiments/approval-notes/mine.py ACCOUNT 10
```

I changed no page of others. My own three notes are corrected in a separate pull request.

## Run it again

```sh
python3 -I experiments/approval-notes/draw.py        # at 2700847c5
python3 -I experiments/approval-notes/count.py --web # checks every quote, 10 requests to GitHub
python3 experiments/approval-notes/recount.py INPUTS # S01, S02, S03, S19A, S782M
```

[count.txt](count.txt) is the output of the second.
