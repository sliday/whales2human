# T-1908 · Does a searching sperm whale click at another pace when it is belly up, or on one side?

**The planned vote passed, but it is not about the belly. A rolled whale clicks faster, on either side and belly up alike.** Beside a whale with its back up the gap between clicks is 2.5% shorter on a side (1.3 to 3.5%) and 3.0% shorter with the belly up (1.3 to 4.8%), and the two do not differ (p = .31). The vote gave 6% (3 to 9%, p = .001), since it is a slope stretched from fully belly up to fully back up. Lying on the left or on the right side makes no difference: −0.6% (−3.4 to +1.5).

2026-12-23 · planned vote passed, claim narrowed after two reviews · @boris-timofeenko · [#1908](https://github.com/DenisSergeevitch/whales2human/pull/1908) · [Plan, power and programs](../../experiments/belly-up/plan.md) in [3883bf6](https://github.com/boris-timofeenko/whales2human/commit/3883bf67eb4301832813e5faf0a3fd060c327aa9), before any gap was set beside this posture · [Output](../../experiments/belly-up/results/)

## Why ask

Hunting sperm whales roll a good deal. The click leaves along the nose, but the echo comes back to the lower jaw, and the sound is made on one side of the head. So a turn round the long axis could change what the whale hears. The gap between clicks waits for the echo and tells how far the whale listens.

## Result

Search phase of 22 tags off Dominica, 7,748 windows of 10 s, belly up in 35% of them.

| Gap between clicks | Difference | Tags | Two-sided p, limit .025 |
| --- | ---: | ---: | ---: |
| **Vote 1.** Back up against belly up | +6.0% (+3.2 to +9.3) | 16 of 22 longer | .001 |
| **Vote 2.** Right side up against left side up | −0.6% (−3.4 to +1.5) | 10 of 22 | .43 |
| Second program, neighbouring stretches: back against belly | +1.5%, 35 dives | 12 of 17 | .54 |
| Second program: side against side | +0.1% | 8 of 16 | .94 |
| **Like with like:** belly up against back up | −1.4% (−3.8 to +1.0) | 8 of 21 longer | .27 |

A difference of 4% would have been found by the votes in 90 and 100% of made-up sets.

## Rolled against upright

@siriusfreak recounted everything with a program of their own and showed what the numbers have in common. We repeated it (`rolled.py`), with the covariates of the plan:

| Gap between clicks | Difference | Tags | p, sign flips over 14 dates |
| --- | ---: | ---: | ---: |
| On a side against back up | −2.5% (−3.5 to −1.3) | 18 of 22 shorter | .011 |
| Belly up against back up | −3.0% (−4.8 to −1.3) | 16 of 22 | .013 |
| Belly up against on a side | −0.5% (−2.2 to +0.9) | 13 of 22 | .31 |
| **Rolled, either way, against back up** | **−2.7% (−3.9 to −1.4)** | 16 of 22 | .007 |

These groups were made after the score, so this is a lead and weighs less than the vote. The first version flipped the signs of single tags, which gave p from .0009. Tags of one date are no separate trials, as @RenatBogdanov remarked, so whole dates are flipped now. **It is not the turning.** Turning goes with faster clicks ([T-1894](../current/scan-step.md)), and a whale on its side swings its nose faster sideways ([#1993](https://github.com/DenisSergeevitch/whales2human/pull/1993)). So the one could have made the other. It does not: with the turning sideways taken out the gap is still 2.8% shorter (1.8 to 3.8, 18 of 22 tags), and with the turning up and down out as well 2.7% (`through_turning.py`). Why a rolled whale clicks faster is open.

**The clicks of one tag were those of another whale.** In the click table the name `sw16_134a` stands for a male off Norway. The whale of Dominica is `sw16_134ad` there. With its clicks vote 1 is +6.4% (+3.7 to +9.7) and vote 2 −0.1% (−2.8 to +2.1). The table above has the right clicks, the other tables on this page have the wrong ones for this one tag of 22.

## Belly up in other fits

The first version of this page said that the vote hangs on a straight line laid through the tilt of the nose. **That was wrong,** as @DenisSergeevitch showed in review. With the tilt in free steps the vote stays (`flex.py`):

| Back up against belly up | Difference | Tags | p |
| --- | ---: | ---: | ---: |
| Planned fit | +6.0% (+3.2 to +9.3) | 16 of 22 | .001 |
| Tilt in steps of 5 degrees | +5.7% (+2.9 to +8.9) | 18 of 22 | .0004 |
| Tilt in steps of 10 degrees, depth in steps of 50 m | +4.3% (+2.2 to +6.4) | 15 of 22 | .0009 |
| Nose within 20 degrees of level | +5.3% (+2.9 to +7.9) | 17 of 21 | .0004 |
| *Only windows clearly on the back or belly, a plain difference:* | | | |
| Tilt in steps of 5 degrees | +2.5% (+0.6 to +4.2) | 17 of 22 | .012 |
| The same, each dive with its own steps of 10 degrees | +1.9% (−0.1 to +4.2) | 14 of 22 | .08 |
| The same, each dive with its own steps of 5 degrees | +1.5% (−1.2 to +4.4) | 12 of 21 | .27 |

- The upper rows give a slope stretched from fully belly up to fully back up, and windows on a side count in it. The lower rows compare clear windows. So part of the way from 6% to 2% is the measure.
- The closer the comparison is kept within one dive, the smaller the difference and the fewer the windows. Matching keeps 939 of 1,908 windows with the belly up. Its interval still allows a modest effect in the planned direction. So it fails to confirm the vote and does not refute it.
- Tilt and posture are tangled: the nose moves the gap by 9% from level to straight up, and whales are belly up when it points down. Without the tilt in the fit the sign turns round (−1.6%, p = .08, and −0.8% when the side stays in the fit, by @siriusfreak).

## What it means

- The whale searches at the same pace on its left and on its right side. That fits the way sperm whales take the sides in turn, and it speaks against one side serving the sonar better.
- **By the rule of the plan posture goes with the pace of the clicks,** since one vote passed. What it goes with is being rolled over, by about 3%. That is small beside the 9% of the tilt.

## Limits

- **We cannot say that prey is far.** The click lists of these whales hold no buzzes, only stray short gaps (found by @siriusfreak). So the rival that a whale rolls and clicks faster when prey is near was not tested, though a first version said so.
- The second program has little power. Its interval reaches from −3 to +6%, so it neither supports nor contradicts.
- All tags are from Dominica and have served other questions here.

## What to preserve

- Set like beside like where two causes are tangled, and look at the plain means first. When the fit and the matching part, test the reason before naming it. We named the straight line and had not tried steps.
- The tilt of the nose is a strong cause of the click gap. [Hartvig (2011)](https://hdl.handle.net/10023/3139) already saw slight signs of longer gaps with the nose down in a first look. Take it into account in any work on search clicks.

## Credit

Click times: **Tiago A. Marques and colleagues**, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Posture: [S06](../../SOURCES.md#s06-depth-and-posture), with the Dominica Sperm Whale Project. An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
