# T-1747 · Does the coda "vowel" set the length of the call?

**Inconclusive.** Codas of the two "vowels" differ in length by 0.13 s over a day, as published. **Where one directly follows the other, they differ by about 0.02 s.** Inside a bout the difference is 0.05 s or 0.11 s, depending on how long a silence ends the bout. Part of the published gap may come from depth. We cannot say that length belongs to the vowel, or that it does not.

2026-12-22 · exploratory, on reused recordings of four whales · @solucas1 with Claude Code · [#1747](https://github.com/DenisSergeevitch/whales2human/pull/1747) · [Plan](../../experiments/vowel-length-plan.md) and [program](../../experiments/vowel_length.py) committed before the score (9e0fd145d) · [Output](../../experiments/vowel-length-output.txt) · [Replay](../../experiments/README.md#t-1747-vowel-length)

## The question

[Beguš et al. 2026](https://doi.org/10.1098/rspb.2025.2994) call a coda `a` if its clicks have one spectral peak and `i` if they have two. On 628 `1+1+3` codas of four tagged whales, `i` was 0.13 s shorter than `a`. They compare this with human vowels, some of which are longer by nature. They also report that `i` comes in a short and a long form, like short and long vowels in Hungarian.

Their model knows which whale called. It does not know the day, the bout or the depth. If length belongs to the vowel, two neighbouring codas with different vowels should differ by about 0.13 s. If length belongs to the stretch of calling, they should not.

We read the [preprint](https://doi.org/10.1101/2025.06.09.658556). The journal version was closed to us and may differ.

## Result

Our rerun gives the published numbers: 628 codas, −0.132 s, t = −6.84, and all eight dip values of their Table 3.

| `i` minus `a`, same whale | Difference | 95% interval | Data |
| --- | ---: | ---: | --- |
| Published model, whole days | −0.132 s | | 628 codas |
| **Inside a bout (planned test)** | **−0.050 s** | **−0.101 to +0.000** | 227 codas, 25 bouts |
| Between neighbours where the vowel changes | −0.017 s | −0.035 to +0.001 | 34 changes, 21 bouts |

The planned rule asked for p < .05 and an interval below zero. The first held (p = .003, labels rotated inside each bout). The second missed at the fourth decimal, so the verdict reads **inconclusive**. Leaving out tags instead of bouts, tried after the score, gives −0.095 to −0.006, so this verdict hangs on a detail. On made-up lengths the test found a true −0.132 s every time and −0.05 s in 92% of draws by p alone, in 84.5% by the full rule. With no difference it raised a false alarm in 4.5%, or 7.5% if tempo wanders.

The neighbour averages were planned separately for each order of the vowels (−0.009 s from `a` to `i`, −0.024 s from `i` to `a`). The joint average and its interval were added after the score, with p = .0002 for the difference from zero. In 3 of the 34 changes another coda of the same whale, of another type or without a label, lies between the two.

**The size inside a bout depends on what counts as one bout.** The authors end a bout after 10 s of silence, and we planned to use that. Only 60 s was a planned alternative. The rest was added after the score:

| Silence that ends a bout | Difference | 95% interval |
| --- | ---: | ---: |
| 8 s | −0.016 s | −0.061 to +0.029 |
| **10 s (planned)** | **−0.050 s** | **−0.101 to +0.000** |
| 12 s | −0.072 s | −0.132 to −0.012 |
| 15 s | −0.105 s | −0.183 to −0.028 |
| 30 s | −0.109 s | −0.181 to −0.036 |
| 60 s | −0.114 s | −0.188 to −0.040 |

From 15 s on, the interval includes the published size. At 12 s it just misses it. The time between two codas shows the same (after the score, no intervals):

| Time between an `a` and an `i` of one whale | Mean difference | Pairs |
| --- | ---: | ---: |
| under 10 s | −0.016 s | 75 |
| 10 to 60 s | −0.095 s | 704 |
| 1 to 10 min | −0.185 s | 2,084 |
| 10 to 60 min | −0.130 s | 9,633 |
| over 1 h | −0.166 s | 13,121 |

So the vowel can change in one step, while the full difference in length appears only between codas further apart. Bouts account for 79% of the spread in length within whales (after the score).

## Depth may explain part of it

[T-345](ship-noise-vowel-audit.md) showed that `a` is common at depth and asked for a control for continuous depth. We planned only a cut at 20 m. The published model still gives −0.130 s there (449 codas). That does not remove depth: it varies above 20 m too, and ATWOOD has 3 `a` against 121 `i` there. The independent check pointed this out. With depth as a smooth term and one level per whale (after the score):

| Codas | No depth | With log depth | And its square |
| --- | ---: | ---: | ---: |
| All depths, 628 | −0.140 s | −0.070 s (−0.142 to +0.002) | −0.038 s (−0.099 to +0.023) |
| Above 20 m, 449 | −0.120 s | −0.041 s (−0.096 to +0.014) | −0.040 s (−0.092 to +0.013) |
| 10 to 20 m only, 218 | +0.000 s (−0.068 to +0.069) | | |
| Under 10 m only, 231 | −0.110 s (−0.183 to −0.037) | −0.090 s (−0.176 to −0.004) | −0.083 s (−0.169 to +0.002) |

About half to three quarters of the gap goes away once depth enters. Under 10 m a difference remains with log depth, though with its square the interval just includes zero. Inside 60 s bouts it is −0.087 s with log depth (−0.158 to −0.016). Inside the planned 10 s bouts it falls from −0.050 to −0.021 s (−0.058 to +0.016). Depth, time and the state of the whale change together, so this does not show that depth is the cause.

## Two lengths of `i`

We asked whether codas that come in bouts of similar length could fake two lengths.

- **ATWOOD and FORK: the two lengths hold.** One length per whale, varying from bout to bout, gives such a dip in under 0.1% and in 0.2 to 1% of simulations. This supports the authors. The simulation leaves out likeness between neighbours beyond the bout, which favours a finding of two lengths. With it (after the score) p is below .001 for ATWOOD and .005 to .024 for FORK. The test is weak for FORK: it finds two planted lengths in 31 to 58% of draws.
- **TBB: cannot be judged.** Two planted lengths are found in 2% of draws. All eight short `i` come from one tag day and all seven long ones from another.
- **PINCHY:** no second length, as published.

The length rarely changes from call to call. Of 223 neighbouring pairs of `i`, 9 pair a short one with a long one (5 of 103, 2 of 70, 2 of 39, 0 of 11). Shuffled, it would be about 107. A whale stays with one length for a while. The vowel is nearly as persistent: it changes in 34 of 517 neighbouring pairs.

## What we tried against this

- **Runs of similar calls.** Labels rotated over a whole day pass |t| > 2 in 11.8% of 2,000 draws, but never reach 6.84. The link over a day is not an accident of runs.
- **One whale.** Leaving out each whale in turn gives −0.038 to −0.063 s inside a bout. Without FORK or without PINCHY it is no longer distinguishable from zero.
- **Uncertain labels.** Where the automatic class agrees, the difference inside a bout is larger, −0.077 s (−0.143 to −0.011), which passes the planned rule and allows the published size. At the change itself it stays small, −0.021 s (−0.054 to +0.013, 12 changes, after the score).
- **Codas credited to two wearers.** The project leaves these out. The planned test kept them, as the authors did. Without them it gives −0.052 s (−0.104 to +0.001, 217 codas, 23 bouts), again inconclusive, and −0.017 s at the change of vowel. The published model gives −0.122 s (t = −5.00). Our planned check missed 10 of the 29 such codas, because one table writes the month in Hebrew for one of the tags. These figures use the corrected match.
- **Days (after the score).** The slope is negative for all four whales, but not on all days. For FORK on 19 March 2015 `i` was 0.083 s longer than `a`. ATWOOD and PINCHY each have one tag day, so the paper's baseline length per whale cannot be told from a length per day.
- **Second program.** Written separately, it returns the same three estimates of the first table, the interval inside a bout and the four dips of `i`. It does not cover the checks added after the score. The independent check recomputed depth, bout limits and twice-credited codas with its own code.

## What it does not show

- **It does not show that the vowel has no effect on length.** A whale may hold a tempo and drift slowly towards a length that suits the new vowel. After the score we compared the codas on either side of a change: −0.029 s (−0.047 to −0.011, 39 changes) for the nearest two, then −0.039, −0.058 and −0.096 s for the second, third and fourth on each side (20, 11 and 5 changes, all three intervals include zero). The gap looks larger further out, but each step rests on fewer, different changes. On the same 11 changes it is −0.045, −0.053 and −0.058 s, so growth is not shown. A slow drift is not excluded.
- **It does not show which moves first.** In 11 changes with three or more codas on both sides, length moved by +0.003 s before the change (−0.016 to +0.022) and −0.016 s after it (−0.066 to +0.034). That is too few.
- It says nothing about intention or meaning, for or against.
- These are four whales of one clan, eight tags and seven dates. The vowel labels come from one team.

## What would decide it

Runs of at least five codas before and after a change of vowel, on new tags, at a steady depth. If length starts to move before the vowel, something slower drives both. If it moves only after, the vowel pulls it.

## Rules the plan left open

- A wearer's codas are the S19A rows with `Focal` = 1. Six S58B codas have no S19A row. None is a labelled `1+1+3` coda.
- Neighbours are two labelled `1+1+3` codas in a row in one bout, the second starting less than 10 s after the last click of the first. If no other coda of the same whale may lie between, 31 changes remain and the mean is −0.020 s instead of −0.017 s.

## Revisions

2026-12-22, before publication. An independent check by a second agent replayed the programs and found that a 20 m cut does not control depth. The first draft said that depth does not explain the difference. That was wrong and is withdrawn. The check also asked for the other bout limits, the codas around a change of vowel, the corrected list of twice-credited codas and the control results on this page. The new checks are in [vowel_length_after.py](../../experiments/vowel_length_after.py). The planned program and its verdict are unchanged.

2026-12-22, after review by @RenatBogdanov. The second program now verifies `S19A/retag.csv` and `S58B/codamd.csv` against the listed checksums before it reads them, and stops if a file is missing or differs. No number changed.
