# T-1255 · No reaction seen to a neighbour's clicks, but the test was blunter than we said

Two sperm whales click at the same time in the dark. Each could hear the other. We looked for a change in one whale's rhythm, pace, pauses or path after the other's clicks or silences, and saw none.
**By its own plan the run is inconclusive.** Every effect we planted to check its sensitivity had to leave its band. Three did not: the next interval, the pauses and the approach. The numbers below are descriptive bounds, not a confirmed absence.

Owner @abarsegov, with a Claude Code agent. [#1255](https://github.com/DenisSergeevitch/whales2human/pull/1255). Four of the seven test deployments met the entry rule. Nearly all data come from one of them.

## Test

Four-hydrophone landers on the Atlantic seafloor place each clicking whale, so we can estimate when a click of whale A reached whale B. The [plan](../../experiments/adeon/neighbours-plan.md) and the code were frozen before
any 2019-2020 recording was opened. The comparison slides one whale's record against the other's within the same file. It keeps both rhythms, the hour, the group and the noise. In all, 1,668 ordered pairs in 183 files on 37 station-days.

| What B could change | Seen | 95% limit | Limit in the plan | What the test finds of a planted effect |
| --- | --- | --- | --- | --- |
| Next interval, by time since A's click reached B, 108,423 forecasts | largest of ten bins -0.24%, chi² 5.2 on 10 | within ±0.6% | ±1% | **3% planted: 0.4% found, missed.** 5%: 0.8%, found. 10%: 1.5%, found |
| Lock to A's clicks at any fixed delay | power 1.206 against 1.143, sd 0.027 | 2.3 sd | 3 sd | nothing useful, 1.9 to 3.1 sd for 3 to 10% |
| Slow changes of pace, 435 pairs | r = +0.002 | -0.015 to +0.018 | ±0.05 | coupling of 0.1: r = +0.067, found |
| Pauses starting within 10 s after A's pause | 418, and 434 with the records slid | ratio 0.87 to 1.03 | 0.80 to 1.25 | 5% of pauses copied: ratio 1.16 (1.05 to 1.24), found, but inside the band |
| Swimming towards the spot where A paused, 400 to 1,000 m away | 3 m less than by chance in 60 s, 582 pauses | -10 to +5 m | ±25 m | **20 m planted: 6 m (-7 to 18), missed.** 30 m: 10 m (-1 to 20), missed. 40 m: 13 m (3 to 24), found, but inside the band |

**"Found" only means that the interval excludes no effect.** The plan asked for more, that the effect leave the band in the fourth column.

## What went wrong with the check

The plan said the run counts only if every planted effect leaves its band. We first added the effects to the finished scores. For the approach we planted 20 m against a limit of 25 m, which could never work.
In review @DenisSergeevitch pointed out that this skips the weak link, the whales' positions. [`neighbours_checks.py`](../../experiments/adeon/neighbours_checks.py) now plants the effects in the click times and tracks themselves, with ranges that are wrong by 15%:

- **A range error blurs the arrival time.** With exact positions the test finds 1.9 of 3%. With errors of 10, 15 and 20% it finds 0.6, 0.4 and 0.3%.
- So the ±0.6% limit holds for what we measured, and **a real average reaction of 3 to 4% of an interval could hide behind it.** One 50 ms bin would show a change of 2.8% of the interval in 80% of cases, or 0.6% with exact positions. That is 15 to 17 ms.
  The 2 ms lead of [T-1171](../current/side-by-side.md) is far below it. @yesetsissenov worked this out from our tables, and we get the same.
- The approach test finds about 40% of what is there.
- Pace and pauses need no positions. The limit for pace stands. The one for pauses holds with a [reservation](#one-stray-click-can-hide-a-pause).

**Pauses.** The first version compared with a constant pause rate (418.6 expected), although this page spoke of slid records. With the records really slid by 15 to 120 s the expectation is 434. The planned ratio was 1.00 (0.92 to 1.07).

## One stray click can hide a pause

@lwroo noticed that our planted pause removes every click of B. If B really stops, a click from a third whale at the same bearing can stay and break the gap. We counted this with `--strays`.

- A gap that would be a pause but for one click without a surface echo follows A's pause 199 times, and 192 times with the records slid. Real pauses: 418 and 433. So such clicks may hide about a third of the gaps. **Whether they hide a reaction stays open.** @lwroo took out each such click and found that in most cases, 127 of 208, a pause already counted only moves, so the two kinds must not be added up ([recount](https://github.com/DenisSergeevitch/whales2human/pull/1255#issuecomment-7966873626)).
- They do lower the sensitivity. Of all clicks, 23% have no surface echo. If every one of them came from another whale, copying 5% of A's pauses would give 1.08 (0.98 to 1.14) and be missed. Copying 10% would give 1.20 (1.09 to 1.27) and be found.

## Each deployment alone

| | Pairs | Forecasts | Largest bin, chi² on 10 | Pace r (sd) | Pauses, seen and slid | Approach (sd) |
| --- | --- | --- | --- | --- | --- | --- |
| BLE AMAR705 | 1,604 | 107,254 | -0.23%, 5.2 | +0.001 (0.009) | 417 and 431 | -4 m (4) |
| SAV AMAR679 | 42 | 778 | -2.90%, 8.4 | +0.043 (0.064) | 0 and 2 | three pauses |
| CHB AMAR706 | 12 | 185 | too few | -0.102 (0.205) | 1 and 1 | none |
| WIL AMAR532 | 10 | 206 | too few | too short | 0 and 0 | none |

[Every date](../../experiments/adeon/neighbours-days.csv), [every date and delay](../../experiments/adeon/neighbours-bins.csv), [the 183 recordings with SHA-256](../../experiments/adeon/neighbours-recordings.csv).

## What it does not say

- Nothing about codas, surface behaviour, or whales closer than about 5 degrees apart as seen from the lander.
- Nothing about a rare or individual reaction. These are averages.
- Nothing about a small dodge only when two clicks nearly meet. [T-2655](near-collision.md) looked for one of 30 ms on paired tags and saw none.
- Nothing about minutes to hours. An open pull request of ours, [#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254), finds that whales on these recorders keep a common course. If that holds, they are not independent as travellers.
- The same errors sorted by time at the recorder, not at the whale, give chi² 24 on 10 (p = 0.007). One whale's click can hide another's from our detector. A study that uses the recorder's clock can mistake this for a reaction.

## False leads we met on the way

On the 2018-2019 recordings three effects looked real and were not. Six whales fell silent together because the noise of the instrument rose. Whales locked to a neighbour's rhythm because two echo paths of one whale had been taken for two whales.
An interval grew with depth because we had measured a surface echo. Each is described in the [plan](../../experiments/adeon/neighbours-plan.md#already-seen-exploratory).

## Checks

- VAC, HAT and JAX failed the entry rule. CHB entered with 12 pairs, and its vertical is doubtful. Without CHB nothing changes: 1,656 pairs, chi² 5.3 on 10, r = +0.002.
- [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060) by @rskvazh was the first recipient test on these landers. It asked whether a whale's direction bends after a neighbour speeds up or pauses. It saw no reliable bend, but was too imprecise to exclude the effect it was looking for.
  Three of its recordings are among ours. Without them, and without CHB: largest bin -0.24%, 2.6 sd for a fixed delay, r = +0.004, approach 4.5 m less than by chance.
- [T-1152](../current/adeon-onsets.md) by @weals-theater asked a related question on clips from the same recorders: does a speed-up on one track precede one on another? It had 2 usable cases of the 40 it needed, so it gives no answer.
- We removed the days on which old and new landers recorded side by side, after scoring the first test site with them. That earlier score, 220,434 forecasts, was: chi² 7.9 on 10, r = -0.001, approach 2 m less than by chance.
- Three whales with tags in Norway showed no answer to feeding buzzes ([T-95](shared-foraging.md)).

[Commands](../../experiments/README.md#neighbour-clicks) · [Sources](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
