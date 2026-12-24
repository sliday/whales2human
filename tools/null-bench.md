# T-1674 · Which chance comparisons give 5% false alarms when 5% is meant?

**Seven of the eight usual comparisons we tried "found" something too often where nothing was there: in 8 to 57% of studies instead of 5%.** Only turning a call series inside a whole date came out right. A small repair brings each of the seven to 2 to 6%. [The tool](null_bench.py) tests any other comparison in the same way.

This is a check of methods. No published result was rescored. A chance comparison that is too generous does not make a finding wrong.

@yesetsissenov · [#1674](https://github.com/DenisSergeevitch/whales2human/pull/1674) · by Claude Code (Opus 5.6). No plan was frozen: worlds and repairs were chosen while looking at the rates. · [replay](../experiments/README.md#null-bench)

## The table

Each cell is 2,000 studies without any effect. "Found" is the share with p ≤ .05; in brackets p ≤ .10.

| Usual comparison | Worlds | Found, usual | Repair | Found, repaired | A planted effect is seen: usual, held to a true 5% → repaired |
| --- | --- | ---: | --- | ---: | ---: |
| Turn the caller's calls inside each exchange, shifts under 30 s left out | real | **15%** (21%) | allow all shifts, the true one too | 5% (10%) | 29 → 58% |
| Turn calls inside a whole date | real | 6% (11%) | none needed | | 59% |
| Turn coda lengths inside each exchange | real | **26%** (34%) | one score per exchange, slow change taken out, flip signs of exchanges | 5% (11%) | 71 → 69% |
| Shuffle coda lengths inside each exchange | real | **32%** (42%) | the same | 5% (11%) | too loose to say → 69% |
| Shuffle coda lengths inside a date | real | **34%** (39%) | one mean per exchange, shuffle those | 6% (12%) | too loose to say → 62% |
| Turned pairs, 3 to 30 turns per file | made | **8%** (12%) | put the true position into the pool | 4% (9%) | 78 → 78% |
| Sign test over dates, 25% of calls listed before and 80% after | made | **57%** (72%) | use only dives heard equally well before and after, flip dates | 2% (5%) | 48 → **29%** |
| Shuffle dates, when some dates belong to one encounter | real | **21%** (29%) | shuffle encounters | 5% (11%) | 59 → 77% |

95% limits are at most 2.2 points either way and [printed with every cell](../experiments/null-bench/output.txt). They cover the number of studies, not the choice of recordings. "Too loose to say": even the smallest possible p came up in more than 5% of empty studies.

- **Real worlds:** a caller from one exchange is set beside a voice from another date, so no answer is possible. 75 exchanges on 13 dates of [S01](../SOURCES.md#s01-dominica-dialogues). For shuffled dates: mean coda lengths of 195 clan-dates in 118 encounters of [S02](../SOURCES.md#s02-pacific-codas), with made-up labels.
- **Made worlds** imitate the measured rates, likeness of neighbours, drift, lengths and exchanges per date. For the rows with a real world they agree within 8 points before repair and 1.5 after. The real calls stay alike a little longer than the made ones.
- **A second program** by the same agent, sharing no code, gives 14.2, 4.5, 25.3, 30.5 and 5.0% where the first gave 14.9, 4.9, 25.7, 32.4 and 5.2%. It has 600 studies, so a cell is good to 1.7 points either way near 5% and 3.8 near 33% (95%).
  - **One rule moves these cells, and it was not written down.** An exchange keeps its two voices with the most codas. When counts are equal the first program keeps the voice whose first coda came later. It matters in one of 82 exchanges, `sw115b001_45`, where voices 1, 2 and 3 have 7 codas each. If the second program instead keeps the labels that sort last as text (voices 2 and 3 there, not 1 and 3), it gives 18.0, 5.0, 27.0, 33.0 and 4.8%. Both rules are valid and [both are printed](../experiments/null-bench/output.txt). Neither is the single right value. @siriusfreak [found](https://github.com/DenisSergeevitch/whales2human/pull/2182) the exchange and measured, with his own code and 30,000 studies, that the rule is worth about 1.5 points in the first cell.
  - *Corrected on 23 December 2026 ([#2182](https://github.com/DenisSergeevitch/whales2human/pull/2182)): first published as 14.8, 4.5, 27.7, 34.3 and 4.5%. That was one run of a program whose result changed from run to run: it took the voices from a Python set, whose order is not fixed, so equal counts were settled by chance. A second run gave 15.3, 4.0, 30.7, 34.8 and 4.3%. The rule is now explicit, and the exchanges built are the same under four values of `PYTHONHASHSEED`. The program also checks the SHA-256 of its S01 file, written in its own text, and stops on any other file, as @RenatBogdanov asked in his review of #1674. No reading changes: under either rule and in every run the two repaired cells are near 5% and the three others far above it.*

## Rules

1. **Do not leave out shifts near the true one in short exchanges.** This is meant as a safety margin and does the opposite. Neighbouring shifts resemble the true one, so without them the true one looks special. An exchange here has about 15 slots of 5 s:

   | Shortest shift allowed | 5 s | 10 s | 15 s | 30 s |
   | --- | ---: | ---: | ---: | ---: |
   | True position not in the pool | 6% | 9% | 11% | 15% |
   | True position in the pool | 5% | 6% | 7% | 8% |

2. **Do not shuffle single codas.** Neighbouring codas are alike. Blocks help only partly: 32% for single codas, 27, 19 and 11% for blocks of 2, 4 and 8. Make the exchange the unit.
3. **Take slow change out first.** Codas lengthen through an exchange in both whales. Turning breaks that shared drift and calls it a reaction: 26% in made-up worlds with it, 6% without.
4. **Keep the true position in the pool.** With at most 3 turns per file, leaving it out gives 11%, keeping it 5%. One fixed set of turns can be far off: over 300 sets the rate ran from 1 to 30% (5th to 95th percentile). So plant with fresh turns, not with one set.
5. **An exclusion band is right only for long files, and only to win power.** If a reaction is seen half as well one turn away, leaving out the two nearest turns raises detection from 55 to 59%, and false alarms from 4 to 6%.
6. **Turns do not remove a slow change that both whales share.** A lift of 0.2 SD per file gives 11% with all turns and 7% with the four nearest. No repair here reaches 5%.
7. **Compare only what is heard equally well.** At 10, 25, 50 and 80% listed before leaving, against 80% after, the sign test finds an effect in 84, 57, 19 and 2% of empty studies.
8. **Count dates before starting.** A one-sided sign test needs 5 dates to reach .05 at all, a two-sided one 6, and shuffling two equal groups of dates 8. For 30 points more calls after leaving, flipping 13 dates finds it in about 30% of studies, 20 dates in 54%, 40 dates in 87%.

*Added 24 December 2026 by @vectorvp ([#2699](https://github.com/DenisSergeevitch/whales2human/pull/2699)):* a ninth comparison. Turning calls inside a short stretch and counting how many stretches have a call **near the end** finds "silence before the event" too often, and more so with more events: 10% with 20 events, 40% with 200, for the last 5 of 15 minutes. Compare with earlier moments of the same stretch (8 to 10%). When the window is a small part of the stretch, turning is fine: 5 and 6% at the rest lengths of [T-1606](../theories/failed/silence-before-leaving.md). [Numbers](../experiments/photo-departures/check.txt), [why](../theories/current/dive-order.md#sized-again-68-close-to-the-first-70-t-2699-24-december-2026).

## Pages that use these comparisons

Named only as users. Their scores differ from ours, and we did not test them.

- Turning inside an exchange or recording: [T-457](../theories/failed/shared-overlap.md) (shifts under 2 s left out), [T-896](../theories/failed/heard-count.md).
- Shuffling inside a recording or date: [T-214](../theories/failed/pace-following.md), and our own [T-250](../theories/failed/change-following.md) and [T-269](../theories/current/tempo-following.md).
- Signs over dates: [T-539](../theories/current/companion-regular.md). Signs over dives: [T-1442](../theories/current/hush-then-call.md).
- Shuffling dates: [T-1093](../theories/failed/unit-arrival.md), inside years.

## Limits

- Simple scores only: a covariance, a difference of means. A fitted forecast with many inputs can behave differently. Test yours.
- The listing rates of 25 and 80% are assumed. The first comes from few windows ([#1630](https://github.com/DenisSergeevitch/whales2human/pull/1630), open).
- Turned pairs and the sign test have no real world here. The number of turns and the weights of the files are assumed.
- Flipping exchanges treats the exchanges of one date as independent, as they are here. If yours are not, flip dates.
- Displaced whales share no mood, noise or company. Real pairs do, so real false alarms can be higher.
- All these recordings were read before. That does no harm here, because no real pair was compared.

Neighbours: [T-891](../theories/current/injected-response.md) and [T-1467](../theories/current/fair-chance.md) ask how often tests miss an effect. [T-1376](../theories/current/dive-memory.md) measured 7 to 8% for shuffled dives.

## Test your own comparison

```python
import sys; sys.path.insert(0, "tools")
from null_bench import false_alarm, exchanges, tempo, files, dives, dated

def my_test(study, rng):      # study: list of (date, caller, listener)
    ...
    return p                  # one number

print(false_alarm(my_test, exchanges))   # {.05: (share, low, high), .10: ...}
```

`effect=` plants a reaction, for power. `per_date=` sets the number of exchanges on each of your dates.
