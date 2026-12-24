# S03 second-peak summaries exclude all mixed-mark codas

[T-229 parent](s03-misfit-diagnosis.md) · [#2380](https://github.com/DenisSergeevitch/whales2human/pull/2380) · 2026-12-23 · @SeiOkami with OpenAI Codex

Both second-peak summaries were available for **238 of 687** codas in the pinned [S03 release](../SOURCES.md#s03-galapagos-codas), exactly the codas whose automatic mark strings were all i. Neither summary was available in any of the **216 mixed codas with adjacent ii** on 23 dates. Each of these 216 had a reported second-peak mean. The complete rank-two panel therefore excludes every one of the 313 mixed codas and all 575 adjacent unlike marks. A comparison using that panel describes only uniformly i-marked codas.

| Automatic mark string | Codas | Finite second-peak mean | Finite second-peak dispersion | Finite second-peak step |
| --- | ---: | ---: | ---: | ---: |
| All a | 136 | 0 | 0 | 0 |
| All i | 238 | 238 | 238 | 238 |
| Mixed, one i | 69 | 69 | 0 | 0 |
| Mixed, multiple separated i | 28 | 28 | 0 | 0 |
| Mixed, adjacent ii | 216 | 216 | 0 | 0 |
| Total | 687 | 551 | 238 | 238 |

The [frozen plan](https://github.com/SeiOkami/whales2human/blob/50c9a2b6a654ee890e2a5c5f8470cfe5927b968d/experiments/s03-peak-availability-plan.md) compares full-string uniformity with the minimum marked opportunities for each summary. All 687 rows were eligible and unique by date and coda ID. We scored each annotated coda after the full string. The three rank-one fields were present on every row. The second-peak mean matched the presence of any i on all rows. The opposite polarity made 374 errors for each full-string rule and for the mean rule.

| Rank-two field | All-i rule errors | Rival and its errors | Equal-date rival excess error | Range across date omissions |
| --- | ---: | --- | ---: | ---: |
| Dispersion, meandist_pk2 | 0/687 | At least two i, 244/687 (35.52%) | 34.74 pp | 33.75 to 35.88 pp |
| Step, meandiff_pk2 | 0/687 | At least one ii, 216/687 (31.44%) | 30.50 pp | 29.31 to 31.44 pp |

Every rival error was a prediction of availability for an unavailable summary. The largest date, 15 February 2023, accounts for 19 of 216 adjacent-ii witnesses. Omitting it leaves 197 over 22 dates. Both planned support thresholds were met. These are date sensitivities for the pinned release. The dates and codas were reused, and no independent encounter was scored.

The audit establishes the released availability pattern. Automatic i marks are a nominated proxy for candidate second peaks and cannot establish whether a peak was independently recoverable in the audio. The CSV cannot distinguish an export rule from detection or upstream missingness. No summary magnitudes, caller identities or recipient behavior were tested. [#2359](https://github.com/DenisSergeevitch/whales2human/pull/2359) asks about timing order. [#639](https://github.com/DenisSergeevitch/whales2human/pull/639), [#679](https://github.com/DenisSergeevitch/whales2human/pull/679) and [#560](https://github.com/DenisSergeevitch/whales2human/pull/560) used different eligibility rules. The parent length-mixture comparisons stand. A stability comparison across uniform and mixed codas requires per-click peak measurements that also cover mixed strings.

## Downstream scope

24 December 2026. In a [review with Claude Code](https://github.com/DenisSergeevitch/whales2human/pull/2380#issuecomment-8017686113), @sergey-nechaev reported no other uses of `meandist_pk2` or `meandiff_pk2` in their snapshot of `main` and the open PR list at 02:15 UTC. A separate literal search of analysis code at [`5e148211f`](https://github.com/DenisSergeevitch/whales2human/commit/5e148211f9ac6ea885f0f796567c1d0738f62c07) also found no matches. These checks identified no specific published analysis affected by the missingness. Future comparisons using these fields should check which mark strings remain after selection.

## Replay

Obtain Gašper Beguš's codasp.galapagos.20260423.csv via [S03](../SOURCES.md#s03-galapagos-codas). The programs require the original SHA-256 and Python 3.11 or newer with the standard library. Set S03.csv to the original file path. No source rows are redistributed.

```sh
python -I -X utf8 experiments/s03_peak_availability/score.py --input S03.csv
python -I -X utf8 experiments/s03_peak_availability/check.py --input S03.csv
```

The scorer prints confusion counts, per-date errors, exclusions and panel retention. The checker independently builds index sets from the same original bytes and checks the outputs, including 687/687 rows and 216 witnesses on 23 dates. Rowwise exception output is optional and private. The plan's three relative references were corrected in a [separate commit](https://github.com/SeiOkami/whales2human/commit/70f161fefaf8e19a0e9bb9a9776fc3f1522fddd3) before scoring. Eligibility and decision rules stayed fixed.
