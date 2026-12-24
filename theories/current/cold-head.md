# T-1671 · Does the voice of a whale change with depth and after a deep dive?

**Undecided for the old question, useful for the new one.** The time between the pulses inside a click (IPI) depends on the oil in the whale's head. Clarke proposed that whales cool this oil to sink. A cold head would shorten the IPI. After a deep dive it was +0.1% (−0.9 to +1.2, p = .66) on five dates, so a shift of more than about 1% is unlikely and a smaller one cannot be seen. Depth does not move it clearly either (+0.1% per 100 m, −1.2 to +1.4).

**For this project the size of the drift matters more.** On 14 of 17 tags the wearer's IPI stays within about 2% from exchange to exchange, with every reading counted. On the other three it jumps by 5 to 12%, and on one of them that looks like a second whale under the wearer's label. Six of 13 neighbors in the list of named wearers differ by less than 2%. The IPI can tell some whales apart and not all.

2026-12-22 · exploratory · @boris-timofeenko · [#1671](https://github.com/DenisSergeevitch/whales2human/pull/1671) · [Plan](../../experiments/cold-head/plan.md) frozen in [ba4bd58](https://github.com/boris-timofeenko/whales2human/commit/ba4bd58a231cac23efb2ea346f5bf3ec2115e9eb) before any IPI was compared with depth or a dive · [Output](../../experiments/cold-head/results/)

## Why ask

Sound runs faster in the head oil under pressure and slower when it is warm ([Goold, Bennell and Jones 1996](https://doi.org/10.1016/0967-0637(96)00066-0)). So the IPI is a thermometer inside the whale. Clarke's idea of cooling ([1970](https://doi.org/10.1038/228873a0), [1978](https://doi.org/10.1017/s0025315400024395)) has been debated for decades. [Bøttcher and others (2018)](https://doi.org/10.1121/1.5047657) found a spread of about 0.2 ms inside one whale that growth, depth and angle of recording do not fully explain. We separated depth from the last dive.

## Result

The wearer's own codas on its own tag. Those that enter the comparison were made at 2 to 260 m. *After a deep dive* means deeper than 300 m less than 15 minutes before. Such codas are compared with rested ones of the same tag within 25 m of depth.

| | Change of the IPI | p, limit .025 | By tag |
| --- | --- | ---: | --- |
| Per 100 m of depth, rested codas | +0.10% (−1.23 to +1.43) | .67 | 061b −1.0, 078a +0.6, 085a −0.3, 090b +1.7, 106a −0.5 |
| After a deep dive | +0.14% (−0.92 to +1.20) | .66 | 061b +0.4, 085a −0.4, 090a +0.6, 091b −1.0, 106a +1.1 |

The plan calls a head *not cold* only if the interval lies inside ±0.5%. It does not. A second program with single clicks and vertical speed as a rival gives +0.03% and +0.42%, each with an interval of about ±1% or more. Ranks inside each tag go both ways: IPI against depth from −.63 (061b) to +.50 (091b), IPI against the minutes since the dive from −.54 to +.43. That program keeps codas credited to two wearers, `score.py` leaves them out. Before looking, a shortening of 1% was found in 84% of tries, one of 0.5% in 26%.

## How steady is the voice?

Looked at after the scores and corrected after [review](https://github.com/DenisSergeevitch/whales2human/pull/1671). Codas credited to two wearers are left out. The test above drops readings more than 5% from the median of their tag, 62 of 1,321. That cut would hide a large drift, so here every reading counts.

| Change of the IPI on one tag, all readings, 17 tags with two exchanges | Size |
| --- | ---: |
| From click to click inside a coda | 0.3% |
| From coda to coda inside an exchange, median tag | 0.8% |
| From exchange to exchange, median tag | 0.7% |
| Largest shift between two exchanges, on 14 tags | 2.2% or less |
| on sw103a, sw119a and sw106a | 4.6, 7.0 and 12.3% |
| FORK on 19, 26 and 31 March 2015 | 3.27, 3.32 and 3.30 ms, 1.5% (the last on 32 codas, 8 credited to two wearers left out) |
| JOCASTA in 2014 and 2016, LAIUS in 2015 and 2016 | +1.0% and +1.1% |

With the cut the largest shift is 2.2%, but then it can hardly be otherwise.

**sw106a seems to hold two whales under the wearer's label.** Until 30,000 s nearly all its codas read 2.81 to 2.88 ms. After that two voices take turns within minutes, and each has its own calls: nine `4R2` with a median of 2.83 ms and nine `1+1+3` with 3.24 ms. At 30,899 s it is 3.28, at 30,903 s 2.83 and at 30,908 s 3.38. One head does not change by 15% in four seconds and back. [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) showed that the wearer label follows loudness, so a close companion can get it. On sw103a some readings look like halves or two thirds. On sw119a the voice moves between 3.1 and 3.3 ms from exchange to exchange, and we cannot say why.

The 14 named wearers range from 2.83 to 3.89 ms. Put in order, 6 of 13 neighbors differ by less than 2%. TWEAK (2.91) and TBB (2.92) cannot be told apart, nor can ATWOOD and SAM (both 3.09), or SALLY (3.15) and LAIUS (3.16).

**Can the shaking of the tag settle whose call it was?** [T-71](voice-marker.md) proposed it: a whale's own click should make its tag flutter. We looked, and **at 10 to 12.5 samples a second it does not help.** Three measures of shaking during a coda tell the wearer's own codas from those of others with an AUC of 0.52 to 0.54, where 0.5 is a coin. One of 19 tags is above 0.7, and only by one measure: sw097a with 0.703, on 15 own codas and 29 others. An earlier version said none, because the program rounded before it counted. The test takes the wearer label as the truth. Where labels are wrong, as they seem to be on sw106a, that lowers the AUC too ([flutter.py](../../experiments/cold-head/flutter.py)). The 37 codas that both SALLY and TBB are credited with on 29 April 2014 stay open. Faster records of the same tags might do better. They are not public.

## What to do with it

- Do not take a change of the IPI below 2% as a change of whale, or as a sign of anything else.
- Treat a jump above 5% inside one tag as a question about the label or the reading. Leave the `1+1+3` codas of sw106a after 30,000 s out of tests that need the wearer.
- Do not correct the IPI for depth. No correction is supported by these data.
- A difference above 4% on one kind of recording speaks for two whales. These figures hold for the wearer on its own tag. For distant whales the reading itself is far less sure ([audio check](audio-ipi.md)).

## What to test next

Echolocation clicks from the same tags, from the surface to 1,000 m and back, with the way down against the way up. They cover the depths where cooling should matter most. That needs the sound.

## Limits

- Only five dates could be scored in each question, and one tag, 061b, has a third of the codas.
- The codas compared here were made above 260 m. Another 32 were made deeper, down to 456 m, and found no rested coda of like depth. A head that is cold at 800 m may be warm again there.
- The IPIs are those of the source table. 62 of 1,321 codas (4.7%), more than 5% from the median of their tag, were left out of the test. On sw106a that is 20 of 50, and 17 of its 25 after a deep dive. As shown above most of those look like another whale. If they were the wearer, the test would have missed a change of 15%.
- We could not get the figures that turn percent into degrees, so we make no statement on temperature.
- The IPI also depends on muscle and air around the oil.
