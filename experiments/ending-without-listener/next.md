# Next test · Do long calls slow down more steadily than hunting buzzes?

Rules fixed on 23 December 2026, for anybody who has the recordings. It follows a [lead](../../theories/current/ending-without-listener.md#a-lead-long-calls-may-slow-down-more-steadily) seen after a score. An end is steady if each of its last four gaps is longer than the one before.

**One program marks the clicks of both in the sound.** So far people marked the calls and a program the buzzes. With the tables used here a pass could not tell the whale from the marking.

- **The program first.** It and its settings are published before any last gap is looked at. They are tuned only on recordings that are not scored.
- **Series.** Calls and buzzes are cut by the same clock, at a gap of 0.2785 s or more. All clicks of a series come from one whale. The report says how that was decided.
- **Calls:** 16 clicks or more. Each of the first eight gaps is at least 15 ms, the first two are at most 230 ms. The pace is 30 to 60 ms: the median of the first six gaps, or of the six after the larger of the first two if that one is at least 100 ms. A gap of 100 ms near the end is not required. A call heard on two recorders counts once.
- **Buzzes:** 60 clicks or more, then at least 1 s without a click of that whale. The median gap in the middle third is at most 60 ms. Slower series are another kind of clicking.
- **New recordings.** For the calls no date of S01 or S02, and not [S05](../../SOURCES.md#s05-birth-encounter), the birth encounter of 8 July 2023 by Aluma and colleagues. We counted its long calls on 24 December 2026, exploratory and not in the output here: 37 of the 42 that overlap no other call have steady ends, and 66 of 79 with the overlapping ones. The file is their supplement 1, `41598_2025_27438_MOESM1_ESM.xlsx`, SHA-256 `b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625`. A program had marked these calls, but one that picks clicks by rhythms people had marked before. For the buzzes no tag of S744C, S243C or S744A. A Dominica whale tagged later cannot be shown to be new, because the release hides names. Then the report says so.
- **Enough:** at least five dates with three such calls or more, and at least five whales with 20 such buzzes or more. Only these dates and whales enter the average.
- **Check by hand:** the last ten clicks of every scored call and of 50 buzzes drawn at random. If more than 2% of the clicks were missed or added in either, there is no result. A lost click breaks the steps.
- **Score:** the share of steady ends. One share for each date and each whale, averaged with equal weight. The 95% interval draws dates and whales anew.
- **It holds** if the lower end for the calls is at least 60% and the upper end for the buzzes is below 50%. **It fails** if the average of the buzzes reaches that of the calls. Anything else is undecided.
- **Report as well** the same shares with the end of every series at a pause of 1 s. Added on 24 December 2026 after the [review](https://github.com/DenisSergeevitch/whales2human/pull/2436#pullrequestreview-6488587218) of this work.
