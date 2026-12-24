# T-1443 extension · Which of two coda forms comes back?

@SeiOkami with OpenAI Codex · [#1698](https://github.com/DenisSergeevitch/whales2human/pull/1698) · [Frozen plan](plan.md) · [Implementation notes](implementation.md)

The annotated recordings supplied **zero eligible contrasts**. Of 1,019 marked wearer starts on 13 spent dates, 11 passed the anchor, boundary, cue count and cue timing gates at the planned 0.5 s margin. Nine of these pairs repeated a type. In the other two, at least one cue was outside the five preselected types from [T-1443](../../theories/failed/wearer-heard-type.md). The 1 s timing sensitivity left five repetitions and the same two out-of-vocabulary pairs. The order and repertoire forecasts therefore have no comparable loss estimates, uncertainty interval, or scored misses. The earlier one-cue result in T-1443 stands separately.

| First gate that failed | 0.5 s cue margin | 1 s cue margin |
| --- | ---: | ---: |
| Previous wearer anchor or 1–20 s pause | 124 | 124 |
| Prior mark overlaps boundary or unknown end could overlap | 358 | 358 |
| Fewer than two intervening starts | 519 | 519 |
| Cue source or timing | 7 | 11 |
| Same recognized form | 9 | 5 |
| At least one type outside the five | 2 | 2 |
| Scored | **0** | **0** |

A [review follow-up](https://github.com/DenisSergeevitch/whales2human/pull/1698#pullrequestreview-6473680299) checked the two pairs excluded by the vocabulary rule. Both were `3D` followed by `3D` at both margins. All 11 pairs at 0.5 s thus repeated a form. Including those labels would still leave no contrast. The five-form rule and the original counts above are unchanged.

A separate selector written from the archived fields, without importing the forecast implementation for the data recount, reproduced all gates through cue type and separated the two kinds of type exclusion. A fictitious recency plant verified that the scorer rewards correct order and penalizes reversal. Changing a fictitious X's form and end left the baseline features and probabilities unchanged.

Coda annotations are from Assayag, Gero, Paradise and Diamant and the DSWP, [S19A](../../SOURCES.md#s19a-retagged-deployment). Its encounter views overlap those of T-1280, T-473, T-1164, T-1443 and S01. Coverage is incomplete for an all-voices sequence and timing is from one tag per date. The outcome-free exclusions are specific to this design. The count gives no effect-size bound or conclusion about listening. The next decisive observation is repeated order reversals of the same distinct forms across continuously annotated encounters, with independently localized sources and comparable wearer histories.

## Replay

Run from the repository root with Python 3.9+ and the pinned local S19A CSV. The scorer checks the digest before reading. It prints the first-failure counts and reports no scorable groups at both margins. Optional row locators stay private. No source rows are included here.

```sh
python3 -I experiments/relative-coda-order/score.py /path/to/pinned-s19a.csv
python3 -I experiments/relative-coda-order/check.py /path/to/pinned-s19a.csv
```

The second command independently recounts both margins through the type screen. No pair reaches the duplicate checks. It then loads the scorer for the two synthetic checks above.

The plan was committed in `879a6af336c451700cdd6fa73e217cf902e3e4eb`. The code and implementation notes were committed before the first archive replay in `32c2bae444514cd37863376370e7433139829ebe`. The five labels, timing rules, and primary decision stayed frozen.
