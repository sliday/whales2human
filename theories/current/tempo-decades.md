# T-1421 · Does the speed of a call creep over decades?

**Not shown, with a lead worth a fresh test.** Blue whale songs have been sinking in pitch for decades in many oceans. We asked whether sperm whales slowly change the speed of a call type. Over five series the common test missed its limit (p = .14). Two of them, one Caribbean and one Pacific, gave nearly the same figure on their own: calls about 4% *shorter* per decade. Neither is reliable alone.

2026-12-22 · exploratory · @boris-timofeenko · [#1421](https://github.com/DenisSergeevitch/whales2human/pull/1421) · [Plan](../../experiments/tempo-decades/plan.md) frozen in [7c00c24](https://github.com/boris-timofeenko/whales2human/commit/7c00c241fd8b083b1f751f5ed4e31f8af88ef4bb) before any length was compared with a year · [Output](../../experiments/tempo-decades/results/)

## Result

Each year counts once, as the mean of its dates. The comparison puts the years of a series in random order. The type of a call is judged by the *ratios* of its gaps, so its speed does not decide whether it counts.

| Series | Years | Change of length per decade (95% interval) | p | By medians, second program |
| --- | --- | --- | ---: | --- |
| Caribbean `1+1+3` | 18, 1981 to 2020 | −4.3% (−8.6 to +0.2) | .062 | −3.3%, p = .28 |
| Caribbean, five even clicks | 20, 1981 to 2020 | +2.9% (−9.6 to +17.1) | .68 | −2.3%, p = .59 |
| Balearic, four clicks | 15, 2003 to 2021 | −4.7% (−14.3 to +6.0) | .39 | −3.3%, p = .54 |
| Hellenic, four clicks | 7, 2005 to 2019 | +38% (−19 to +135) | .32 | −6.2%, p = .72 |
| Pacific, inside seven clans | 60 clan-years, 1978 to 2017 | −4.4% (−8.4 to −0.3) | .037 | −3.7%, p = .127 |

| Question | Result | |
| --- | --- | --- |
| D1. A common creep | p = .14 | Not shown |
| D2. Creep of any direction in each series | p = .065 | Not shown |
| A single series at p < .01 | None | Not shown |

In the second program all five series point to shorter calls. That was not a planned test, and the two Caribbean series share recordings.

## Why we do not call it a creep

- **The guard cannot help.** From 2005 on, in digital recordings, `1+1+3` changes by −0.9% per decade with an interval of −15.1 to +15.7 (p = .91). That includes both no creep and −4%, so the later years cannot tell them apart. The trend rests on the years before 1996 as well, and those are tapes. A tape that runs a few percent fast makes every call that much shorter.
- Years differ a lot without any order. `1+1+3` lasted .82 s on average in 2008 and 1.19 s in 2014. Different whale units were met, and each has its own speed.
- We have tested many ideas on these catalogues. A p of .04 is expected among them.

## What is excluded

If all series crept by 5% per decade, D1 would find it in 80% of shuffled sets, and by 10% in all. So a common change of 10% per decade is ruled out, and one of 5% is unlikely but possible. The even Caribbean and the Hellenic series say little alone.

**Next decisive test.** Follow known units. If the same unit makes `1+1+3` shorter in later years, units met by chance cannot be the reason. A rate of −4% per decade is the prediction to freeze. It needs about 20 years of one unit in digital recordings, or tapes with a pilot tone.

## Corrected after review

- The main program dropped calls without a place name, 537 calls of five clicks on eight dates in 2009, 2012, 2016 and 2018. They are now kept. Caribbean `1+1+3` was −4.4% (p = .056) and the even series +2.2% (p = .76) without them.
- `check.py` was changed after the real score. Its first Pacific figure was −5.0% (p = .032) on 76 clan-years and included calls without a clan. Without them, as in the plan and the main program, it is −3.7% (p = .13) on 60.

[@DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/1421) found the first point and asked for the second to be stated.

## Limits

Units and individuals change from year to year and are not controlled. Tape speed is unknown. Annotators and tools changed. In the Pacific many clans were recorded in different places in different decades. All three catalogues have served other questions here.

[Clock contrast](../../experiments/t1421-clock-contrast/README.md) ([#2391](https://github.com/DenisSergeevitch/whales2human/pull/2391)) compares two forms on the same dated Caribbean repertoires to cancel one common multiplier. The year-resampled interval leaves their relative era shift unresolved.
