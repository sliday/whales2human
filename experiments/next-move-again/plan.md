# Plan: does a coda again forecast that a whale stays, on ten other tags?

Written on 2026-12-22 before the depth files of these tags were downloaded. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** [T-1577](https://github.com/DenisSergeevitch/whales2human/pull/1577) found that a coda in the last minute forecasts that a whale does not yet leave the surface (p = .023, 0 of 60 departures). It was one of three planned tests, on reused dates, just inside its limit. It needs whales that did not suggest it.

**Data.** S06 depth (Jacobs et al., CC BY 4.0) and the S19A coda table (link only) for 106a, 106b, 114b, 085a, 097a, 100a, 100b, 103a, 115b and 134a: eight dates in 2014 to 2016. Hashes in `inputs.sha256`. Each tag stands alone. No companion and no shared clock is needed.

**Forecast.** The whale's own forecast of T-1577, fitted on the Gulf of California, plus how long its tag was below 2 m and 5 m in the last one and five minutes. Every ten seconds of a rest between two dives below 200 m. All weights are frozen in `frozen.json` from the twelve old tags with codas, using only the codas on the whale's own tag. Only the general level of the hazard is refitted, on the other dates.

**The test that decides.** Bits per departure that "a listed coda in the last minute" (frozen at x0.18) adds. Chance: the codas of a date slide by 5 to 40 minutes against the depth record, 1,999 times. **"Repeated" if the gain is above zero and one-sided p ≤ .05. Otherwise "not repeated".**

**Reported without a decision.** Another whale's coda in the last minute while the wearer had no coda for five minutes (frozen at x0.45). This is the listener's question, and these tags cannot answer it: see power.

**Power** (`power.py`, the old tags as stand-ins, codas in place, departures redrawn).

| Chance to leave after a coda | x1 | x0.45 | x0.18 | x0.1 |
| --- | ---: | ---: | ---: | ---: |
| Any coda | 5% | 24% | 54% | 67% |
| Another whale's, the wearer silent | 1% | 5% | 5% | 6% |

So a miss would weaken T-1577 only a little, and a yes would be worth more than a no. The new tags may hold more or fewer rests than the old ones. We do not know yet.

**Also planned.** Without any one date. Windows of 30 s, two and five minutes. Without the posture terms. The wearer's own codas and other whales' codas apart. The plain count of departures within a minute and two minutes of a coda against the number the forecast expects. A recount with separate code. False alarms with the new codas in place.

**Seen before writing this.** On seven of these tags, with departures estimated from clicks, codas fell only before leaving in 1 of 22 dives and only after it in 7 (T-1442), and "before" was no rarer than luck. #94 and T01 found a fast coda in the minute before 1 of 87 departures on 12 tags, some of them these. **So a yes is likely, and this is no blind test.** How the depth of these whales goes with their codas in a rest we have not looked at.

**Limits known now.** All dates are in the project's register as development or spent. The table lists what the annotators found, and a tag at the surface hears little. A yes would show that calling and staying go together. It would not show that a coda keeps a whale there, nor whose coda matters.

**Amendment, after the download and before any score.** 115b holds 2.6 hours and no dive below 200 m, so the first run stopped with an error before it scored anything. `again.py` now leaves out a tag without a rest between two dives. Nine tags on seven dates remain, with 48 rests by the count of dives alone. Nothing else changed.
