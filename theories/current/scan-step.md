# T-1894 · A hunting sperm whale turns its beam sideways by an even step from click to click

**When a searching sperm whale clicks less often, it turns its nose more slowly, and sideways the two cancel out.** With gaps 10% longer the turning sideways is about 9% slower: slope −0.99 (95% from −1.19 to −0.78), where −1 is an even step. That is seen on 19 of 20 tags. Up and down nothing of the kind is seen (−0.03). The step is much the same from whale to whale, 0.35 to 0.49 degrees a click on all 20 tags (for each window the turning sideways a second times the median gap, then the median over windows). **The planned test, on turning in any direction, found a tie but no even step** (−0.51, p = .002). The sideways part was seen afterwards. Foretold for three whales left out before, it held by the rule (−0.57, p = .003), but one whale of the three carries it. Without that whale the mean is −0.04.

![Turning of the nose against the gap between clicks, sideways and up and down](../../experiments/scan-step/results/step.png)

2026-12-23 · a tie holds, the even step sideways is a strong lead · @boris-timofeenko · [#1894](https://github.com/DenisSergeevitch/whales2human/pull/1894) · [Plan](../../experiments/scan-step/plan.md) in [ad65946](https://github.com/boris-timofeenko/whales2human/commit/ad65946c2030e9e1764d05fbd5f4bfe90b0869bd), [second plan](../../experiments/scan-step/plan-2.md) in [60a6a54](https://github.com/boris-timofeenko/whales2human/commit/60a6a54b1d8428de01219884a4046bc14ef5b3e4), each before its score · [Output](../../experiments/scan-step/results/)

**Corrected on 2026-12-23** in [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953). The clicks of one of the 20 tags were those of another whale. In the click table the name `sw16_134a` stands for a male off Norway, and the whale of Dominica is `sw16_134ad` there (found by @siriusfreak in #1908). All numbers of the first plan and after it are counted again with the right clicks. Those of the merged version stand in brackets where they matter. The second plan does not use this tag.

**The mix-up made a blind control.** This tag had been the odd one: a step of 0.95 degrees where all others had 0.35 to 0.49, and a sideways slope of +0.12. With the clicks of its own whale it is 0.36 degrees and −0.76, like the rest. Clicks of another whale do not fit the turning, clicks of the same whale do.

## Why ask

A sperm whale looks around with clicks that leave its nose in a narrow beam. A lighthouse that flashes less often must turn more slowly to leave no gap. Does the whale do so? **That whales which turn faster click faster is known.** [Fais and colleagues (2015)](https://research-repository.st-andrews.ac.uk/bitstream/10023/8168/1/Fais_et_al_BES_final.pdf) showed it in eight males off northern Norway: right after a chase the mean of the first ten gaps falls as the whale turns faster (rank r −.5, 615 chases, the same sign in every whale). Their reason is ours too: fast turns sweep new water, so the clicks must come faster to cover it. [Madsen and colleagues (2013)](https://cetaceos.webs.ull.es/papers/2013/Madsenetal.2013.Echolocation%20in%20Blainville%E2%80%99s%20beaked%20whales.pdf) found the same in Blainville's beaked whales, and state the limit: for a search without holes the turning must stay below the width of the beam over the gap. The first version of this page knew only the abstract of the first and said that no measure was found.

**What this page adds,** as far as a search has shown: the tie through the whole search and not only after a chase, sideways and not up and down, and its size, a slope near −1 with about 0.4 degrees from click to click. Nobody was found who had worked out an angle for each click. [Laplanche and colleagues (2006)](https://doi.org/10.1121/1.2184987) write of pitching and yawing in step with the clicks, and we could read only the abstract. The step is a tenth of a beam of some 4 degrees. So the wish to leave no holes does not explain why it should be this small.

## The two planned scores

Search phase only: deeper than 70% of the greatest depth of the dive, no buzz or pause within 20 s. Windows of 20 s, slopes of logarithms within each dive, with depth and the place in the dive taken out.

| Slope of turning on the gap | Mean over tags | Below zero | One-sided p |
| --- | ---: | ---: | ---: |
| **First plan, any direction,** 20 tags, 2,652 windows | **−0.51** (−0.72 to −0.29), was −0.45 | 17 of 20 | **.002** |
| Then seen: sideways | −0.99 (−1.19 to −0.78), was −0.94 | 19 of 20 | .003 |
| Then seen: up and down | −0.03 (−0.41 to +0.33), was +0.06 | 10 of 20 | .38 |
| **Second plan, sideways,** 3 tags left out before, 508 windows | **−0.57** | 2 of 3 | **.003** |
| Beside it: up and down | +0.07 | 1 of 3 | .56 |

A slope of −0.3 would have been found by the first test in 94% of made-up sets. Both tests moved the turning of each dive round against its clicks for the level of chance.

**The three whales of the second plan** give −0.13, −1.63 and +0.06. A recount by @siriusfreak with other random draws puts the p at .004 to .007. The rule was passed, but this is thin. They swam on the same days as three whales of the first set.

## Trying to break it

- **Excitement.** A whale near prey clicks faster and moves more. Then all movement should follow the clicks alike. The rate of roll does so weakly (−0.37, −0.72 to +0.02), the strokes too (−0.35), up and down not at all. With roll and strokes taken out, turning in any direction still gives −0.40 (p = .0005). A first version also gave a slope far from any buzz. The click lists of these whales hold no buzzes, only stray short gaps, so nearness of prey was **not** tested.
- **Like with like.** In [#1908](https://github.com/DenisSergeevitch/whales2human/pull/1908) a planned result on these tags fell, since the tilt of the nose moves the gap and we had taken it out by a straight line. So here too we set only windows of one dive with like tilt and depth side by side (`match.py`). Sideways the slope is −1.28 (−1.61 to −0.95) with the tilt within 10 degrees and the depth within 50 m, −1.30 within 5 degrees and 30 m, and −1.15 (−1.35 to −0.93) with nothing matched at all, 18 to 20 of 20 tags below zero. **So the even step does not come from the fit.** Up and down turns to the other sign (+0.40, 6 of 20 below zero). The three whales of the second plan stay as mixed as they were.
- **Other settings.** Windows of 10 s give −0.98 sideways (22 of 22 tags), smoothing at half and double the limit −0.95 and −1.16, the first and second half of the bottom time −1.19 and −0.85. Windows of 40 s leave only 5 tags.
- **A second program** goes from click to click in runs of 25 and uses ranks: sideways r = −.20, below zero on 22 of 22 tags, up and down +.03.
- **It holds from whale to whale too.** Tags with longer gaps on the whole turn more slowly sideways, r = −.65 over 20 tags (p about .002, some whales wore two or three of them). The merged version said the reverse, r = .00. The one wrong tag had hidden it. Seen after the scores.
- **The ends of the range** bend toward zero in the figure. With gaps 20% shorter than usual the turning is 11% faster and not 25%.

## What it may mean

1. **An even scan.** The whale keeps the overlap of its beams sideways and does not care up and down. Prey that lies in flat layers would be a reason.
2. **The strongest rival is plain geometry.** A whale that keeps its nose on something at a distance r while it swims past turns at a rate that falls as 1/r. Its clicks wait for the echo, so their gap grows with r. The product stays the same with no plan about steps. Then the even step would be a sign of gaze: the whale holds its beam on things beside its path.

**A first look at which it is** (`scan_or_gaze.py`, after both scores) does not settle it. A gaze on one thing turns one way while it lasts. In 41% of the windows the nose goes one way only, and there the slope is −0.71 (−0.93 to −0.48). Where the nose swings back it is no weaker, −0.90 (−1.31 to −0.49), which speaks for a scan. But slow changes over minutes follow closer (−1.23) than quick ones from one 10 s to the next (−0.43), as a slowly changing distance would have it.

Either way the turning and the clicking of a searching whale are one act.

**Next decisive test.** Echoes in the sound of tags give the distance of what the whale looks at. If the tie stays with that distance taken out, it is a scan, if it goes, it is a gaze. And new whales off other coasts: slope sideways below −0.5, one-sided p < .025, at least 8 tags.

## Limits

- All tags are from Dominica, 2014 to 2016, and have served other questions here. The first set found the sideways part, so it cannot confirm it.
- The nose is smoothed below 0.08 Hz, so turning within a stroke is not seen. The step of 0.4 degrees is that of the smoothed path. The tag sits on the body, and a sperm whale can hardly turn its head without it.
- The gap varies by only 10% within a dive once depth is taken out.
- The first program drew 500 and not 1000 shuffles for the score, to save time.

- **Recount.** @siriusfreak rebuilt both plans, the matching, the second program and the diagnostics from the raw files with a program of their own, and gets the same slopes. With 1000 shuffles as frozen, the first test has p = .001.

## What to preserve

- The size of a turn does not care whether left and right are swapped, so tags with a mirrored axis can still serve here.
- Part a movement into sideways, up and down and roll before calling it effort.

## Credit

Click times: **Tiago A. Marques and colleagues**, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Posture: [S06](../../SOURCES.md#s06-depth-and-posture), with the Dominica Sperm Whale Project. Repair of the compass: [compass repair](../../discoveries/compass-repair.md) by @abarsegov. An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
