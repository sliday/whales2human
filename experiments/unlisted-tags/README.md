# The 32 sonar tags in the click table of S429C

The per-click table of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) holds 150 tags. Its authors use 118 of them. **They mark the other 32, with 3.70 of the 7.56 million clicks, as exposed to sonar, and drop them** ([supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd), "Data pre-processing"). The click table itself does not say so. @siriusfreak found that 30 of them had entered [#1926](https://github.com/DenisSergeevitch/whales2human/pull/1926). `sonar.py` reads the mark of each tag from the authors' own table: 32 of 32 say `sonar`, 118 of 118 `no_sonar`. The tags are named in [results/sonar.txt](results/sonar.txt).

Exposed means that the whale met sonar at some time while it wore the tag. The table does not say when, so parts of these records may be undisturbed. And `no_sonar` means that no exposure is known.

```sh
E=experiments/unlisted-tags
python3 -I $E/sonar.py data_4_article_clickrates_deep_dive.rda clall.txt ListOfTagsUsed.txt    # who is marked
python3 -I $E/recount.py clall.txt ListOfTagsUsed.txt --list     # tags, clicks, shared dates
python3 -I $E/recount.py clall.txt ListOfTagsUsed.txt --rest     # T-1862 with and without them, a minute
python3 -I $E/recount.py clall.txt ListOfTagsUsed.txt --weber    # T-1842 with and without them, a minute
```

`data_4_article_clickrates_deep_dive.rda` is in the `data` folder of the authors' [repository](https://github.com/TiagoAMarques/SpermWhaleCueRates/tree/f35af43d1978877a95bf832dc5c2b2725512b377), SHA-256 `b2d30b92528158d09d1d3ebc215620e479d9506803721035983750f55cc448db`. `sonar.py` reads it as plain data and runs no R code. Python 3.11 or newer with NumPy and pandas. The numbers of `recount.py` come from the unchanged programs of [T-1862](../breath-ahead/README.md) and [T-1842](../hunt-weber/README.md), and it was written after both results. The intervals of `--rest` are drawn with fewer repeats than on the page of T-1862, so the last digit differs.

| | All tags | Without the sonar tags | Sonar tags alone |
| --- | ---: | ---: | ---: |
| T-1842, slope of the error on the gap | 0.86 (0.76 to 0.96) | **0.90 (0.79 to 1.01)** | 0.71 (0.56 to 0.85) |
| T-1862, a hunt ends after 8 min, as frozen | −0.07 (−0.29 to +0.19) | **+0.11 (−0.19 to +0.53)** | −0.38 (−0.75 to −0.08) |
| T-1862, a hunt ends after 4 min | +0.17 (−0.03 to +0.43), p .006 | **+0.11 (−0.17 to +0.52), p .13** | +0.23 (−0.01 to +0.60) |

**Do not read the last column as an effect of sonar.** These whales were tagged in other seas and years than most of the rest, and nothing here compares like with like.
