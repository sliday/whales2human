# T-1479 · Do whales greet and say goodbye with calls of their own?

**Not shown.** The first and the last three calls of a day were neither more typical of the clan nor rarer than the calls between, beyond the limits we had set. The last calls look rarer or not depending on how finely calls of more than 10 clicks are divided into types, and not by ranks under either division. In the Pacific **the last six calls of a day repeat the same type more often.** That did not repeat in the Mediterranean and stays a lead.

2026-12-22 · exploratory · @boris-timofeenko · [#1479](https://github.com/DenisSergeevitch/whales2human/pull/1479) · [Plan](../../experiments/greeting/plan.md) frozen in [842e3a7](https://github.com/boris-timofeenko/whales2human/commit/842e3a78c63ddf5ee10425cd0e87da0c20b97b06) before any type was compared with its place · [Output](../../experiments/greeting/results/)

## Result

People and dolphins use signals of their own when they meet. We compared the ends of each day with its middle. **Typicality** is how common a call's type is in its clan on other days. **Repeats** is the share of calls that have the type of the call before. The comparison turns the order of each day to a random start, which keeps runs of one type together.

| Question | Pacific, 196 days, limit p < .0125 | Pacific, typed calls only, 194 days | Mediterranean, 65 days, all calls typed |
| --- | --- | --- | --- |
| G1. Typicality of the first 3 calls | −.08 (−.21 to +.06), p = .24 | −.06, p = .41 | −.01, p = .95 |
| G2. Typicality of the last 3 calls | **−.17 (−.30 to −.03), p = .011** | −.14 (−.27 to −.00), p = .045 | −.21, one-sided p = .034 |
| G3. Repeats among the first 6 | +1 point, p = .49 | +2 points, p = .21 | +4 points, p = .30 |
| G4. Repeats among the last 6 | **+6.6 points (+2.8 to +10.2), p = .0004** | +7.3 points, p = .0006 | +2.4 points (−4.4 to +9.2), one-sided p = .25 |

The plan asked for a pass in the Pacific and the same sign with one-sided p < .05 in the Mediterranean. G2 passed both by the letter when all calls without a type counted as one type. That hung on 808 Pacific calls, which the plan did not mention, so we first called it open. A second program with ranks and the first and last five calls finds no difference in typicality (Pacific p from .23 to .59, Mediterranean .35 and .07). Untyped calls are not crowded at the end: they are 2.9% of the last three calls and 4.7% of the calls between.

## The last calls settled

Added after the merge in [#1664](https://github.com/DenisSergeevitch/whales2human/pull/1664). A [second plan](../../experiments/greeting/plan-2.md), frozen in [1338e99](https://github.com/boris-timofeenko/whales2human/commit/1338e99e4f9da5e20828595527998fda8e10ee17), looks at what the calls without a type are. All 808 have 2 clicks or more than 10. The catalogue names calls of 3 to 10 clicks only. Each now has its number of clicks as its type.

| G2 in the Pacific, 196 days | Last three calls | p, limit .0125 |
| --- | --- | ---: |
| All calls without a type as one type, first treatment | −.17 (−.30 to −.03) | .011 |
| **Number of clicks as type, second plan** | **−.13 (−.26 to +.01)** | **.069** |
| The same, by ranks inside the day | −.01 (−.04 to +.02) | .38 |

Both had to pass and neither did.

**What makes the difference.** We first wrote that the earlier figure came from counting a call of 2 clicks and one of 20 as the same type. That is wrong, as @DenisSergeevitch [found](https://github.com/DenisSergeevitch/whales2human/pull/1664). With two types, 2 clicks and more than 10, the last three calls still give −.17 (−.30 to −.04), p = .011. The figure weakens only when the 672 long calls are split into many rare types. So the result with logarithms depends on how finely long calls are divided, and nothing in the data says how fine is right. The test by ranks fails either way: p = .16 with two types and .38 with one for each number of clicks ([two types](../../experiments/greeting/results/real-two.txt), [by ranks](../../experiments/greeting/results/real-two-ranks.txt)). **Rarer last calls are not shown,** and these data have nothing more to say on it.

## A correction made after scoring

The first version had 164 Pacific days and p = .036 for G2, and said "not shown". It had lost 3,077 calls on 33 days, because their numbers start with letters, such as `TON0001`, and the program read only plain numbers. Two readers found this ([review](https://github.com/DenisSergeevitch/whales2human/pull/1479)). Each of those days has one prefix and a running number, so the order the plan asked for exists. The plan is unchanged and the [first output](../../experiments/greeting/results/first/) is kept. The planted sets had an error as well: a planted type that is rare on other days gave no score. That is fixed.

## The repeats at the end, looked at afterwards

| Pacific | Extra repeats | p |
| --- | ---: | ---: |
| Six calls at the very end, days with 40 calls | +7.3 points | .0003 |
| The six before them | +1.8 | .39 |
| The six before those | −1.2 | .57 |
| Galápagos, 111 days | +9.6 | .0003 |
| Elsewhere, 86 days | +2.8 | .38 |
| The 33 days first left out | +0.6 | .90 |
| Before 1996, 96 days | +11.6 | .0003 |
| From 1996, 101 days | +2.0 | .46 |

The effect gathers at the end, as a real one would. The plain reasons are also at the end. When a group leaves, fewer whales may be left calling, and one whale repeats its own type. Recordists may stop during a run of one type. In older catalogues late calls may have been typed or numbered in another way. We cannot tell these apart without callers and sound.

## Do omitted types explain the G4 lead?

In [#2050](https://github.com/DenisSergeevitch/whales2human/pull/2050), an adversarial completion of the missing S02 type labels kept each possible new type within one click count. Across the same 196 dates, canonical G4 was +0.07099 with every untyped call unique. Its exact lower and upper bounds were **+0.06243 to +0.07915**. Even the assignment that most reduced G4 left a positive contrast. All-missing-as-one gives +0.06595, close to the original sampled-turn +0.066; that cross-count bucket is a reproduction check, not an admissible completion. An independent recount matched the date count, contrasts and eligible edges; exhaustive tiny partition checks agreed. This rules out these count-preserving missing labels as a full explanation of the catalogue contrast. It does not settle who repeats, why calls cluster near the archive's end, or whether whales greet or say goodbye.

The result page and replay are in [the G4 missing-type bound](../../experiments/greeting/g4-label-bound/README.md). The next decisive test remains a continuous encounter recorded from the arrival of a second group through its departure, with known callers.

**Order-screen sensitivity added 2026-12-23.** The frozen primary excludes dates whose observed descending-step count is less than half the seeded 100-permutation estimate. Replacing only that estimate with the exact random-permutation expectation retains 197 dates: `NRU2001-02-09` has 6 observed versus 12 expected descending steps, exactly at the half threshold, and equality is kept by the strict `<` exclusion rule. The unique-new-type G4 is +0.07251, with exact count-preserving bounds **+0.06400 to +0.08063**. The lower bound stays positive. This is a sensitivity only; the frozen 196-date primary remains the reported main analysis.

## What this excludes

If a quarter of the first three calls were the clan's commonest type in place of an ordinary one, G1 would find it in every Pacific set and in 66% of Mediterranean ones. A replacement by one in ten is found in 50% of Pacific sets. Greetings made of *any* types drawn as usual cannot be seen by typicality at all.

**Next decisive test.** Encounters recorded from the arrival of a second group to its departure, with callers known. Then the first call is the first call made and not the first one taped.

## Limits

A day in a catalogue starts when a boat finds whales and ends when it leaves them. That is the main weakness: a true greeting may never have been recorded. A day can hold several meetings. Nine days that look sorted by number of clicks are left out. On days whose numbers run on into the next date the last call of a day may not be the end of a meeting, as one reader noted, and Dominica 2005 to 2010 cannot be used for that reason ([#1459](https://github.com/DenisSergeevitch/whales2human/pull/1459)). Types are those of the catalogues.
