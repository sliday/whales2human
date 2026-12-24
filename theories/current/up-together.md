# T-2405 · Do companions get into step during a dive? Unclear: 30 joint returns, 19 to 24 by chance

**Unclear. A lead from one group of whales, and no finding.**

Four sperm whales that hunted close together often came back to the surface within two minutes of each other. That was [known](gulf-clocks.md). It could be left over from the start: they leave together, dive for about as long, and return together. So we counted the returns after dives begun **more than five minutes apart**. There were 30.

- By the chance we fixed beforehand 19 are expected (p = .010, limit .025). By that rule the whales "meet".
- That chance turned out to be too easy to beat. It contains dives that no whale could have made. Without them **24 are expected and p is .06 to .07**, which misses the limit.

**We do not claim that something brings these whales into step below.** What we can say is smaller: their joint returns are not only those of dives begun together. There is no sound in these records, so nothing here shows that they listen to each other.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2405](https://github.com/DenisSergeevitch/whales2human/pull/2405) · 23 December 2026 · follows [T-1565](../failed/together-again.md), [T-1669](gulf-clocks.md) and [T-1434](../failed/end-together.md) · [plan, public before the score](../../experiments/up-together/plan.md) · [output](../../experiments/up-together/output.txt) · [replay](../../experiments/README.md#up-together)

One agent did the study. A second agent of the same model reviewed it, and [its objections](#what-the-review-changed) turned the verdict from "a strong lead" into "unclear". No person has checked it.

## Why this question

At the surface whales can see and touch. Hundreds of metres down, sound is what is left. So it matters where they get into step.

| Explanation | Dives begun within 5 min | Dives begun further apart |
| --- | --- | --- |
| Carried over: leave together, dive for the usual time | as chance | as chance |
| Joint dive: agreed at the surface, same length | more than chance | **as chance** |
| Meeting: the return is timed by the companion | more than chance | **more than chance** |

**The people who tagged these whales saw little of this.** Three of the four moved over the surface together, but "the timing and depth of their dives were mostly not" in step, and they "generally dived at staggered intervals" ([Irvine et al. 2017](https://doi.org/10.1002/ece3.3322)). Our counts agree with that. Of 291 comparisons made while both tags were recording, 51 were joint returns. The other 240 were not. The question here is only whether 51 is more than luck, and where the extra ones come from.

## Result

Depth once a second on four whales in the Gulf of California, 27 to 30 March 2007 ([Irvine et al.](https://doi.org/10.5441/001/1.rj857167), CC0). For chance every whale keeps the times at which it went down, and its dive lengths change places among neighbouring dives.

| Came up within 2 min of a companion | Cases | By chance | p |
| --- | ---: | ---: | ---: |
| **Dives begun more than 5 min apart (decides)** | **30** | **19.4** (12 to 28) | **.010** |
| **The same, no dive may outlast the whale's next start** (after the score) | **30** | **23.5** (16 to 31) | **.07** |
| Dives begun within 5 min | 21 | 13.1 | .017 |
| The same, no dive may outlast the next start (after the score) | 21 | 15.5 | .07 |
| All | 51 | 32.5 | .0006 |

**The p-values are not fresh evidence that the whales are in step.** The total of about 50 was published before our plan, and a total that high nearly always brings a high count in the first row too. What is new is the split: 30 of the 51 is about the share that chance gives, so the extra cases are not only among dives begun together.

## Why the planned chance is too easy to beat

When dive lengths change places, 14% of the dives last past the moment when the whale really went down again. The plan said so. We tested what it does only after the score.

**Whales with no link at all can pass.** We made up whales that ignore each other below:

| Made-up whales, 200 groups each | Pass the planned rule | Pass with the stricter chance |
| --- | ---: | ---: |
| No link, whole records slid | 1.5% | 0% |
| No link below, wait for each other at the surface | 0.5% | 1% |
| **No link, the real starts, no impossible dives** | **11%** | **1%** |
| Meet as often as published | 69% | 64% |

The rule should let about 2.5% pass. The third row lets through four times as many ([output](../../experiments/up-together/after-review.txt); the reviewer's own program gives 10.5% and 3%). The unlinked groups in the plan either moved the starts or contained impossible dives themselves, so they passed in only 1 to 4% of tries.

**Is the stricter chance too strict?** Perhaps a little. A whale that comes up early to meet also goes down early afterwards, so the real starts carry a trace of a real meeting, and the stricter chance hides part of it. In made-up whales that meet as often as published, this lifts chance by 1.7 on average. In the real records it rises by 4.1. A rise that large came up in 10% of those groups, and in 14% of the groups with no link. So it does not tell the two apart, and it is not a reason to keep the planned chance.

Three programs give p = .070, .066 and .059 for the stricter chance. The differences are the luck of the shuffling. A first version of ours mixed the dives too little and gave .060. It was replaced before the page was written.

## "More than five minutes apart" does not mean "apart"

The plan said that a meeting after dives begun at different times cannot be agreed at the surface. **That is wrong.** The whales rest for about 8 minutes between deep dives. One that leaves 6 minutes after its companion may have been beside it when the companion left. So we split the 30 cases, after the score:

| When the first whale left, the later one was | Cases | By chance, planned | By chance, stricter |
| --- | ---: | ---: | ---: |
| between two deep dives, so perhaps with it | 9 | 4.6 (p = .02) | 4.6 (p = .02) |
| **still below on its dive before** | **21** | **14.7 (p = .05)** | **19.0 (p = .32)** |

The second row is the one that would point to the time below. Under the stricter chance it shows nothing. For dives begun more than 10 minutes apart it is 22 against 18.5 (p = .19).

## Other attempts to break it

Planned checks, all with the planned chance, so they lean towards "yes":

| Dives begun apart | Cases | By chance | p |
| --- | ---: | ---: | ---: |
| More than 3 min apart / more than 10 min | 37 / 22 | 23.4 / 15.0 | .004 / .040 |
| Up within 1 / 3 / 5 min | 14 / 38 / 57 | 9.2 / 28.1 / 46.1 | .07 / .02 / .02 |
| From hour 6 / 9 / 12 | 25 / 23 / 19 | 17.2 / 16.0 / 13.9 | .04 / .04 / .09 |
| Without the pair 4405841 and 4405963 | 20 | 15.3 | .10 |
| Another four whales, mostly kilometres apart | 13 | 18.2 | .93 |

**Three of the six pairs show nothing.**

| Pair | Cases | By chance | p |
| --- | ---: | ---: | ---: |
| 4405841 and 4405963 | 10 | 4.1 | .004 |
| 4400837 and 4405963 | 10 | 5.8 | .05 |
| 4400837 and 4405843 | 4 | 1.3 | .03 |
| 4400837 and 4405841 | 4 | 4.8 | .75 |
| 4405841 and 4405843 | 2 | 1.8 | .58 |
| 4405843 and 4405963 | 0 | 1.5 | 1.0 |

The strongest pair is the one whose clocks or habit [T-1669](gulf-clocks.md) doubts.

Chosen after the score:

- **It is mostly one whale and one day.** Without 4405963 there are 10 cases against 8.0 (p = .27). After hour 27 it is 8 against 7.7.
- **Two other kinds of chance speak for the lead.** Whole records slid by up to 40 minutes give 20.0 (p = .010), and dives dealt together with the rest after them give 21.0 (p = .025). Neither makes impossible dives. Neither keeps the common starts.
- Counted as 25 separate occasions: 17.5 by chance, p = .02, with the planned chance.
- **Who changes its dive** is not shown. The first whale down stayed 3.2 min longer than usual, by chance 2.2. The later one 2.2 min shorter, by chance 3.6.
- **Clocks.** Made-up errors of up to two minutes lower the count to 24 in the middle case ([output](../../experiments/up-together/after-clocks.txt)). An error blurs joint cases and does not make them.

**The lead of T-1434 is on the line.** Dives begun within five minutes ended 7.7 min apart, 9.2 by chance (102 pairs). The planned p is .0498, just inside its limit of .05. Five other runs of the same shuffling give .038 to .058. That is no clear repeat.

**Recounts.** The reviewer made the dives again from the archive and counted from the text of the plan: the same 21 and 30 cases, 13.1 and 19.4 by chance, p = .008 ([check.txt](../../experiments/up-together/check.txt)). A second program by the first agent gives 13.1 and 19.2. Its p of .003 rests on only 999 shuffles.

## What the review changed

*Correction, 23 December 2026.* The first version of this page, in the public draft (`c08c62d92`), said "a strong lead" and "something seems to bring these whales into step during the dive, hundreds of metres down". Both are withdrawn. It also said that whales with no link pass in 1 to 4% of tries, which left out the kind of whales that pass in 11%. No count changed. The earlier outputs are kept.

## Limits

- **One group on one occasion**, used here before for other questions. The p-values speak about these two days.
- **Something outside can bring two whales up at once:** a boat, or prey that leaves.
- No sound. At one or two kilometres the whales could probably hear each other's clicks, but nothing here measures it.
- A real meeting is not excluded either. If the whales met as often as the published total suggests, the stricter test would miss it in about one of three tries.

## What would settle it

Another close group with depth on every whale for a day or more. Freeze two things before looking: no dealt dive past the next start, and only cases in which **the later whale was still below when the first one left**. With sound on the tags, the next question is whether the companion's clicks stop first ([T-1229](companion-stop.md)).

The pressure tags off Dominica cannot do it: T-1434 had 73 dives in all, so only a few such cases can be expected.

Data: Ladd M. Irvine, Bruce R. Mate, Daniel M. Palacios and Tomas M. Follett (2019), Movebank Data Repository, CC0 ([S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags)). Paper: Ladd Irvine, Daniel M. Palacios, Jorge Urbán and Bruce Mate (2017), [Ecology and Evolution 7, 7822–7837](https://doi.org/10.1002/ece3.3322).
