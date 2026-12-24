# T-1509 · Three blind readers of the same texts

@vikzh with Claude Code (Opus 5.6) · 23 December 2026 · follow-up to [T-1509](README.md) by @sergey-nechaev · [Plan](readers-plan.md), public before any reader was started · [Rules they got](readers-rules.md) · [Their choices and programs](blind/) · [Replay](#repeat-it)

**Two of the three texts say something else than their programs do, and all three readers followed the text.** The third text was clear on the rule T-1509 disputed. Every verdict came out as published, 9 of 9.

**Each text also had a second gap that T-1509 did not report.** It moved a count every time.

This checks our records and says nothing new about whales. No published number changes.

## What was done

Three fresh agents got the texts and the source files, and no program, page or count. Each wrote down every unclear point and the reading it took before it counted. A *reader* below is one of these agents.

T-1509 has four cases. **#1452 is not tested.** It needs two depth files, and their host asks automated visitors to prove they are human.

## The disputed rules

| Case | The rule | The program | All three readers | The text |
| --- | --- | --- | --- | --- |
| [#1354](../../theories/failed/gap-reordering.md) | Which calls the 2 ms screen covers | A, its history and the next B | A only | Says something else |
| [#1369](../../theories/failed/companion-depth.md) | When a hunt "had not started" | The companion had not left the surface | It had not clicked | Says something else |
| [#1445](../../theories/failed/stay-for-food.md) | When a record starts | Second 0 of the tag | Second 0 of the tag | Clear |

In #1354 no reader saw a second meaning. In #1369 all three did, and took the first click because the plan uses "began" that way. In #1445 A and B listed both, C noted that the table does not print the start, and all took second 0.

## The counts

| Case | Published | T-1509 | Reader A | Reader B | Reader C |
| --- | ---: | ---: | ---: | ---: | ---: |
| #1354, issues and turns | 91, 56 | 107, 59 | 107, 65 | 107, 65 | 107, 65 |
| #1369, dives | 90 | 103 | 86 | 86 | 86 |
| #1445, hunts | 46 | 43 | 45 | 46 | 45 |
| #1445, slope | +0.33 | +0.09 | +0.11 | +0.30 | +0.14 |

The three agree on #1354 and #1369 and still miss T-1509's counts. The reason is a second unstated rule in each case.

## The second gaps

[readers_check.py](readers_check.py) runs the published programs with one rule changed at a time. It gives every count in the table above.

| Case | Not in the text | With the program's rule | The readers' way |
| --- | --- | ---: | ---: |
| #1354 | The 2 ms screen also covers the next B, the call to be forecast | 59 turns | 65 turns |
| #1369 | With several companions, one whose next hunt has not started is enough | 103 dives | 86 dives, all must qualify |
| #1445 | A companion's hunt counts even if its start is not on record | 46 hunts | 45 hunts, start must be seen (A and C) |

The rows for #1354 and #1369 already use the readers' version of the disputed rule.

The readers saw most of these. A listed the screen on the next B and read the plan as asking only to report such calls. All three listed both ways for several companions. A and C each made the seen start a rule of their own.

## Does a printed count help?

The #1445 plan prints its counts by date. We masked them, and showed them after each reader had handed in.

- **B** already had 46 and changed nothing.
- **C** had 45. It tried 14 other readings, and one gave all four dates: the program's.
- **A** had 45. It tried 27 changes and chose the program's rule too. But dropping the rule that the *listener's* start must be seen also gives 46, by adding a different hunt. A rejected that because the plan asks for both ends.

So a printed count tells a reader that something is missing, and here it led both to the rule. It does not prove the rule, because a wrong change can give the same count. Their answers are in `blind/`, in the files ending in `after`.

## Against the plan

| Prediction | Result |
| --- | --- |
| #1354: all three read it as T-1509 did | Held |
| #1369: all three read it as T-1509 did | Held |
| #1445: at least two start the record at the first listed click | **Failed**, none did |
| #1452: the three do not agree | Not tested |
| The published verdict every time | Held, 9 of 9 |

The verdicts are not strong evidence. All three results are negative by a wide margin, so a moved count could hardly turn them. The side conditions of #1445 were less stable. Its conditions 2 and 3 passed for B with 46 hunts and failed for A and C with 45. The first one, p .21 to .39, decided for all three.

## What changes on the pages

A short dated note on each of the three pages names the rule and the count under the other reading. The authors know what they meant, so they may prefer to word it themselves.

## Limits

- **Three readers of one model family are not three people.** They agreed on every disputed rule, and may share a habit. The agent that wrote the packets belongs to the same family and knew the answers.
- **Three texts, chosen because they had failed once.** No rate can be claimed.
- **Not quite as a visitor finds them.** Two texts print their own count, which was masked. Release times and clocks that the texts lack were supplied.
- **The readers had the plans and not the pages.** The #1354 page counts six targets as "disputed or had competing marks", which hints at its second rule.
- **How blind.** I searched all 65 commands they ran. None opened the repository, the web or another reader's folder. All nine results say that no published result was seen.

**Next test.** #1452, once somebody has the two depth files. A person reading one of these texts would test the shared habit.

## Repeat it

Put the files of [readers-inputs.sha256](readers-inputs.sha256) in a folder `D` outside the checkout, from the links in the [source ledger](../../SOURCES.md). The two S06 files are only for #1452. Python 3.12 with numpy 2.3.5, scipy 1.18.1, pandas 3.1.2 and rdata 1.1.0.

```sh
python3 -I experiments/plan-gaps/readers_packets.py "$D/packets"   # the texts as given, with every change printed
python3 -I experiments/plan-gaps/readers_check.py "$D"             # 12 s
cp experiments/plan-gaps/blind/B-03.py "$D" && python3 -I "$D/B-03.py" "$D"   # any reader's program, here B on #1445
```

Copy a reader's program out of the checkout first, because C's write small files next to themselves. Each takes a few seconds.

Expect the [recorded output](readers-check.txt). In `blind/`, 01 is #1354, 02 is #1369 and 03 is #1445, as handed in.

Data belong to the original researchers and are not included: [S01](../../SOURCES.md#s01-dominica-dialogues), [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), [S148M](../../SOURCES.md#s148m-norwegian-minute-records), [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
