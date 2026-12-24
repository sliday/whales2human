# Plan: do humpback whales reply to each other, or does one caller look like two?

Written on 2026-12-23, before we looked at who calls after whom. Claude (Opus 5.6) through Claude Code, for @NikitaZhidkov.

## Question

[Zeh et al. (2024)](https://doi.org/10.1098/rsos.231608) put a sound tag on every whale of seven small humpback groups. A call belongs to the whale whose tag recorded it loudest. They report that "most calls received a likely response from a conspecific within 100 s". The number behind it: when the caller changes, 58% of the changes come within 100 s. No chance level is given, and the paper itself leaves open whether this is call and response.

If it were a reply, a whale's call would tell when another one calls next. That is this project's question, in a species where every member of the group had a tag.

| Explanation | What it predicts |
| --- | --- |
| **Reply** | A whale starts calling within seconds after another stops, more often than a few seconds earlier or later. This stays when only calls with a clear caller count |
| **Shared minutes** | Both call in the same minutes. Moving one whale by 8 to 16 s changes nothing |
| **One caller looks like two** | The level at two tags is nearly the same, and noise decides who "called". Fast "replies" appear, and go away when only clear calls count. The labels are as if drawn call by call |

**Closest results here.** [T-2381](https://github.com/DenisSergeevitch/whales2human/pull/2381) found the third explanation in dwarf sperm whales, where callers were told apart by direction. [T-2357](https://github.com/DenisSergeevitch/whales2human/pull/2357) asks reply or shared start in sperm whales. No page here uses humpback tags, and we found no PR on these data. No encounter is shared.

## Data

The tables of Zeh et al. are on Dryad and need a login, so we do not have them. We use the next data set of the same team, made with the same rule: Shearer, Parks, Gillespie, Shorter, Wiley, Smith and Jensen (2026), [Zenodo 18530673](https://doi.org/10.5281/zenodo.18530673), CC BY 4.0, for [their paper on accelerometers](https://doi.org/10.1098/rsos.252447). That paper makes no claim about replies. **So this tests the claim on new whales, not on the original ones.**

Twelve tags in five groups off Massachusetts, 2023 to 2025, one day each: A = 25 June 2025, B = 20 July 2024, C = 23 June 2025, D = 23 July 2023, E = 20 July 2023. One whale, "Woodwind", is in A, C and E. Used: the twelve `*_focal_classification_final.csv` tables, and the sound of each call for ten tags. The sound of group A is left out to stay under a download limit of 3 GB, and in A one whale has 96% of the calls. Checksums: [inputs.sha256](inputs.sha256).

## Seen before the plan

- The number of calls per whale and label, and starts per whale.
- **The level differences.** In B and C the caller's copy is louder by a median of 9.5 and 11.5 dB. In D it is 4.7 dB and in E 0.6 dB, by our measurement, and there the differences form one hump and not two. This is what suggested the third explanation. The [sister paper](https://doi.org/10.1371/journal.pone.0303741) says that a difference of 1 dB was enough for a label. Zeh et al. report a mean of 15 dB.
- Tests with strangers and planted groups, see below. No order of callers of a real pair.

## Rules

**Clock.** Each tag counts from its own start. The offset of two tags is the commonest difference between their marks (0.2 s steps), then the median within 1 s of it. Marks of the period "Separate" are dropped.

**Call.** A mark labelled `focal` or `pfocal`. Its caller is the whale with that tag. Marks on two tags within 0.5 s are one call. If both are "loudest" and no quieter copy exists, both are dropped (23 marks). Marks called `unknown` have no caller and are not used.

**Margin.** How much louder the caller's copy is than the loudest other copy, 62 to 1550 Hz, only where the call stands 10 dB above the background, the two copies first laid over each other. See `louder` in [calls.py](calls.py). **Clear** = at least 6 dB, or not on any other tag.

**Pairs.** Every two whales of a group, in both directions, while both tags have marks. In C and E that makes three pairs, so a call can count in two of them.

**Start.** A call of whale Y after at least 10 s without a call of Y. All its calls decide what is quiet. Starts in the first and last 60 s are left out.

**Just heard.** At a start of Y, a call of X is going on or ended at most 5 s before.

**Chance.** The same count after moving all calls of X by 8, 8.5, ... 16 s, earlier or later (34 moves). p: 2,000 draws, each pair and direction with its own random move.

**Clear test.** Only clear starts of Y and clear calls of X count.

Counts: 3,668 calls with a caller. 1,468 of them are clear, 899 of those in B and C. Clear starts in B and C: 279.

## Decision

**Main test: clear calls in B and C,** the two groups whose level differences show two separate callers.

- **Reply beyond shared minutes:** p ≤ .01, ratio at least 1.25, and above 1 in both groups.
- **No reply seen:** p > .05 and ratio below 1.19. With 20% of the starts planted as replies, 97.5% of trials lie above that.
- Else **undecided**.

**All calls, A to E,** as the labels stand: fast "replies" if p ≤ .01.

**One caller looks like two,** for D and E: if the caller changes from call to call as often as when the labels are dealt anew among the calls of each 30 s, summed over the pairs of each group. Ratio of at least 0.90 = yes, at most 0.80 = no. Planted: 1.00 for one whale, 0.60 to 0.78 for two.

**The published number:** share of changes of caller within 100 s, and share of all calls that have a call of the other whale within 100 s. Beside it: each whale moved by a random time around the whole record, and by 8 to 16 s. We expect that 100 s is too long to tell the three explanations apart. Strangers alone give 0.7, see the last lines of the output.

## Does the test see what is planted?

[planted.py](planted.py) keeps every whale's real call times, but puts it beside a whale of another group. Then it plants one of the three explanations. 400 trials each, [output](planted.txt).

- All calls, five groups: 10% replies are found (p ≤ .05) in 83% of trials, 20% in 99%. **One whale with noisy labels passes in 100%.** So a yes here means little by itself.
- Clear calls, B and C: 20% replies are found in 84% of trials, 10% in 60%. Nobody answers: 5%. Spells of 30 s shared by both: 27% at .05, 10% at .01. One whale with noisy labels: 13 to 33%.

So a yes in the main test would still have to be defended against very short shared spells. A no excludes replies in a fifth of the starts, not rare ones.

## What it cannot show

Replies slower than about 8 s, or ones that need a certain kind of call. Whether the seven groups of 2006 to 2009 replied. Anything about sperm whales. Untagged whales were near in the time marked "Concurrent", and their calls go to the loudest tag. I have not heard the sound.

## Replay

```sh
# csv tables of Zenodo 18530673 in TABLES, the *_data files.zip unpacked in WAV
python3 -I shrink.py WAV SMALL
python3 -I planted.py TABLES SMALL 400
python3 -I score.py TABLES SMALL
```

numpy only.
