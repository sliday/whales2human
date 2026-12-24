# T-1880 · Only eight May comparisons placed the longer interval second

[#1880](https://github.com/DenisSergeevitch/whales2human/pull/1880) · [First plan commit](https://github.com/weals-theater/whales2human/blob/8ac7406bede1a0c495ea12ce41466a10ffe775a8/experiments/gap-budget/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory · [plan](../../experiments/gap-budget/plan.md)

**Insufficient evidence.** Energy change after longer versus shorter gaps differed by −0.21 dB across 131 series on 20 May and +0.05 dB across 7 on 23 May, below the planned +0.75 dB. Each day lacked enough reversed orders.

[#1073](../../theories/failed/click-accent.md) compared spectral centroid to the following interval. Here we test whether a long interval allows the next pulse to regain energy. In each marked series take the most unequal pair of nonadjacent interior gaps with a ratio of at least 1.25. The goal is a larger **change** across the long gap. Comparing the ends alone ignores how the two pulses began.

### Received energy

Each pulse contributes a mean-corrected 6 ms cut. The first two medians are dB contrasts, long gap minus short gap. Each order column gives counts and the median change contrast.

| May 2018 | Rows | Usable marks / all | Series (files) | Change | End alone | Long first | Long second |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 586 | 2,912 / 3,468 | 131 (12) | −0.21 | +0.57 | 124, −0.25 | 7, +0.37 |
| 23 | 172 | 513 / 953 | 7 (3) | +0.05 | +0.26 | 6, −0.42 | 1, +0.05 |

The order control required 10 of each order per date. Long gaps came first in 130 of 138 usable series. A fixed coda position or a changing orientation could therefore account for the endpoint contrast. The change comparison was nonpositive in 77/131 and 3/7. In sw140a clip 15 the same two gap positions in rows 2 and 7 gave +0.81 and −2.24 dB.

Omitting any one contributing file left the first day's change between −0.25 and −0.13 dB. The second day's range was −0.42 to +0.05. These are repeated observations in potentially a single encounter. Received power cannot determine the sender's available energy or which sound path was marked.

## Reproduction

Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), CETI and DSWP, May recordings. Use the 27 S04 worksheet/audio pairs pinned in experiments/inputs.sha256 and experiments/may-audio.sha256. The folder terms are unclear. No source material is redistributed. Use the [S04 archive links](../../SOURCES.md#s04-may-recordings) to place the matching worksheets and FLACs together outside Git. Set S04 to that directory. Both programs verify the two project manifests. The optional `--cases` after the directory in run.py prints the individual contrasts and worksheet locators. Rows count the header and marks start at 1.

From the repository root use Python 3.14 with NumPy 2.5.5, SoundFile 0.13.1 and xlrd 2.0.2.

```sh
python3 -I experiments/gap-budget/run.py "$S04"
python3 -I experiments/gap-budget/check.py "$S04"
```

An independent comparison of variance ratios using disjoint pairs confirmed both counts and both change and endpoint medians. Codex wrote both calculations and checked them on the same inputs. This verifies arithmetic only. All recordings were already examined. No new encounter or change to translation progress.

**Next step.** Obtain series with long gaps in both positions and simultaneous calibrated receivers to separate source energy from changing orientation.
