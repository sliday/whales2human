# T-2436 · Does the ending rule need a listener?

[Result](../../theories/current/ending-without-listener.md) · [Plan](plan.md) · [Saved output](results/) · [Next test](next.md)

Python 3.11 or newer with NumPy. No other package. Put the inputs in one folder `$D` outside the checkout.

```sh
Z=https://raw.githubusercontent.com/nplresearch/sperm-whale-foraging-tactics/8ae26d84773c1748a65d23e0a3a6799161f6f79e/data/dswp
F=https://public-pages-files-2025.frontiersin.org/articles/417124/file
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01.csv"
curl -fLsS "https://osf.io/download/9hwmj/?version=2" -o "$D/S02.csv"
curl -fLsS "$Z/buzz_clicks.csv" -o "$D/buzz_clicks.csv"
curl -fLsS "$Z/buzz_events.csv" -o "$D/buzz_events.csv"
curl -fLsS "$F/Data_Sheet_1.ZIP/417124_supplementary-materials_datasheets_1_zip/1" -o "$D/ds1.zip"
curl -fLsS "$F/data_sheet_2.zip/417124_supplementary-materials_datasheets_2_zip/1" -o "$D/ds2.zip"
curl -fLsS "$F/data_sheet_3.zip/417124_supplementary-materials_datasheets_3_zip/1" -o "$D/ds3.zip"
curl -fLsS "https://zenodo.org/records/3981161/files/sw17_196a_data.mat?download=1" -o "$D/sw17_196a_data.mat"
(cd "$D" && shasum -a 256 -c -) < experiments/ending-without-listener/inputs.sha256

X=experiments/ending-without-listener
for what in calls planted dominica norway azores; do python3 -I $X/score.py "$D" $what; done
python3 -I $X/check.py "$D"
python3 -I $X/after.py "$D"
```

Each step takes seconds.

- `calls` repeats the counts on the W01 page: 71/74 and 52/54 against 32.67, in the Pacific 268/285 and 123/129 against 105.17. [Which recordings count](../README.md#which-recordings-count) lists the launch dates, [rule.py](rule.py) the 13 tags that belong to them.
- `planted` shows what the test can tell on made-up buzzes. They are not cut at 0.2785 s, so this does not test the cut.
- `dominica` gives the verdict *in between: it works without a listener in milliseconds, not in clicks*, `norway` gives *in between*. These are the words of the frozen program. The pass in milliseconds is mostly about the cut of the release, see the [page](../../theories/current/ending-without-listener.md). For the single Azores whale the frozen program prints a verdict that means nothing. Its numbers are in section 1 of `after.py`.
- [check.py](check.py) was written by a second agent from the text of the plan and of W01 and the list of launch tags. It covers the calls and the Dominica buzzes and reaches the same verdict.
- [after.py](after.py) was written after the score and holds everything the page marks with a star. It draws the whales anew, so the end of an interval can differ by 0.01 from the frozen output, which the page uses for the planned rows.

[score.py](score.py), [rule.py](rule.py) and [buzzes.py](buzzes.py) were frozen with the plan and have not changed.

## Counts and readings

- **Dominica.** Of 3,686 buzzes 36 have no pause given, 31 of the others are shorter than 60 clicks and 783 of the rest go on within 1 s. That leaves 2,836. 25 of them hold a gap longer than the definition allows. Without them no share moves by more than half a point.
- **Norway.** 1,145 of 4,143 fast series of 60 clicks or more qualify. One audited buzz covers the middle of the series, where the program allows 50 ms, the audited end lies within 0.3 s of the last click, and 1 s of silence follows in both tables.
- **Weights.** For the forecasts whales count equally if they have 20 of them. That can come from a single buzz, and off Norway it matters. With whales equal the 100 ms limit is right there in 66% at the ends (27 whales) and in 64% at the starts read backwards (25 whales, who have 64% at their ends as well). With every forecast counted once it is 80% and 58%. For the one whale off the Azores it is 78% at the ends and 82% at the starts. The last gap and the steady ends are averaged over whales with five buzzes or more, off Norway 22 of 27, and over dates with one call or more.
- **Counting** is not W01's comparison with similar calls of the same day. For pieces of 12 clicks or more [after.py](after.py) counts with all 115 calls and [check.py](check.py) with the 80 of that length. Only the main form moves, skill 0.03 or 0.05.
- **How often the limit of 100 ms speaks.** In 74 of the 115 calls and in 81% of the Dominica pieces that open fast. In single whales 70% to 99% of its forecasts are right.
- **Skill.** The plan does not say how to average it over whales. The frozen program takes the mean shares first: 0.34 (0.27 to 0.42) for the main form off Dominica. The second program averages the skill of each whale: 0.36 (0.28 to 0.45). The verdict is the same.
- **Other readings of the plan** move no share by more than about one point, see section 3 of [check.txt](results/check.txt).
- **Rules that stood only in the programs.** Skill is taken from the mean shares of the whales. Whale by whale it is 0.36 instead of 0.34 for the main form off Dominica and 0.37 instead of 0.33 off Norway. The opening of at most 60 ms is the plain median of the first six gaps. With W01's step for a long first gap the limit of 100 ms has 0.38 instead of 0.39 off Norway. Off Norway silence means that the audited end plus its pause comes at least 1 s after the last click, the last series of a recording is kept, double clicks are dropped, and audited buzzes without a pause given are left out. Read to the letter, the plan gives 1,141 buzzes there and not 1,145, by the count of the [review](https://github.com/DenisSergeevitch/whales2human/pull/2436#pullrequestreview-6488587218). The random cut lies in the middle third of a buzz and at least 25 clicks from its start. A whale counts there with 20 forecasts, which only 7 whales in each sea have.
- **The end at a pause of 1 s,** section 8 of [after.txt](results/after.txt). This takes all 3,619 Dominica buzzes of 60 clicks or more. The release has no clicks after the cut, so we can only give the two bounds. If none of the 783 that go on within 1 s stops within two clicks, neither the limit nor counting can be right in them: 71% against 40%, skill 0.513 (0.435 to 0.581). If each of them has one click left, the limit is right in 89%, see section 6f of [check.txt](results/check.txt). By the first bound the verdict stays in between.
- **Days and animals off Norway.** Isojunno and Miller count 28 tags as 28 individuals. The 27 tags used here fall on 22 days. With days as units the skill is 0.43 (0.30 to 0.56) for 100 ms and 0.34 (0.26 to 0.44) for the main form, the same verdict.
- **Whole Dominica buzzes from the first click on,** 154 clicks at the median: after a fast stretch of six gaps the first gap of 100 ms comes in 82%, and in 87% of these at most two clicks are left before the cut.
- **W01's own opening, no evidence.** With an opening of 30 to 60 ms the rule is right in 97%, against 29% by counting. The plan reports that row without a vote. But only 21% of the pieces open like that, and 90% of these forecasts come from pieces of 9 to 11 clicks, which cannot be wrong. Counting on the whale's own pieces of that kind gives 90%.
- **What makes a buzz.** Zaffina and colleagues take 0.2785 s from [Tønnesen and colleagues 2018](https://doi.org/10.1007/s00265-018-2570-y). We kept it for all three seas. The authors of the Azores tag use 0.154 s. That leaves 27 of its 76 buzzes, 17 of them with the last four gaps growing.
- **More clicks or a pause.** Among pairs of Dominica buzzes of one whale the one that goes on has the longer last gap in 55%. The last gap over the median of the five before it, over the fifth last, and growth in all of the last four steps give 51% to 54%. The pace before the slowdown tells more: in 66% the faster buzz goes on.
- **Long calls by date.** 43 of the 74 off Dominica come from 2 March 2015, 38 of them steady. The other four dates have 26 of 31.
