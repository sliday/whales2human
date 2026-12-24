# T-806 · Within-type rhythm did not reliably match returning caller codes

@SeiOkami with OpenAI Codex · 2026-12-24 · [#2455](https://github.com/DenisSergeevitch/whales2human/pull/2455) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/4695b963d580ace2d36304038bdaab5c585e5a60/experiments/paired-id-shape/plan.md)

**The prediction failed.** Across 16 date pairs, matching by gap shape favored seven same-code pairings, six crossed pairings and yielded three ties. The equal-unit score was **67.22%** versus **50%** under code exchangeability. The crossed-link score was 32.78% and the span-only score was 55.56%. Shape cleared the 65% margin, but 360 of 2,048 date permutations reached it (p = .1758, required ≤ .05). Omitting 7 February 2005 pulled it to **45.00%**, below the required 50%.

On each date both codes produced the same five-click type in a single shared recording excerpt. The two linkages use exactly the same four code-by-date panels. The method compares relative gap timing after normalizing away each coda's span. [#806](https://github.com/DenisSergeevitch/whales2human/pull/806) used an already supplied code to predict count, type or absolute span. This follow-up asks whether timing within a type can match two already recorded codes across dates.

| Unit | Type | Codas | Dates | Date pairs | Correct / crossed / tied | Score |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| F | 1+1+3 | 48 | 3 | 3 | 2 / 1 / 0 | 66.67% |
| J | 1+1+3 | 97 | 5 | 10 | 2 / 5 / 3 | 35.00% |
| U | 5R1 | 66 | 3 | 3 | 3 / 0 / 0 | 100.00% |

Every date pair has equal weight within its unit. The three units have equal weight, so U's three pairs contribute as much as J's ten. Single-unit omission scores were 67.50% without F, 83.33% without J and 50.83% without U. Single-date omissions ranged from 45.00% to 78.33%. Rounding gaps to 1 ms changed no votes. The same 7 February 2005 date was influential for a separate T-806 co-recording statistic, so it cannot supply independent corroboration of that result.

## Crossed links and ties

| Unit | First date | Second date | Shape assignment |
| --- | --- | --- | --- |
| F | 2005-01-23 | 2005-02-03 | Crossed |
| J | 2007-02-15 | 2008-05-03 | Crossed |
| J | 2007-02-15 | 2008-05-04 | Tie |
| J | 2008-05-03 | 2008-05-04 | Crossed |
| J | 2008-05-03 | 2009-01-31 | Crossed |
| J | 2008-05-03 | 2010-03-30 | Crossed |
| J | 2008-05-04 | 2009-01-31 | Crossed |
| J | 2008-05-04 | 2010-03-30 | Tie |
| J | 2009-01-31 | 2010-03-30 | Tie |

## Eligibility and replay

[S01](../../SOURCES.md#s01-dominica-dialogues) credits Sharma et al. (2024), Project CETI and the Dominica Sperm Whale Project. The article is CC BY 4.0 and the CSV terms are unspecified. [S28V](../../SOURCES.md#s28v-caribbean-repertoires) credits Vachon et al. (2022) and the Dominica field and annotation teams. The workbook is CC BY 4.0. The [plan](plan.md) lists the input hashes and filters.

The date and click screens left 2,981 S01 and 2,711 S28V vectors after excluding four and two repeat rows respectively. Of the S01 vectors, 274 had no match and 41 had ambiguous matches. Of 2,666 unique reciprocal links, 1,510 lacked the required excerpt or exact unit eligibility, 273 lacked a usable code and 55 lacked a usable type, in that order. All 828 remaining links kept their unit under the code-consistency check. The panel selection retained 211 codas on eleven dates. Both exports contribute to the same historical sample.

Run from the repository root with Python 3.11 or newer and `openpyxl` for the scorer (tested with Python 3.11.9 and openpyxl 3.1.5). The independent checker uses the standard library. Download the original files via the source ledger and substitute their paths.

```sh
python -I -X utf8 experiments/paired-id-shape/score.py /data/DominicaCodas.csv /data/rsos211737_si_002.xlsx
python -I -X utf8 experiments/paired-id-shape/check.py /data/DominicaCodas.csv /data/rsos211737_si_002.xlsx
```

Both programs returned identical JSON, including coverage, each pair's vote, omissions and the exact tail. `shape` is `121/180`, `tail` is `[360, 2048]` and `verdict` is `fail`. In `pairs`, the last three values are the shape, rounded-shape and span votes, coded as 2 for a correct link, 0 for a crossed link and 1 for a tie. Codex designed and implemented both calculations. The checker reads workbook XML and independently reconstructs matching, exact rational shape distances and date swaps.

The assignment codes come from historical annotations. Acoustic information used during assignment, persistent recording conditions and selection of well represented callers can affect the vote. Dates can share animals or encounters. For a new test, record both animals on several dates with independent source assignments and score a fixed same-type rule on those encounters.
