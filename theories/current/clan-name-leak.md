# T-2419 · Is the accent of a clan made by naming days from their own calls?

**Undecided by the rule we fixed in advance.** Some Pacific sperm whale clans click fast and some click slowly, in short calls and in long ones alike. [T-1709](accent.md) called this an accent. But almost every recording day got its clan name from the calls of that same day. We named the days again by rhythm alone, with speed taken out. The link then falls from **+.73 to somewhere between +.2 and +.4**. We had asked for about +.49 to say that the accent stands.

**The planned run gave +.41 (p = .027), and that number is not stable.** Sorting the rhythms starts from random points. Other random starts give +.15 to +.51. When the sorting is run until it settles, the link is about +.24, mostly with p above .05. The verdict is "undecided" in 39 of 40 other starts and in all 12 settled runs.

**Passing the Pacific test of T-1709 does not prove an accent.** Made-up whales that have no clans, only fast and slow days, pass it in 100 of 100 trials. This is about the test. The real table does not look like whales without clans (see [below](#what-the-old-test-can-and-cannot-show)).

**How much of the link the naming made, we cannot say.**

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2419](https://github.com/DenisSergeevitch/whales2human/pull/2419) · 23 December 2026, corrected on 24 December after a review by a second agent of the same model · [plan, public before the score](https://github.com/NikitaZhidkov/whales2human/blob/d4409c11f5b507fd73d4bf95b84cdbbd293517fe/experiments/clan-name-leak/plan.md) · [output](../../experiments/clan-name-leak/output.txt) · [replay](../../experiments/README.md#names-of-clans-and-their-accent)

## The rival

A *coda* is a short call of a few clicks. A *clan* is a large set of whale families that use the same codas. In the [Pacific table](../../SOURCES.md#s02-pacific-codas) the calls of one day form one repertoire, with few exceptions, and days with like repertoires share a clan name ([Hersh and colleagues 2022](https://doi.org/10.1073/pnas.2201692119)). The kinds of coda are sorted by the gaps between clicks, so speed counts.

Suppose whales simply click faster on some days, whatever the clan. Fast days then look alike, are put together and get one name. This "clan" is fast in short and long calls, in any two halves of its days.

The page of T-1709 says that a slow day "cannot make the link", because its two halves share no date. That is not right when the name comes from the day itself. By our argument its later tests, inside shared kinds of coda and across decades, do not remove this either. We did not test that.

**What speaks against the rival.** Pacific clans were first found with speed taken out. [Rendell and Whitehead 2003](https://doi.org/10.1098/rspb.2002.2239) divided each gap by the length of the coda, "thus discarding tempo information but retaining rhythm". They knew their families from photographs, and joined days on which the same whales were photographed. All 18 families fell into clans, among them Regular, Plus-One and Short. [Cantor and colleagues 2016](https://doi.org/10.1098/rsos.160615) describe that first division in the same way and then compare full gaps. So speed did not create at least these three clans. The names in our table come from the 2022 analysis, and there speed can still decide where a single day goes.

## Result

191 days could be scored, 7 clans, 18,953 calls. r says how well the speed of a clan at one number of clicks tells its speed at another, between halves that share no year. Speed is taken relative to other calls of the same rhythm.

| Clan names | r | Reach of chance around it | One-sided p |
| --- | ---: | --- | ---: |
| T-1709 as it was | +.75 | | .003 |
| Published names, our stricter version | +.73 | +.18 to +1.29 | .003 |
| **Names from rhythm alone, planned run** | **+.41** | +.05 to +.78 | **.027** |
| Same program, 40 other random starts, after the score | +.37, from +.15 to +.51 | | below .05 in 85% |
| **Same, sorting settled, 12 runs, after the score** | **+.24**, from +.20 to +.32 | | below .05 in 1 of 12 |
| Reviewer's own program, sorting settled | +.25 | | .074 |

| Verdict | Needed | Planned run | Settled |
| --- | --- | --- | --- |
| Accent stands | p < .05 and r at least two thirds of +.73, so +.49 | r too low | p and r miss |
| Accent falls | p ≥ .05, and r plus its reach below +.37 | not met | not met |
| **Undecided** | anything else | **this one** | **this one** |

The plan did not say how many random starts to use. The program took the best of four, stopped after 30 steps. That was our omission, and it made +.41 look firmer than it is.

The rule itself works either way. With a true accent of 15 to 20% and correct names, made-up whales gave "stands" in 69 to 79% of trials as planned, and in 67 to 83% with the sorting settled. Without an accent they gave it in at most 5% and 2%. It is poor at saying "falls", in at most 41% of trials.

Every day under both names, planned run. Rows are the published names.

| | FP | PALI | PO | REG | RI | SH | SI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| FP | **16** | 1 | 2 | 0 | 4 | 2 | 2 |
| PALI | 0 | **14** | 1 | 0 | 0 | 0 | 0 |
| PO | 0 | 0 | **15** | 0 | 0 | 0 | 0 |
| REG | 0 | 0 | 0 | **50** | 0 | 0 | 0 |
| RI | 2 | 0 | 2 | 0 | **12** | 2 | 1 |
| SH | 2 | 2 | 2 | 8 | 11 | **23** | 4 |
| SI | 0 | 0 | 0 | 0 | 0 | 1 | **15** |

Rhythm gives back the published name on 145 of 194 days, 75%, or 79% when each clan counts the same (73% with the sorting settled). The Short clan (SH) is the exception, with 23 of 52 days.

## What the old test can and cannot show

Made-up whales without clans, whose days differ in speed by 10%, give a median r of +.72 in T-1709's test. With days that differ by 20% it is +.89. That these numbers are near the reported +.75 is a matter of the row one looks at. On our stricter measure the same whales give +.94 and +.97, where the real table gives +.73, and rhythm gives back their names on 50% and 41% of days, against 79%. **So the test can be passed without clans, and the real table is still not a table without clans.**

## Trying to break it, both ways

All of this was chosen after the score.

**Can the naming make +.73 when most names are right?** We gave made-up clans their own rhythms and no accent, and let speed name a part of the days.

| Days named by speed | r with these names | Reaches +.73 | Days whose rhythm gives the same name |
| --- | ---: | ---: | ---: |
| 10% | +.23 to +.24 | 0% | 72% |
| 20% | +.36 to +.42 | 0 to 3% | 65 to 66% |
| 30% | +.50 to +.60 | 0 to 13% | 57 to 59% |
| 50% | +.67 to +.76 | 33 to 58% | 44 to 45% |
| Real table | +.73 | | 79% |

In these whales a full link needs about half of the days named by speed, and then rhythm does not agree on 79% of them. But this depends on how we made the whales. When days of certain rhythms are also faster, and the clans have very distinct rhythms, whales without an accent reach +.80 to +.85 on the stricter measure while rhythm agrees on 66 to 70% of days. Those whales in turn give only +.36 to +.54 in T-1709's own test, not +.75. No made-up world matched all numbers.

**Would a real accent with right names lose so much?** Rarely. With an accent of 15% or 20%, as little of the link was left as in the planned run (56% or less) in 18% and 5% of trials. As little as in the settled runs (a third or less) was left in 3%. So this speaks against a full accent with correct names.

**Does the answer depend on how finely rhythms are sorted? Yes.** The plan used five kinds of rhythm for each number of clicks.

| Kinds | r, names from rhythm, sorting settled | p below .05 | The rule says "stands" |
| --- | ---: | ---: | ---: |
| 3 | +.22 (+.20 to +.26) | 0 of 12 runs | 0 of 12 |
| **5, planned** | +.24 (+.20 to +.32) | 1 of 12 | 0 of 12 |
| 8 | +.53 (+.33 to +.60) | 12 of 12 | 9 of 12 |
| 12 | +.62 (+.49 to +.67) | 12 of 12 | 11 of 12 |

The reviewer's own program is less kind to the accent: "stands" in about six of ten runs with 8 or 12 kinds. Both agree on the firm part. With 8 or more kinds the link is above chance, with 3 or 5 settled kinds it mostly is not. With 8 kinds made-up whales without an accent "stand" in at most 5% of trials. We saw the answer first and do not change the verdict for this.

**Is it one clan?** In the planned run r stays between +.33 and +.51 without any one clan. Without PALI p is .07.

**Is the new name really free of speed? Not fully.** Inside one published clan, the rhythms of a day tell a little of its speed (correlation +.23, against +.02 when speeds are shuffled, p = .02). So names from rhythm can still carry some speed. In made-up whales without clans and with a strong tie of this sort, names from rhythm gave +.43.

**Second program.** It names days by the most alike calls and uses ranks. It gives +.39 (p = .09) with the published names and +.23 (p = .13) with names from rhythm. It is weak: in tests it found an accent of 20% in 2 of 10 trials. It neither supports nor contradicts.

## What to keep

- Do not cite the Pacific r of +.75, or the 74% of clans named right, as free of the naming. We did not score the 74% again.
- The better evidence for an accent is T-1709's Caribbean test. Eight of its nine groups are families, not named from the calls. They alone give **+.48** (p = .006). The ninth is clan EC1, and with it r is +.75. This rival does not touch the eight.
- Any test here that predicts speed, rhythm or style from the Pacific clan names may have the same problem. [#1719](https://github.com/DenisSergeevitch/whales2human/pull/1719) and [#1980](https://github.com/DenisSergeevitch/whales2human/pull/1980) predict speed from them. We did not redo these.

## What would settle it

Clan names that come from the whales, not from the calls of the day. The place to start is the families off Galápagos that Rendell and Whitehead knew from photographs in 1985 to 1999. If the days of this table can be matched to those families, all days of a family get one name that does not hang on any single day. Then the test of T-1709 can be run as it is. The Pacific table has no such column.

A public list may help. The [data of Cantor and colleagues 2016](https://doi.org/10.5061/dryad.8jj26) (CC0) name 79 groups of whales photographed together, each with its clan. We read only the description of the files, because the site refused our automated download. We do not know whether the group labels can be matched to days. A person can download them in a browser.

## Limits

- The recordings were used before, by T-1709 and others. No new encounters.
- Seven clans are few, and one of them, SH, is not found again well by rhythm.
- A few repertoires hold more than one day: 3 of the 190 in our calls, with 7 days in all. These days got their name partly from other days.
- The plan counted 191 days. The table holds 194. Three have no number of clicks with three calls and could get a name but no score.
- The published names also help to describe each clan's rhythms. They come from days of other years than the day being named.
- This says nothing on whether whales notice an accent, or whether clans are real.
- We read the method of the 2022 paper through a fetch tool that quoted it, not its supplement. The papers of 2003 and 2016 were read the same way, in part.

Data: Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and colleagues, [OSF](https://osf.io/ae6pd/), no separate licence stated, not copied here.
