# T-1545 · What one bottom recorder can and cannot show about whales answering each other's clicks

@yesetsissenov with Claude Code (Opus 5.6) · parent: [T-1171](../theories/current/side-by-side.md) · 23 December 2026 · method result, development data only

**One four-channel recorder can follow two foraging whales click by click, but it does not hear A's click when B hears it.** If B answers what B hears, a push of 2.2 ms is mostly missed by the test we had planned (found in 0.20 to 0.37 of simulated data sets). A new score that searches the delay finds it in 0.72 if the whales are within 3 km, and in 0.30 if they are within 10 km. That is below the 0.80 we asked for.

**The plan is not scored, and nothing here speaks for or against a push between whales.** We did not compute a beat for two whales at the same moment in any held-out file. T-1171's lead of about 2 ms stands untested.

## What we asked

[T-1171](../theories/current/side-by-side.md) followed foraging sperm whales off Hawaii. One whale's click seemed to move another's next click by about 2.2 ms (p = 0.010). [Our plan](adeon-coupling-plan.md) was to repeat this at ADEON's bottom recorders off the south-eastern United States. Before scoring it, we tested the method on 624 development files: with whales that never met, with pushes that we planted, and with sound laid into sound. The size below is the squared push. 2.2 ms is 4.8 ms².

## What the method can and cannot do

| Question | Finding on development files | Consequence |
| --- | --- | --- |
| **Is the delay of the sound a problem?** | Yes, the largest. Made at the whale, a push keeps 15 to 22% of the size it has when planted at the recorder's times. The first plan's test then finds 2.2 ms in about 20 to 27% of data sets within 3 km, not 94%. In the later, kinder simulation [below](#the-best-score-we-found) it is 37%. | A "not found" would have excluded only pushes locked to the recorder's own timing. |
| **Do whales that never met pass?** | Too often. With A turned inside its file, p ≤ 0.05 came up in 8.0% of 4,800 worlds: 12% for 5-minute files, which have six turns, and 6% for 9-minute files. | Slides of A by 5 to 60 s, with the real moment among them, give about 5%. |
| **Does T-1171 have that fault?** | No. Its own comparison gives 5.9% and 5.5% ([#1728](https://github.com/DenisSergeevitch/whales2human/pull/1728)). | Its p of 0.010 needs no correction for this. |
| **Do whales 20 to 40 minutes apart look coupled?** | A little, +1.05 ± 0.72 ms² (+1.24 ± 0.79 without the next rule). | Not explained, and not clearly above zero. |
| **Does a loud click hide another?** | Within 8 ms, 53% of clicks are lost. At 8 to 15 ms it is 8%, beyond 2%. Turned pairs lack this loss, which makes a false +0.28 ± 0.11 ms². | Delete the weaker of two clicks within 8 ms in every comparison set. −0.05 ± 0.04 is left. It does not cause the row above. |
| **Does the sound keep a push?** | Laid into the sound and detected again, a push keeps 0.88 of its size (0.77 to 0.99; 454 files, 25 encounters). | 2.2 ms in the sound is planted as 2.06 ms in click tables. |
| **Can an echo pass as a second whale?** | Yes, if its lag drifts fast. Planted at 3 and 5 ms/s, echoes passed the first rule and were "found" in 13 and 25% of worlds. | Allow a drift of 6 ms/s: 2 and 3%. The development pair-minutes went from 11,738 to 11,633 (0.9% fewer). |
| **Whales that pause together?** | In one check they did: 23% false alarms for the first test. In a repeat they did not (0.06, 0.05). In development, silences overlap about 0.5 to 0.6 times a pair-minute more often than chance. | **Not settled**, [see below](#open). |
| **Lost and traded clicks?** | Losing 10% more clicks makes no push but cuts the power for 2.2 ms from about 0.91 to 0.40. Trading 5% of close clicks between tracks makes +1.8 ± 0.4 ms² and 28% false alarms. We saw 0.15% (10 of 6,577). | Lost clicks weaken a "not found". Trades are too rare to matter here. |
| **Pairs 8 to 15° apart?** | Wrong clicks make no push (−0.3 ± 0.7 ms²) and shrink a real one by about a quarter. On their own, such pairs show 2.2, 3 and 4 ms in 11, 44 and 69% of data sets, planted at the recorder. | Usable, but few. Under 8° the tracks mix too often. |
| **Did the recorder lean?** | One leaned by about 2.5° early in 2019 and by 10° or more in October. Of 14,680 pair-minutes, none is lost and 4 are gained when that is corrected. | No effect on the angles between whales. |
| **Can one hydrophone do it?** | No. Sorting clicks by rhythm loses a planted 2.2 ms (0.0 to +0.2 ms²) and makes a false +4.7 (1.6 to 9.6) ms². Trains at least 95% complete and pure cover 0 to 3% of whale-minutes. | Directions are needed. We tried one simple way of sorting. |

The recorded output behind the table: [adeon-coupling-dev.txt](adeon-coupling-dev.txt). It says for each part whether its program is in this repository.

## The best score we found

For each ordered pair, A's cycle is read 0 to 4 s earlier in steps of 0.2 s. Each step gets the likelihood of a 2.2 ms push against none. The steps are averaged, and from minute to minute the delay may move by one step. The comparison goes through the same search.

Share of simulated data sets of the held-out size with p ≤ 0.05 / also without any one encounter. Pushes are made at the whale and shrunk for what the sound hides:

| | never met | no push, within 3 km | 2.2 ms, within 3 km | 4 ms, within 3 km | no push, within 10 km | 2.2 ms, within 10 km | 4 ms, within 10 km |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First plan's beat, turned pairs | 0.08 / 0.02 | 0.073 / 0.022 | 0.37 / 0.17 | 0.85 / 0.66 | 0.077 / 0.022 | 0.26 / 0.11 | 0.42 / 0.22 |
| First plan's beat, slides | 0.05 / 0.01 | 0.060 / 0.010 | 0.37 / 0.15 | 0.85 / 0.65 | 0.060 / 0.009 | 0.27 / 0.11 | 0.46 / 0.23 |
| Search, turned pairs | 0.13 / 0.04 | 0.054 / 0.014 | 0.78 / 0.56 | 1.00 / 0.98 | 0.052 / 0.011 | 0.46 / 0.23 | 0.90 / 0.74 |
| **Search, slides** | **0.05 / 0.01** | **0.009 / 0.002** | **0.72 / 0.48** | **1.00 / 0.97** | **0.015 / 0.001** | **0.30 / 0.11** | **0.83 / 0.63** |
| Search with delays guessed from the angle, slides | 0.05 / 0.01 | 0.018 / 0.004 | 0.78 / 0.53 | 1.00 / 0.98 | 0.036 / 0.007 | 0.36 / 0.14 | 0.80 / 0.58 |
| Mean true delay known, slides | 0.04 / 0.01 | 0.043 / 0.007 | 0.81 / 0.60 | 1.00 / 0.98 | 0.043 / 0.008 | 0.26 / 0.10 | 0.88 / 0.73 |

- **Our bar was 0.80 at 2.2 ms.** The search does not reach it. The search with guessed delays does better only on paper: its guess comes from the same simulation that made the pushes.
- **In these layouts the test is stricter than 5%.** The 0.05 comes from whales that never met. In the layouts used for power, without a push, the search with slides gives p ≤ 0.05 in 0.009 of sets within 3 km and 0.015 within 10 km. So 0.72 and 0.30 are the power of a test stricter than 5% there. With turned pairs, at 0.054 and 0.052, the search reaches 0.78 and 0.46, also below 0.80.
- **This is not a confirmed choice.** We chose the score on half of the development encounters and read the other half once. Then we found that our program had raised the false alarms by drawing some worlds twice on one side, and corrected it. Corrected, whales that never met pass in 0.08 and 0.03 of sets on the two halves, and in 0.05 at the held-out size. So the rate is known only to a few hundredths, and nothing independent confirms it.
- **What lost:** the largest value over all delays passes in 0.70 of never-met sets. Turned pairs with the search pass in 0.13. The first plan's beat passes its never-met check with slides (0.05) but sees 2.2 ms in only 0.37.
- **We do not know the distances.** Where a surface echo gives a place (42% of pair-minutes), the median is 2.7 km and one in ten is beyond 4.8 km. Only 181 of 11,738 pair-minutes (counted with the first echo rule) have both whales within 1 km.
- **Power depends on the layout of the whales.** Between single layouts, 2.2 ms is seen in 0.32 to 0.92 of data sets within 3 km (12 layouts) and in 0.12 to 0.55 within 10 km (8 layouts).

**To reuse it:** `search(As, B, loud, mem)` in [adeon_coupling_lag.py](adeon_coupling_lag.py) is the score, `slide` with `SLIDES` the comparison, `heard` the push made at the whale, and `--gate` the table above. The head of the file defines every step. Scale, delays and slides were set on ADEON, so another site needs its own check with whales that never met.

## What this does not say

- **Not shown is not refuted.** The held-out files were not tested. In the development files, on which the test was built, the first plan's beat is −0.32 against −0.61 ± 0.67 ms² for turned pairs, p = 0.33, 11,633 pair-minutes. That proves nothing: the files were looked at more than once, and this test mostly misses a push made at the whale. The new score was never run on real pairs.
- It does not weaken or support [T-1171](../theories/current/side-by-side.md). That test used a towed array, and what the delay of the sound does there was not measured here.
- It says nothing about whether whales listen to each other's clicks, and nothing about meaning.

## The held-out files

549 files on 56 recorder-dates stay **reserved**. They are closed for click timing between whales, but they are not unseen:

- We counted whales, pair-minutes and their information in them, for the size of the test. For the first plan we also ran pairs that are minutes apart. No beat of two whales at the same moment was computed by us.
- [#1255](https://github.com/DenisSergeevitch/whales2human/pull/1255) scored 73 of them for nearly the same question. It was inconclusive by its own plan.
- [#1524](https://github.com/DenisSergeevitch/whales2human/pull/1524) searched the same files for codas.

**They may be scored later on one condition:** a score reaches 0.80 at 2.2 ms, also without any one encounter, and whales that never met give p ≤ 0.05 in about 5% of sets on data that had no part in choosing it. That needs a new public plan first. A site with more pair-minutes is the better place for the test.

## Withdrawn

Earlier versions of this plan gave figures that are wrong or too kind. Do not use them:

- **Power 0.94 (also 0.92) at 2.2 ms.** It holds only for pushes planted at the recorder's times, in click tables, for the first held-out set. For the smaller set, 0.785 and "found" 0.593 left out what the sound hides. About 0.61 to 0.68, and 0.39 to 0.50, is right, still at the recorder's times.
- **False alarms of 4 to 5%, and 1 to 2% in the first power table.** Empty places in the comparison made the test look strict. The real rate was about 8%.
- **"93 to 99% of whale-minutes survive company" and "57% survive".** One came from click tables, the other from adding a second background noise. With one, two and three other whales it is 90, 81 and 79%.
- **The first split.** 303 of its files lay in weeks next to development weeks and 177 shared an encounter with development.
- **The first power table of the new score.** Until 23 December the push at the whale was set in six rounds over the whole train. For two whales of nearly the same pace that did not settle: in 22 to 23% of 1,293 simulated trains at least one interval was more than 0.1 ms off. It now runs until it settles. The search with slides kept 0.72 and 0.30, and the first plan's beat with slides went from 0.39 to 0.37 within 3 km.

## Open

- **Whales that pause together.** An earlier side check gave 23% false alarms for the first test when both whales fell silent twice a minute. With the committed program we planted shared silences of 1 to 3 s again, 0.56 and 2 a minute. Whales that never met then pass the first test in 0.06 and 0.05 of sets, and the search with slides in 0.02 and 0.02. So the 23% did not repeat, and we do not know why. Both checks only delete clicks. Whales that also change their rhythm around a shared pause were not tested.
- **Like pace.** Whales that never met and whose intervals differ by less than 10% pass the search in 0.05 of sets. These rows rest on 20 layouts each, so they can miss a small excess.
- **Echoes under the new score.** The echo rule comes before the score, but planted echoes were run only with the first plan's beat.
- **A push from one whale only,** or a pace that swings in all whales at once, was not run with the new score.
- The first plan's beat does better in the new simulation than in the earlier one. In the new one B hears every whale, missed clicks are filled in, and only the 112 richest files are used. We did not reconcile the two.
- One site gives nearly all pairs, and a few encounters most of the information. All choices were made by one kind of agent.

## Repeat it

[Replay guide](README.md#the-2-ms-push-at-adeon), development files only. [Files, checksums and split](adeon-coupling-files.csv) · [counts by date](adeon-coupling-supply.csv) · [the unscored plan, with every rule](adeon-coupling-plan.md). Sources: [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [SADEONP](../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata).
