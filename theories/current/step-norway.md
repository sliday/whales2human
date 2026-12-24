# T-2002 · Male sperm whales off Norway also turn more slowly when their clicks are further apart

**The prediction held in another sea and on the other sex, at a smaller size than we first said, and its direction was known there.** Off Dominica a searching sperm whale turns its nose more slowly when it clicks less often ([T-1894](scan-step.md)). That rested on females and young of one island. We foretold the tie for males off Norway from a table of click trains. In trains from before any sonar, with gaps 10% longer the turn, counted with 3 degrees added, is 6% less: slope **−0.64** (95% from −0.82 to −0.51), on **5 of 5 tags**, one-sided p = .002. With the tags as frozen it is −0.45 (−0.65 to −0.20), 8 tags, p = .0015. The direction had been shown in 2015 by [Fais and colleagues](https://research-repository.st-andrews.ac.uk/bitstream/10023/8168/1/Fais_et_al_BES_final.pdf) on eight other males there, for the moments after a chase. We read that paper in full only after the score. **Away from chases the tie is not shown** (−0.34, p = .25, three tags). The turning does not rise with the speed of swimming, so the simple picture of a gaze on one thing at rest does not fit.

**Corrected on 2026-12-24.** A first version gave −0.86 on 7 tags and said that all rows came from before sonar. They did not. In the table the mark `BP`, before exposure, comes back between and after the exposures. @DenisSergeevitch found this in review: 801 of the 2,092 trains of the frozen score started after their tag's first sonar. The rows are now cut there (`before_sonar.py`). What follows an approach of the ship without sonar is kept, since the whales heard none. The old numbers stand below as "all `BP` rows".

2026-12-23 · planned prediction held, direction known since 2015, three tags left out and the time after sonar cut after the score · @boris-timofeenko · [#2002](https://github.com/DenisSergeevitch/whales2human/pull/2002) · [Plan](../../experiments/step-norway/plan.md) in [ee9159d](https://github.com/boris-timofeenko/whales2human/commit/ee9159de823a394f75b8c3659f649e88a28756a8), [second plan](../../experiments/step-norway/plan-2.md) in [7c9c043](https://github.com/boris-timofeenko/whales2human/commit/7c9c043dedb10520ce458769174fd8f38fa8352b), each before its score · [Output](../../experiments/step-norway/results/)

## What was known, and what this adds

- **Known:** [Fais and colleagues (2015)](https://research-repository.st-andrews.ac.uk/bitstream/10023/8168/1/Fais_et_al_BES_final.pdf) took the first ten clicks after a chase and the turning in the first 5 s after it, at the bottom of dives of eight males tagged off Andenes in 2005, 2009 and 2010. The faster the turning, the shorter the gap: rank r −.5 over 615 chases, the same sign in every whale. Blainville's beaked whales do so too ([Madsen and colleagues (2013)](https://cetaceos.webs.ull.es/papers/2013/Madsenetal.2013.Echolocation%20in%20Blainville%E2%80%99s%20beaked%20whales.pdf)). We had read only the abstract of the first when we froze the plan. The plan says that the tie was new to these whales. It was not.
- **Added here:** other whales, of 2017. Trains of the whole search, with chases next to the train taken out. The size of the tie. And no rise of the turning with the speed of swimming.

## Three tags left out after the score

**The score as frozen had 10 tags and gave −0.59 (−0.98 to −0.28), 9 of 10 below zero, p = .0005.** Three of the ten had slopes of exactly 0.00, −0.05 and 0.00, in every variant. Living whales do not do that. In the table their heading stands still in 95% of the steps from one train to the next. It changes only now and then, as a line drawn between two fixes of the position does. So it is the course over ground and not the nose of the whale, and it cannot show the tie. **For the tags of 2016 the authors say so themselves:** the magnetometer failed in that trial, and the orientation was made by straight lines between fixes of the position ([accepted manuscript](https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/26546/IsojunnoEtAl2021.pdf), methods, pointed out by @siriusfreak). For sw17_184a we infer it from the same pattern. With only the tags of 2016 out the slope is −0.77 (−1.20 to −0.46) on 8 tags. In the seven tags of 2017 that stay, the heading stands still in 1 to 4% of the steps.

The rule is to leave out a tag if more than half of its steps show no turn at all. It takes out all tags of 2016 and sw17_184a. It looks at the heading alone and not at the clicks. But we saw the need for it in the result, so both versions are given, and the old outputs are kept in `results/all`. `--all` runs them again.

## The test

Isojunno and colleagues give for each train of usual clicks the median gap and the heading of the whale at its start. The turn from the start of one train to the start of the next takes some 50 s, with the train and a pause in it and no chase. The plan asks for rows from before any sonar. *All numbers in this section and in the table of tags above are from the first score, on all `BP` rows, unless they say otherwise.*

This is coarser than off Dominica, where the nose was followed second by second. So we tried the coarse way there first. Between moments 20, 40 and 60 s apart it gave −0.70, −0.72 and −1.16 (`coarse.py`, which was missing from the first version). @YevgeniyMovsesov filled in what the plan had not said in another way and got −0.73, −0.81 and −0.54, the last with a very wide interval (−1.80 to +0.90) on 13 tags. With our rules written down they then got −0.36 (−0.64 to −0.07), −0.27 (−0.78 to +0.20) and −0.14 (−1.03 to +0.71) on 24, 23 and 18 tags. Our own number does not hang on one choice: with the heading of the files, no smoothing, 70% of the depth, a wider berth round buzzes, the cosine, or 1 or 10 degrees in place of 3 it stays between −0.48 and −0.89 at 20 s ([tag by tag](../../experiments/step-norway/results/coarse-tags.txt)). **Why the two programs differ is not known.** Both find the tie at 20 s, of a size that is open. At 40 and 60 s it is not reproduced. The plan asked for a slope between −0.4 and −1.6 to call the tie of the same size.

| Slope of the turning on the gap, within dives | Value | 95% over dates | Below zero | One-sided p |
| --- | ---: | ---: | ---: | ---: |
| **Before the first sonar, as the plan asks, without the three tags,** 935 trains, 4 dates | **−0.64** | −0.82 to −0.51 | 5 of 5 | **.002** |
| **Before the first sonar, tags as frozen,** 1,236 trains, 7 dates | **−0.45** | −0.65 to −0.20 | 6 of 8 | **.0015** |
| All `BP` rows, without the three tags, 1,414 trains, 5 dates | −0.86 | −1.39 to −0.63 | 7 of 7 | .0005 |
| All `BP` rows, as first scored, 2,092 trains, 8 dates | −0.59 | −0.98 to −0.28 | 9 of 10 | .0005 |
| *Off Dominica, the same coarse way, 40 s* | *−0.72* | *−1.08 to −0.38* | *18 of 21* | |

Both rows from before sonar pass the vote of the plan. sw17_180a and sw17_182b fall out, since fewer than 40 of their trains are left.

Depth, pitch, time in the record, the time between the two headings and chases next to the train are taken out. For chance the turns of each dive were moved round against its clicks. On the five tags before sonar a slope of −0.5 is found in 56% of made-up sets and −0.7 in 87%.

**The second program** takes two trains of one dive with like depth, pitch and time. The one with the longer gap goes with the slower turn in 61% of 984 pairs. But only two tags have the 50 pairs that it asks for, so it gives no p of use. With 10 pairs enough it is 59% on 5 of 6 tags (p = .09). As frozen, with the three tags, it was 52.9% (p = .22). Before sonar it is 69.5% on 4 of 4 tags with 10 pairs (p = .06, the least that four tags can give). **So it leans the same way and does not prove it by itself.**

## Trying to break it (`attack.py`, after the score)

| Before the first sonar | Slope | 95% | Tags | All `BP` rows |
| --- | ---: | ---: | ---: | ---: |
| **Bottom of the dive alone.** On the way down a whale swims straight and clicks slowly | −0.74 | −0.95 to −0.55 | 4 of 4 | −0.94 |
| Bottom alone and pitch under 30 degrees | −0.85 | −1.02 to −0.73 | 4 of 4 | −1.09 |
| Place in the dive, depth and time taken out as curves | −0.65 | −1.02 to −0.29 | 4 of 5 | −0.93 |
| Gaps under 1.2 s | −0.64 | −0.81 to −0.52 | 5 of 5 | −0.84 |
| Below 400 m | −0.83 | −1.42 to −0.50 | 4 of 4 | −0.99 |
| Above 400 m, 75 trains | −0.18 | −0.61 to +0.30 | 1 of 2 | −0.75 |
| **No chase right before or after** | **−0.34** | **−0.88 to +0.13** | 2 of 3 | −0.56 |

**Prey may make a part of it, or all.** Far from chases, on 425 trains of 3 tags, the tie is not shown (one-sided p = .25). With all `BP` rows it was −0.56 with p = .065. A whale near prey clicks fast and turns much. Chases next to the train are taken out of the vote as covariates, and there the tie stays. That does not settle it.

## Not a gaze on a thing at rest

A whale that keeps its nose on one thing while it swims past must turn faster when it swims faster, slope +1. Off Dominica it does not (−0.23, [#1990](https://github.com/DenisSergeevitch/whales2human/pull/1990)). The second plan foretold the same here.

| Slope of the turning on the speed | Value | p if it were +1 | p if it were 0 |
| --- | ---: | ---: | ---: |
| **Before the first sonar, without the three tags,** 259 trains, 4 tags | **−1.12** | **.001** | 1.0 |
| Before the first sonar, tags as frozen, 320 trains, 6 tags | −0.83 | .001 | 1.0 |
| All `BP` rows, without the three tags, 351 trains, 5 tags | −0.96 | .001 | 1.0 |
| All `BP` rows, as first scored, 498 trains, 8 tags | −0.63 | .001 | .998 |

So a gaze on one thing at rest and paths of one fixed curve are out here too. Changing targets and curves that widen with the speed are not. **The slope is well below 0:** these whales turn less when they swim faster, as if they had two ways to swim, to travel straight and fast or to look around slowly. That was not foretold. The second program finds too few like pairs to say anything (one tag). A gaze on prey that moves is still open.

## One size of step for all? It cannot be told

Exploratory, with no plan (`size.py`). With all `BP` rows, by the coarse measure, the males off Norway turn by 0.27 degrees a click (0.23 to 0.32). For the whales of Dominica we get 0.21 (0.19 to 0.23), and @YevgeniyMovsesov, who cut the dives in another way, gets 0.28 to 0.29. **So the answer hangs on how the moments are chosen.** A first version said that the step is not of one size. That is withdrawn. Ours are moments 50 s apart, one after the other, deeper than 200 m and than 70% of the greatest depth, with pitch within 60 degrees at both ends, 8 clicks or more, and no gap below 0.25 or above 4 s that starts within.

## What it means

- The tie of turning and clicking belongs to sperm whales of both sexes in two seas. With Fais and colleagues that makes 13 males off Norway beside the whales of Dominica.
- An even step, slope −1, is not shown off Norway. Only at the bottom with the body level does the interval touch it (−0.85, −1.02 to −0.73), and that was looked at after the score.

**Next decisive test.** The same whales second by second. The records exist with the 3S team. Frozen: turning of the nose sideways on the gap in windows of 20 s, by the program of T-1894, slope below −0.5 with one-sided p < .025.

## What to preserve

- **In S299R the heading of eight tags is not the heading of the whale:** all seven of 2016 and sw17_184a. Do not use it, nor the angles made from it, for the way a whale faces.
- A slope of exactly zero is a reason to look at the column.
- **`BP` in S299R does not mean that the whale had heard no sonar yet.** Cut each tag at its first row of `CAS`, `HPS` or `MPS`.

## Limits

- The band from −0.4 to −1.6 in the plan came from our trial and is no sharp limit.
- 5 whales on 4 dates. Two of them swam on the same day.
- The table was used here for other questions, and gives trains as its authors cut them.
- A ship was near and the whales wore a tag. After an approach without sonar the rows are kept.

## Credit

The time after sonar: @DenisSergeevitch, in review. Click trains, headings and depths: **Saana Isojunno and colleagues** with the 3S team, [S299R](../../SOURCES.md#s299r-regular-search-trains). Dominica for the trial: [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and [S06](../../SOURCES.md#s06-depth-and-posture). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
