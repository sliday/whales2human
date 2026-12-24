# T-1773 · Programs behind the figures and two late checks

A paper on the beat of resting sperm whales is in draft. It draws three figures and names two checks that were made while it was written. Their programs stood nowhere. Here they are, so that every number and figure can be made again. **No result changes.** The two checks were not planned, and the paper says so.

```sh
P=experiments/sleeping-heart/paper
python3 -I $P/figures.py S06 clall.txt S19A.csv OUT     # figures 1 to 3
python3 -I $P/consistency.py S06                        # both programs side by side, rate and pulse interval, rests of one tag
python3 -I $P/rule.py S06                               # after review: which rule gives which count
python3 -I $P/masking.py S06                            # would a beat as at rest be seen in the record of a tag off the whale?
```

## How the two checks work

**One window.** 240 s of acceleration are filtered. The log of its size is smoothed below 0.8 Hz. The highest peak of the autocorrelation is the height of the beat. The chance level is the same measure on 100 copies in which pieces of 2 to 4 s of the smoothed record are put in a new order. A window has a beat if it stands above the **highest** of its 100 copies.

**`masking.py`.** Only the three tags that hold both long rests and a slow rise after release: 078a, 090b and 100b.

1. Off the whale: windows of 240 s from 120 s after the start of the rise to 240 s before its end. At rest: windows of 240 s from 60 s after the start of each rest to 60 s before its end.
2. Each window is filtered by itself, from 1 to 4.6 Hz as in the plan or from 2 to 4.5 Hz as in the independent check. That is why this edge is 4.5, where `blind.py` has 4.6.
3. Window *i* off the whale is paired with the windows *i*, *i* + 1 and *i* + 2 at rest of the same tag, starting again from the first after the last. That gives 75 pairs, which share windows and are not independent.
4. The two filtered records are added sample by sample, axis by axis, without scaling. The sum is scored as one window. "At the usual rate" means within 10% of the median rate of the long rests of that tag.

**`consistency.py`.** The windows are those of `after.py`: a grid of 240 s from the start of the record, only windows that lie wholly in a rest.

**The rests** are fixed lists in [score.py](../score.py) (`SEEN` and `HELD`, start and length in seconds). They were made by [asleep/rest.py](../../asleep/rest.py) of T-1621: depth and pitch once a second, pitch as a running median over 60 s centred on each second, steeper than 50 degrees up or down, 2 to 40 m deep. Pieces shorter than 180 s are dropped **first**, the rest are joined over gaps of up to 120 s, and those of 500 s or more are kept. A rebuild from the text by @YevgeniyMovsesov matches on four tags and starts 80 to 150 s earlier on the other four. Use the lists to repeat the counts.

**The filter** is a Butterworth band of third order from 1 to 4.6 Hz, run both ways. The smoothing of the logarithm is one of second order at 0.8 Hz, both ways.

## Why the counts differ from the earlier files

@YevgeniyMovsesov noticed in review that the windows at rest give 77 of 99 here and 84 of 99 in `after.txt`. **The rule is the cause.** `after.py` asks for more than the quantile .99 of 100 copies, which in NumPy is next to the second highest. Here it is the highest. `rule.py` draws both from the same 2,000 copies for each window ([output](results/rule.txt)):

| Windows of 240 s | Above the highest of 100 | Above the second highest | Fewer than 1 in 100 of 2,000 copies as high |
| --- | ---: | ---: | ---: |
| At rest, 99 | 78 (75 to 82) | 83 (80 to 86) | 78 |
| Of these sw15_100b, 14 | 6 (4 to 8) | 8 (6 to 10) | 6 |
| Off the whale, 89 | 3 (2 to 5) | 4 (3 to 6) | 3 |

In brackets is the range of 95% of draws of 100 copies. So "p < .01" in `after.txt` is a little generous, and 2, 3 or 4 of 89 off the whale in different files is the luck of the draw under one rule. The weak tag 100b is the most sensitive. `blind.txt` (72 of 100) starts its windows at each rest and also asks for the usual rate. `shape_off` (80 of 100) tests the shape and not the beat.

Python 3.11 or newer with NumPy, SciPy and Matplotlib. Inputs: the files `sw*prh*.mat` of [S06](../../../SOURCES.md#s06-depth-and-posture), the click table of [S429C](../../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and the names of [S19A](../../../SOURCES.md#s19a-retagged-deployment). Each program calls those of the folder above and holds no second copy of the method. Saved output and figures are in [results](results/). Figure 4 is made by [heart-turn/figure.py](../../heart-turn/figure.py).

[The page of the finding](../../../theories/current/sleeping-heart.md)
