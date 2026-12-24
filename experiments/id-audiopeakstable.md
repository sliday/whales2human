# The native lag lead shrinks to 0.37 points after pulse deletion

The [planned](id-audiopeakstable-plan.md) transfer test fails.
After deleting one of five pulses per clip the strongest native
lag narrowly leads profile across 2,656 screened triples. It loses
on three of five query dates and every single date and label
omission on the 109 unmixed triples. Both methods always see the
same retained windows.

| Pulse contributions removed | Screened lag | Profile | Unmixed lag | Profile |
|---|---:|---:|---:|---:|
| None |92.84%|90.67%|86.33%|99.29%|
| One per clip, all 125 combinations |89.49%|89.12%|83.58%|97.07%|
| One per clip, same ordinal |90.08%|89.00%|84.12%|96.57%|
| Query only |93.58%|89.76%|89.13%|99.14%|
| Matching reference only |89.18%|89.82%|80.09%|99.71%|
| Rival only |92.46%|90.16%|86.67%|99.14%|

**Peak sensitivity.** Across 81 clips, 35 of 405 single-pulse
deletions change the peak in samples, 28 change its bin and 12
move it over four samples. The corresponding clip counts are
20, 16 and seven. The largest displacement is 61 samples. In the
31 clips appearing in the unmixed subset, 22 of 155 deletions
change the peak, 19 change its bin and eight move it over four
samples. All full peaks and profiles reproduce #1754.

**Decision sensitivity.** With four pulses retained per clip,
7.97% of weighted lag decisions change including ties and 6.34%
strictly reverse. For profiles both rates are 4.45%. At least
one of 125 combinations changes lag credit on 479 triples
and profile credit on 430. In the unmixed subset the weighted
change rates are 9.35% and 2.89%, covering 16 and 14 triples.
Deletion variants reuse the recordings and cannot increase the
number of independent observations.

| Query date, 2005 | Screened lag | Profile | Unmixed lag | Profile |
|---|---:|---:|---:|---:|
| Feb 1 |86.24%|91.70%|100%|100%|
| Feb 2 |90.73%|67.73%|60.00%|92.40%|
| Feb 3 |94.61%|92.60%|81.33%|98.53%|
| Feb 7 |81.25%|94.94%|84.00%|100%|
| Feb 18 |94.60%|98.61%|92.57%|94.40%|

Without February 2 the screened comparison flips to 89.19%
versus 93.69%. Removing January 23, 5561 or 5727 also reverses
it. The screened panel has 43 queries and the unmixed subset 12.
The February 2 unmixed result uses just four triples. These are
catalogue comparisons. The strongest lag's physical source is
unresolved. Independent repeated recordings would be needed to
test whether the sensitivity persists under new recording paths.

## Local replay

[Code](id_audiopeakstable.py) · [Clip stability](id-audiopeakstable-clips.csv) · [Decisions and omissions](id-audiopeakstable-summary.csv)

The script checks the #2539 audiospecific table, #2144 anchors,
#1754 profiles and 362 [S07](../SOURCES.md#s07-wham-clips) WAV
digests. It verifies deletion peaks by subtracting individual curves
and the 125-combination means using Euclidean distance on unit vectors.
Credit to the Dominica Sperm Whale Project and the teams of Paradise
et al. and Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues).

```sh
python3 -IB experiments/id_audiopeakstable.py ../inputs experiments/id-audiospecific-triples.csv
```
