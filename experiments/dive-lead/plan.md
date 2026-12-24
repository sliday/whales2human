# Plan · When two sperm whales dive together again, does the same one go first?

@NikitaZhidkov with Claude Code (Opus 5.6) · 24 December 2026 · written before the score

## Question

Two sperm whales lie side by side and leave for depth within seconds or minutes of each other. About an hour later they are back and leave together again. Who goes first now? Three answers are possible.

- **They take turns.** The one that followed last time goes first now. Then a whale's act depends on what its companion did an hour ago.
- **The same one goes first.** One whale leads for the day, or for years.
- **Neither.** What happened last time tells nothing.

## What is known

- Bald ibises in a V [swap the lead within pairs](https://doi.org/10.1073/pnas.1413589112). In finless porpoises that dived in step [the leader often changed](https://doi.org/10.1371/journal.pone.0028836), though two adult males tended to follow. Male bottlenose dolphins that surface in step showed [no lasting leader](https://doi.org/10.1111/eth.13025). We read these as abstracts or in parts. We found no test in sperm whales of who goes first on the next dive. Our search was short.
- **Closest result and shared encounters: [T-2023](../../theories/current/dive-order.md),** the same photographs. It asked if the whale that went first on *other days* goes first again. One whale, Knife, does (44 of 49). For the rest it was 51.3% of 195. It did not ask about the last dive of the *same day*. That is the observation that separates us.
- T-2023 read only part of the dives. It counted codes that begin with F, so it lost most dives beside a calf. It also left out every whale that was given class M (mature male) even once. We see now that this removed Pinchy, Rounder and Jocasta, females with 470 to 666 rows as adults and one or two rows as M. So its answer about the other whales can be tested on joint dives that it never read.

## Data

Konrad, Frasier, Whitehead and Gero 2018, 25,001 rows, 2005 to 2016, [Zenodo copy of the Dryad set](https://zenodo.org/records/4937636), CC0, [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records). SHA-256 `10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f`. A sperm whale lifts its tail as it leaves for depth, so a photograph of the tail is the time of a dive.

## Rules

1. **Dive of an adult.** Class `A`, `AA`, `AC` or `CA`, and a Part that contains `NNF`, `ESCF`, `ESF`, `NN` + digit + `F` or `SLOWF`, or is one of `F`, `FF`, `FFF`, `EF`, `RDF`, `LDF`, `DORSAL F`, `DORSAL FLUKE`, `F - DORSAL SIDE`, `F- LOB`, `F - LOB`, `F - NOPIC`. This is the full list. `SF` and the codes with it are not dives: 35% of these whales are photographed again within 20 minutes, against 1 to 4% after `F`, `NNF` and `ESCF` ([T-2511](https://github.com/DenisSergeevitch/whales2human/pull/2511)). `FCF` alone is the tail of the calf.
2. **Time.** DateTime, rounded to whole seconds. Tail photographs of one whale less than 120 s after the one before are the same dive, and the first one counts. In each cluster (whales side by side, one Cluster number on one day) a whale has one dive, its first.
3. **Left out:** rows without a whale number, whales with more rows of class M than of A and C together, and whales on a day with more rows of class C than A.
4. **Joint dive.** Two whales of one cluster whose dives are 1 to 300 s apart. The earlier one went first. Equal seconds have no order and are left out.
5. **Main set.** Without Knife (5562), whose habit is known, and without February and March 2015, when two cameras ran 142 to 157 s apart.
6. **The test.** Each joint dive with the last joint dive of the same two whales on the same day, if that was at most 90 minutes earlier. Score: the share in which the same whale went first both times.
7. **Second test, a lasting order.** A whale's record is (times first − times second) / (joint dives + 2), over all partners and all *other* days. The whale with the better record is forecast to go first, a tie counts half. Only joint dives that T-2023 did not read are scored.
8. **Chance.** For the test, the order of each cluster is reversed or not by a coin, 20,000 times. This keeps every tie inside a cluster. For the second test whole days are reversed, 5,000 times. Both p are two-sided. Ranges: 95%, whole days as units, Student's t with as many days as carry weight.

## Counts, known before the score

3,938 dives of named adults on 373 days. 690 joint dives of 222 pairs on 219 days in the main set. In 137 cases the same two dived together again that day. **83 cases on 46 days, 38 pairs, 40 whales fall within 90 minutes: the test.** So the claim covers one joint dive in eight. Most are 50 to 70 minutes after the last, which is one dive of a sperm whale. 19 are from one day, 5 February 2010. 14 of those lie only about 20 minutes apart. The second test has 327 joint dives on 153 days.

Half of the joint dives are under 10 s apart. [Full counts](design.txt).

**What we have seen:** the published results of T-2023, which used the orders of 363 of these 690 joint dives (502 with Knife and all of 2015), but not the share of rule 6. The score of rule 6 has not been run. The program was tried on invented orders only.

## Decision

| Verdict | When |
| --- | --- |
| **TURNS** | p ≤ .05 and the share is under 50% |
| **SAME** | p ≤ .05 and the share is over 50% |
| **NEITHER** | p > .05 and the whole range lies between 30% and 70% |
| **UNDECIDED** | anything else |

NEITHER would rule out that pairs swap, or keep, their order in three of four dives. The second test: a lasting order is shown beyond Knife if p ≤ .05 and the share is over 50%. It has its own 5%.

## Rivals

| Explanation | Same whale again | What else it predicts |
| --- | --- | --- |
| Taking turns | under 50% | gone when a dive between was not seen (over 90 minutes) |
| A lasting leader | over 50% | the same agreement with other days |
| A leader for the day: hungrier, more rested, in front | over 50% | more agreement within the day than with other days |
| **The camera takes the near whale first,** and sides last the day | over 50% | only where dives are under 5 s apart |
| Carried over: who left 1 minute earlier is up and rested 1 minute earlier | over 50% | mostly where the last gap was long |

**No rival we know makes TURNS by accident,** so that answer would be the cleanest. SAME would be the hardest to read. The camera has to turn from one tail to the next, and a tail is up for only a few seconds. So the photographer can reverse two dives that are 1 to 4 s apart, hardly those 5 s apart. We do not say more than "first in the photographs" unless the 47 cases with both gaps of 5 s or more agree with p ≤ .05.

Some joint dives are never photographed. If two whales swap each time and one dive is missed, they seem to keep their order. That is why the limit is 90 minutes. The made-up dives below include unseen ones.

## What the rules do on made-up orders

Real clusters, whales and seconds, the order invented, 600 rounds each (200 for the last two columns). In all worlds the order of dives under 3 s apart is a coin. [Output](simulation.txt).

| Made-up world | Mean share | TURNS | SAME | NEITHER | Undecided | 5 s and more: SAME | Lasting order found |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **No link** | 50% | **2.7%** | **1.2%** | 82% | 14% | 2% | 1% (reverse 5.5%) |
| Pairs change order in 2 of 3 dives | 37% | 59% | 0% | 20% | 21% | 0% | 2% |
| **Pairs change order in 3 of 4** | 31% | **92%** | 0% | 2% | 6% | 0% | 1% |
| **Pairs keep order in 3 of 4** | 70% | 0% | **93%** | 1% | 6% | 69% | 1% |
| A lead that lasts the day, spread 2 | 65% | 0% | 73% | 12% | 15% | 68% | 4% |
| A lasting lead, spread 1 | 56% | 0% | 19% | 59% | 22% | 20% | **76%** |
| A lasting lead, spread 1.5 | 61% | 0% | 46% | 29% | 25% | 45% | **96%** |
| Planted artefact: camera's side first under 5 s | 56% | 0% | **18%** | 60% | 22% | 3% | 3% |
| Planted artefact: camera's side first under 10 s | 72% | 0% | **99%** | 0% | 1% | **21%** | 2% |

*Spread* is the standard deviation, in log-odds, of the difference between two whales.

- False yes: 3.9% for the test, 6.5% of 200 rounds for the second.
- A weak habit, two dives of three, is found in only 59%. NEITHER does not rule it out.
- A strong artefact of the camera would pass as SAME. That is why SAME needs the 5 s row.

## Planned rows, all reported

Agreement with the last dive less agreement with other days, same pairs. Both gaps 5 s or more, and the rest. Both gaps 3 s or more. Last gap 10 s or more, and less. Only 30 to 90 minutes since the last. More than 90 minutes. Two divers only. With and without a calf. Without 5 February 2010. With Knife. With February and March 2015 at gaps up to 60 s. Code `F` only. Without each whale in turn. For the second test: all joint dives of the main set, and with Knife. The program prints every case of the test.

**Mirror in time.** The share is the same read forwards or backwards, so time order cannot serve as a check here. The comparison with other days takes its place.

## What it cannot show

That the follower dives *because* the other did, or that either knows whose turn it is. No sound is used. It speaks of joint dives of whales that were photographed at both, off one island, usually from one boat.

## Replay

    python3 -I experiments/dive-lead/dive_lead.py PHOTOS.xlsx --design
    python3 -I experiments/dive-lead/dive_lead.py PHOTOS.xlsx --simulate
    python3 -I experiments/dive-lead/dive_lead.py PHOTOS.xlsx --score

## Notes added after the score

24 December 2026. The text above is as it was before the score. The plan was pushed in two commits ten seconds apart, `b4921442c` and `a6bb7ed67`. @siriusfreak named these rules, which stood only in the program, in the review of [#2531](https://github.com/DenisSergeevitch/whales2human/pull/2531).

- **Rows without a whale number.** Rule 3 leaves them out. The program left out empty numbers and 0, but kept `UNID` and names like `XX005` as whales, and so took `UNID` of different days for one whale. Read to the letter there are 3,920 dives and 687 joint dives. The first test stays 49 of 83, and 37 of 63 without the days of two clocks. The second becomes 64.6% of 326, and 62.3% of 302 ([output](review.txt)). No verdict changes.
- **"Joint dives that T-2023 did not read"** are those outside a set of 502: formed with T-2023's codes and its exclusion of males, 1 to 300 s apart, pairs seen on one day only included.
- **Class** is read by its first letter when rows of class A, C and M are counted.
- **90 minutes** run from the first dive of the last joint dive to the first dive of this one.
- **The range** in the decision table is the one of rule 8, with whole days as units.
- **Days of two clocks.** Rule 5 leaves out only February and March 2015. The page tells how 3 to 11 February 2010 and 18 March 2009 were found and left out after the score.
