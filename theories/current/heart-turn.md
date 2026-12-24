# T-1829 · The beat of resting sperm whales is higher after they turn head up than before

**Two sperm whales began every rest head down and turned head up in the middle of it. After the turn their beat was 9% faster than in the minutes before, in 11 of 12 turns, and it stayed up.** In three whales that never turned it sank by 2 to 3% in the same minutes. The test was planned before any rate next to a turn was read. A second program finds the rise in 10 of 12 (+13%), an independent check from the raw data gives +8%. **That the turn makes the rise is not shown:** in part of the rests the beat climbs already while the whale hangs head down.

![Change of the beat around the turn](../../experiments/heart-turn/results/turn.png)

2026-12-23 · planned, on tags used before · @boris-timofeenko · [#1829](https://github.com/DenisSergeevitch/whales2human/pull/1829) · follows [#1773](https://github.com/DenisSergeevitch/whales2human/pull/1773) and [#1817](https://github.com/DenisSergeevitch/whales2human/pull/1817) · [Plan](../../experiments/heart-turn/plan.md) in [ddbcfd5](https://github.com/boris-timofeenko/whales2human/commit/ddbcfd51098ff857ea3e3e7bebd420d21dc13b4c) · [Output](../../experiments/heart-turn/results/)

**That the beat is the heart is itself not proved.** [#1773](https://github.com/DenisSergeevitch/whales2human/pull/1773) gives the case for it, from the accelerometer alone. Read "beat" where a physiologist would want an electrode.

## Why ask

When a person stands up, blood sinks to the legs and the heart speeds up within seconds. In water the sea carries the weight of the blood from outside, so one would think a whale has no need of this. A whale that turns over in its sleep does a tilt test by itself.

## The planned test

12 turns on three tags with a clear beat: FORK on 19 and 26 March 2015, PINCHY on 31 March. The beat from 30 to 150 s after the turn against that from 150 to 30 s before it. Chance comes from ten rests of three other whales that never turn, at the same minutes of the rest.

| | Change of the beat | p |
| --- | ---: | ---: |
| **At the turn** | **+8.7%** | |
| Whales without a turn, all 209 places | −2.4% | |
| The same, matched to the minutes of the turns | −2.7% | |
| Difference to the matched ones | +11.4% (chance stays within ±2.7) | < .0001, over turns |
| **The same over whales, two against three** | +11.2% | **.10, the least five whales can give** |
| Against later places in the same rests, 10 rests | +7.9% | .006 |
| Second program, no filter, no autocorrelation | +12.7% (median) | .0003 |

| Tag | Whale | Change at each turn |
| --- | --- | --- |
| 078a | FORK | −1, +4, +9% |
| 085a | FORK | +6, +8, +18, +21% |
| 090a | PINCHY | +11, +3, +6, +8, +11% |
| 090b, beat too weak | FORK | read in 1 of 5, −6% |

## The course, minute by minute

Seen after the score, in windows of 60 s, 0 is the mean from 150 to 60 s before the turn:

| Seconds from the turn | −240 | −180 | −120 | −60 | 0 | +30 | +60 | +120 | +240 | +360 | +480 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 12 turns, % | −5.6 | −2.6 | +1.0 | −1.8 | +1.0 | **+8.6** | **+10.3** | +9.0 | +6.1 | +4.0 | +7.8 |
| No turn, % | +5.2 | +1.2 | +0.5 | −0.5 | +0.1 | −1.0 | −1.4 | −4.8 | −4.7 | −9.3 | −5.5 |

- **On average it changes within the half minute of the turn.** In the last two and a half minutes before it the mean is level. The turn takes 23 to 39 s, and the beat is up at its end. Whether that is a step is a judgment, see the false turns below.
- **But earlier it had climbed.** Three to five minutes before the turn it was 3 to 9% lower, in the 4 to 9 rests that began early enough to tell. That may be the same rise, begun before the turn.
- **It lasts.** A heart that speeds up from the effort of turning should calm down within minutes. PINCHY's stays 9 to 12% up for seven minutes. In FORK on 19 March it fades after two.

## Trying to break it

- **A body that hangs and swings** would be the plainest other cause, since a swing depends on the pose. Then the slow motion of the body should hold a line at the beat. It does not: acceleration, depth and compass have no more power there than around it (−0.8 to +1.0 dB head down, −2.0 to −0.1 dB head up), and changes of the slow motion do not go with those of the beat (r = .13).
- **Drift over the rest.** That is what the rests without a turn are for. Our first version compared with no change, and on made-up data it cried out in 46% of cases. We dropped it before the score.
- **Depth.** The whales change depth by 0.1 to 2.1 m at the turn, up in some and down in others.

## An independent check from the raw data

A second AI agent got the raw files and the times of the rests, but not our programs, plan or numbers, and the task to find any other cause.

- **It finds the rise:** 12.7 beats a minute in the two minutes before the turn, 13.8 in the two after, +1.07 (standard error 0.21). The beat peaks in the first 40 s head up, above the last 40 s head down in 12 of 12 rests, and settles 7 to 11% up. In rests without a turn it falls by 0.4 in the same minutes.
- **The catch it found:** steps set at false times while the whale is still head down give +5% on average. Against those alone the true step is not clear (p = .06 and .57 with two window lengths). Against all false times p < .001. With a smooth trend fitted, a step of 10.6% (error 2.3) is left, but one set two minutes too early fits almost as well.
- **We repeated this with our own program** (`false_turns.py`). Pieces of 60 s: +13.1% at the turn, +3.6% at false turns head down (p = .02, 10 rests), −1.0% at false ones head up (p = .0005). Pieces of 90 s: +10.2%, +5.1% (p = .40, 9 rests) and −0.7% (p = .001). So the turn beats all later moments clearly and the earlier ones only in short pieces. With the windows of the plan (120 s) false turns head down fit in only 5 of 12 rests, and there the true turn is no larger (+1.6% on average, 3 of 5). On 078a the false ones are even larger (+14 and +12 against −1 and +4). **So a rise that began head down is not separated from one made by the turn.** @siriusfreak worked this out in an independent recount.
- **Swinging and waves:** no line at the beat in any slow motion. A sway at half the beat exists, but it does not keep step with the beat. One axis is an awkward exception: its sway changes together with the beat over the 12 rests (rank r = .79). So this cause is unlikely and not dead.
- **The push** is weaker before the turn and only partly of the same shape (.49 across the turn, .91 within the time after it, .25 to .58 by chance).
- **Its odds:** the beat is faster after than before, 95%. The turn itself adds to it, 80%. The beat is a heart, 85%. These are judgments.

It is the same kind of AI as ours and not a human referee.

Its programs and output are in [`referee/`](../../experiments/heart-turn/referee/), as it left them apart from the paths. They are terse. We ran three of them again from there (rates, false turns, sway) and got the same output.

## Does the beat foretell waking? Undecided

A [second plan](../../experiments/heart-wake/plan.md), frozen in [204aaef](https://github.com/boris-timofeenko/whales2human/commit/204aaef59e6fd99cd1f0035814ba367340c0b7e6), asked if the beat rises while the whale still hangs motionless, from 75 to 5 s before its first movement. Seals and porpoises speed up their heart on the way to a breath, but they are awake.

In 19 rests of five whales the beat is +1.6% above false wakings in the same rests (95% from −0.5 to +3.7, p = .075), up in 13. The second program gives +2.6% (p = .20). By the plan that is **undecided**: a rise of 5% would have been found in 99% of made-up sets and is excluded, one of 2 or 3% is not. So if the body gets ready before the whale stirs, it does so by little.

## What it may mean

- **An effect of pose on the heart,** as in people. Water does not carry all of the blood's weight if the chest with its air gives way more than the tissue around it. Head up, blood would then leave the chest.
- **Or a change of the state of sleep** that brings both the turn and the faster beat. The whales jolt less after the turn ([#1817](https://github.com/DenisSergeevitch/whales2human/pull/1817)), which speaks for a real change of state too. Our data cannot part the two, for no whale turned back.
- **For the beat itself:** it goes on through a turn of 160 degrees and shifts by a tenth. Waves and the electronics of the tag have no reason to do that.

**Next decisive test.** Other whales that turn in their sleep, by `false_turns.py` as it stands, pieces of 60 s, 20 s away from the turn. For each rest: the change at the true turn less the mean change at false turns before it, all while the whale is still head down, at least three of them. One number for each whale, the mean of its rests. **Frozen: it is above zero in at least 8 of 10 whales. With fewer it fails.** A beat that only climbs before the turn would not pass. Pieces of 90 s are reported beside, without a vote. And one record of a turn back to head down: there the beat should fall if it is the pose.

## What to preserve

- Compare with the drift at the same minute of rest, and not with zero. And set false turns inside the same rests, before the true one too. Our plan had left that out.
- Whales that sleep in two poses are their own control.

## Limits

- **Two whales turn, three do not.** Whale and turn are entangled. Only the comparison with later places in the same rests is free of that.
- Three tags, one place, one spring. The tags were used in #1773, though never for this. **All dates are spent in this project** for other questions, 10 April 2015 (100a, among the rests without a turn) as an already scored one. Without 100a the four rests left drift by −2.5%, and the difference is +11.3% (p < .0001).
- The thirds of each rest had been printed for #1773, and in them FORK and PINCHY speed up. So the direction of the change was half known, its place at the turn was not.
- p-values count turns, and turns of one whale are not independent. FORK has +9.3%, PINCHY +7.9%, the three others −2.1 to −3.1%. An exact test over these five whales cannot fall below .10, and it is there. Six of the ten rests without a turn are LAIUS.
- **The push itself changes.** Before the turn it is 3 to 4 times as strong as after it in 3 of 12 cases. That does not make a faster beat, but the beat is not measured in the same way in both poses.
- "Beat" and "rest" are what the tag shows. A heart and sleep are readings of it.
- FORK on 19 March shows little.

## Credit

Tags and movement: Jacobs and colleagues, [S06](../../SOURCES.md#s06-depth-and-posture). Names: [S19A](../../SOURCES.md#s19a-retagged-deployment). The upright sleep and its two poses were described by Miller, Aoki, Rendell and Amano ([2008](https://doi.org/10.1016/j.cub.2007.11.003)). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
