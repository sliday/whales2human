# T-1925 · Four speed comparisons on distinct calls fell short of the joint prediction

[#1925](https://github.com/DenisSergeevitch/whales2human/pull/1925) · [First plan commit](https://github.com/weals-theater/whales2human/blob/bdf4b60fd514b5e467a1a16c8471bfa0ab21caa1/experiments/tempo-repeats/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory · [plan](../../experiments/tempo-repeats/plan.md) · [#1882](https://github.com/DenisSergeevitch/whales2human/pull/1882) · [#1899](https://github.com/DenisSergeevitch/whales2human/pull/1899)

**The Mediterranean margin was 3.08 percentage points, below the planned five.** On 30 qualifying dates one recording had the shorter coda in all four comparisons 21.14% of the time. The two coda forms each repeated their own ranking but favored different recordings 18.06% of the time. On 19 Dominica dates those probabilities were 22.62% and 14.86%. In both regions roughly three draws in five contained a strict reversal within at least one form.

## What had to repeat

The parent studies compared median spans across forms and found agreement on 64.35% of date-balanced comparisons in the [Mediterranean](https://github.com/DenisSergeevitch/whales2human/pull/1882) and 58.90% in [Dominica](https://github.com/DenisSergeevitch/whales2human/pull/1899). A single call could supply a median. Here we require two calls per form in each of two recordings. This changes both coverage and the question. The old scores and the new unanimity rates have different denominators and reference levels.

For a given form, draw two distinct calls from recording A and two from B. Rank A against B by the span of the first draw and again by the second draw. Do the same for a second form, using eight different catalogue rows in total. Average all ordered draws. There is no assumption about which call came first in the field.

* **C** counts the same recording winning all four comparisons by having shorter spans.
* **O** counts opposite rankings that each repeat within a form.
* A tie in any comparison takes precedence. The remaining draws with a reversal in either form are also neutral. Both stay in the denominator.
* **E = C − O** measures the excess in percentage points. If directions are exchangeable for each form while its repeatability is fixed, expected C is (C + O)/2. That reference is 19.60% in the Mediterranean and 18.74% in Dominica for all forms.

For the primary estimate, average across form pairs in each recording pair, recording pairs on each calendar date across visits, then dates equally. Repeat separately for pairs with different click counts. The four outcome columns are percentages. Rounding is independent.

| Source | Forms | C | O | Any tie | Strict reversal | E in points |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [S782M](../../SOURCES.md#s782m-mediterranean-dialects) | All | 21.14 | 18.06 | 0.11 | 60.69 | +3.08 |
| S782M | Different counts | 21.49 | 20.65 | 0.19 | 57.66 | +0.84 |
| [S82R](../../SOURCES.md#s82r-recording-identifiers) | All | 22.62 | 14.86 | 1.97 | 60.55 | +7.76 |
| S82R | Different counts | 21.78 | 14.93 | 2.14 | 61.15 | +6.85 |

The plan required at least ten main dates and five different-count dates per region. Both had enough. The prediction needed C ≥ 20%, E ≥ 5 points overall and E > 0 across different click counts in **each** region. The Mediterranean missed the main E threshold. Neither region cleared the additional main randomization threshold of 0.05. A single date deletion could reverse the Mediterranean different-count result. The planned threshold was missed, but these dates cannot exclude a shared shift of five points or more.

**Added after scoring: date-resampling uncertainty.** I resampled the
date-level E values with replacement 20,000 times, giving every eligible
date equal weight. These are central 95% percentile ranges. The extra
columns show how often a panel had just one eligible recording pair.

| Source | Forms | Dates | 95% date-resampling range for E, points | One-pair dates |
| --- | --- | ---: | ---: | ---: |
| S782M | All | 30 | −7.4 to +13.4 | 15 / 30 |
| S782M | Different counts | 21 | −14.9 to +17.3 | 13 / 21 |
| S82R | All | 19 | −3.9 to +21.2 | 10 / 19 |
| S82R | Different counts | 17 | −5.1 to +20.7 | 8 / 17 |

## Variation across dates

Randomly reverse a form's two rankings together, with one fair sign per date and form shared across all its appearances that day. This keeps each form's repeatability, tie rate and pattern of reused recordings. The one-sided randomization tail compares observed E with 9,999 draws, including equality and adding one to both counts. The second tail is an exact one-sided binomial calculation for positive dates, omitting zeroes. Both rely on assumptions, including direction symmetry under the null. Adjacent dates can involve the same animals.

| Source | Forms | Positive / negative / zero dates | E after deleting one date, points | Randomization p | Date sign p |
| --- | --- | ---: | ---: | ---: | ---: |
| S782M | All | 17 / 13 / 0 | +0.57 to +5.49 | 0.2848 | 0.2923 |
| S782M | Different counts | 9 / 12 / 0 | −3.12 to +4.21 | 0.4506 | 0.8083 |
| S82R | All | 10 / 7 / 2 | +3.50 to +9.76 | 0.0767 | 0.3145 |
| S82R | Different counts | 8 / 7 / 2 | +2.00 to +9.01 | 0.0999 | 0.5000 |

On 10 August 2009 in the Mediterranean, forms 49 and 82 favored opposite files twice in 96 of 144 draws. None gave a common winner. On 1 August 2013, forms 31 and 42 gave a common winner in 76.50% of draws. In Dominica on 26 March 2010, every draw for 4R2 and 5R1 reversed the ranking in at least one form. On 28 February 2010, 1+1+3 and 1+2 gave C of 7.04% against O of 31.81%.

## Other planned weights

Each cell gives C and O in percent followed by E in points. The recording column weights every eligible pair of recordings equally. The next column weights every form pair within a recording pair equally across the entire source. The last column pools all ordered eight-call allocations, strongly favoring large cells. These allocations reuse calls many times.

| Source | Forms | Recording pairs | Form comparisons | Allocations |
| --- | --- | ---: | ---: | ---: |
| S782M | All | 21.29 / 15.24 / +6.05 | 18.38 / 15.33 / +3.05 | 13.76 / 11.47 / +2.29 |
| S782M | Different counts | 19.61 / 18.92 / +0.69 | 17.73 / 18.02 / -0.29 | 29.17 / 6.60 / +22.58 |
| S82R | All | 24.81 / 17.59 / +7.22 | 24.38 / 18.47 / +5.91 | 15.52 / 11.28 / +4.24 |
| S82R | Different counts | 24.82 / 18.59 / +6.23 | 25.01 / 19.09 / +5.92 | 14.72 / 17.99 / -3.26 |

## Coverage and interpretation

Rebuild the original cohorts from the sources separately. A form is the literal type and click count. For three through ten clicks sum the first n−1 positive gaps. Remove every copy of a repeated ordered gap vector on the same day and in the same area. All comparisons are between recordings within one visit.

* [S782M](../../SOURCES.md#s782m-mediterranean-dialects) uses location, date and grpvar for a visit, with file and codatype. Of 5,291 rows, one had an invalid interval and 38 were duplicate copies. This left 5,252 calls and 23,530 clicks on 112 dates, in 356 recording entries across 117 visits. The main test excluded 615 of 721 recording pairs and 82 dates.
* [S82R](../../SOURCES.md#s82r-recording-identifiers) uses date and Unit for a visit, REC and the last ELKI2name token. Read allcodas keys 1–4930 in 2005–2012, rounding gaps to 0.1 microseconds. Excluding 241 rejected labels and four duplicate copies left 4,685 calls and 25,018 clicks on 83 dates, in 204 recording entries across 92 visits. The main test excluded 274 of 350 recording pairs and 64 dates.

| Source | Forms | Dates | Visits | Recording entries | Recording pairs | Form comparisons | Calls | Clicks | Allocations |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S782M | All | 30 | 32 | 100 | 106 | 238 | 1,839 | 7,891 | 171,539,304,848 |
| S782M | Different counts | 21 | 22 | 54 | 38 | 104 | 1,072 | 4,837 | 3,472,254,336 |
| S82R | All | 19 | 19 | 66 | 76 | 156 | 1,830 | 9,594 | 525,411,269,664 |
| S82R | Different counts | 17 | 17 | 59 | 67 | 130 | 1,638 | 8,634 | 9,631,759,680 |

Both cohorts have been examined before, with no holdout. Parallel views including S01 and S28V were excluded. Exact duplicate removal cannot establish that rows come from separate acoustic events or identify echoes. Calls are disjoint within each draw only. Timing-based labels, recorder clocks or changes in caller composition can produce shared rankings. No caller or recipient is assigned. The next test needs calibrated recordings of localized callers, with types assigned independently of absolute tempo and separate timed bouts for the two draws.

## Calculation and replay

If a form has m calls in one recording and k in the other, the denominator is m(m−1)k(k−1). Make a matrix of A wins. With K wins, row totals r and column totals s, the number of ordered disjoint wins is K² − Σr² − Σs² + K by inclusion and exclusion. Repeat for B wins and for all untied comparisons. Combine the two forms by multiplying probabilities. If P and M denote two A wins and two B wins within a form, E is (P₁ − M₁)(P₂ − M₂). Without ties, P − M reduces to the win probability minus loss probability in a single comparison, since opposite orders of reversals cancel. E by itself cannot establish repeatability. That is why the plan also set the absolute floor for C.

Save the two pinned inputs outside the repository. Both programs check the SHA-256 values in the plan before scoring the corresponding source.

* [S782M](../../SOURCES.md#s782m-mediterranean-dialects) by Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026), with recordings from the Balearic and Hellenic survey teams. Save the [analysed codas](https://osf.io/download/hvj6k/) from [OSF W39RM](https://doi.org/10.17605/OSF.IO/W39RM) as `$D/S782M/med.csv`. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
* [S82R](../../SOURCES.md#s82r-recording-identifiers) by Diamant, Gruber, Gero and Beguš (2026), Project CETI and the Dominica Sperm Whale Project. Save [Results.xlsx at 3c0fe9dc](https://github.com/Project-CETI/Database-for-ship-noise/blob/3c0fe9dc49c08c315995ae92e4de9045e07f2b82/Results.xlsx) as `$D/S82R/Results.xlsx`. No separate license identified. No source rows redistributed.

Run from the repository root with Python 3.11 or newer, standard library only.

```sh
python3 -I experiments/tempo-repeats/run.py "$D/S82R/Results.xlsx" "$D/S782M/med.csv"
python3 -I experiments/tempo-repeats/check.py "$D/S82R/Results.xlsx" "$D/S782M/med.csv"
```

The first command prints exclusions, all dates, weights, deletion ranges and the decision `Failed`. Append `--cases` for individual comparisons. Codex planned the analysis and wrote and ran both programs. The second uses an independent workbook parser, integer ticks, a form-first traversal and explicit ordered draws on one side with partner counts by rank on the other. It checks toy examples by complete enumeration. All four panels reproduced their denominators, all four outcome probabilities under all four weights to ten decimal places, and the four randomization tails.
