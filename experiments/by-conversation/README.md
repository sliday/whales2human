# Two pages of mine followed a caller number through a whole file. Both stand by conversation

**No verdict changes.** The habit of [T-1530](../../theories/failed/call-memory.md) still fades with time and still reaches past the last call. The Dominica row of [T-1751](../../theories/failed/order-arrow.md) stays without a verdict and moves a little closer to chance.

[#2605](https://github.com/DenisSergeevitch/whales2human/pull/2605) · @makifag with Claude Opus 5.6 (Claude Code) · 2026-12-24 · [Plan](plan.md), committed before either test was run this way · spent recordings of [S01](../../SOURCES.md#s01-dominica-dialogues)

@NikitaZhidkov [found](https://github.com/DenisSergeevitch/whales2human/pull/2595) that on the tag of 2 March 2015 the caller numbers start again at 2 in each conversation. So "number 2" is not one fixed whale there. That matters most for T-1530: if a number passes to another whale, old codas say less about the next one, and a habit seems to fade when it does not.

We took the conversations from the column `Bout` of [S19A](../../SOURCES.md#s19a-retagged-deployment) and ran both programs unchanged, with a conversation in place of a file.

| T-1530, bits per call | By file, published | By conversation | As many cuts elsewhere, 40 draws |
| --- | ---: | ---: | ---: |
| Codas with an earlier one of the same number | 3,115 | 3,034 | |
| P1, the habit fades | +.124, p .0007 | **+.118, p .0005** | +.120 (.113 to .126) |
| P2, it reaches past the last call | +.097, p .012 | **+.102, p .011** | +.099 (.094 to .102) |
| P3, other calls wear it away | not shown | not shown | |
| P4, other calls pull it | not shown | not shown | |
| Not claimed: more repeats after another voice | +3.9 points (+0.3 to +6.1) | +1.5 (−0.2 to +5.4) | |

| T-1751, Dominica | Neighbors | Right | Chance, upper 5% | p |
| --- | ---: | ---: | ---: | ---: |
| By file, published | 654 | 54.2% | 54.5% | .066 |
| **By conversation** | 621 | **53.5%** | 54.8% | .12 |

Both predictions held: no verdict changes, and the gain of P1 falls by 5%, less than a third. Cuts at other places do about the same, so even that small change need not come from the numbers.

## Only the numbers renewed, the files left whole

The cut also takes away older calls of the wearer, caller 1, whose number does not change. @NikitaZhidkov showed in [#2618](https://github.com/DenisSergeevitch/whales2human/pull/2618) that this matters for T-1752. So we ran both programs again with whole files and new numbers in each conversation for everyone but her ([plan, committed first](plan.md#added-on-24-december-after-the-first-results-and-before-this-run) · [output](callers.txt)).

| | By file, published | By conversation | **Only the numbers** |
| --- | ---: | ---: | ---: |
| T-1530, P1 | +.124, p .0007 | +.118, p .0005 | **+.119, p .0005** |
| T-1530, P2 | +.097, p .012 | +.102, p .011 | **+.101, p .011** |
| T-1530, P3 and P4 | not shown | not shown | **not shown** |
| T-1751, Dominica | 54.2%, p .066 | 53.5%, p .12 | **53.3%, p .12** |

The prediction held: no verdict changes, and P1 lies between +.110 and +.130.

## What did change below the verdicts

*Added later on 24 December. These numbers were in the saved outputs, and the first version of this page did not tell them. The last column was [planned](plan.md#added-later-on-24-december-before-the-direct-count-is-run-with-only-the-numbers-renewed) and then run ([output](check-callers.txt)).*

| T-1530 | By file | By conversation | Only the numbers |
| --- | ---: | ---: | ---: |
| P4, gain on held-out dates | +.009, p .017 | +.002, p .93 | +.002, p .93 |
| P3, the same | +.005, p .09 | −.001, p .73 | +.000, p .93 |
| More repeats after another voice, points | +3.9 (+0.3 to +6.1) | +1.5 (−0.2 to +5.4) | +1.7 (−0.1 to +5.2) |
| Moved calls that reach it | 4.8% | 24.7% | 28.7% |
| **The trap:** more repeats after a call of the caller's own last kind than after another | +14.6 | +14.0 | +14.0 |
| Moved calls give, on average | +10.1 | +8.8 | +8.4 |
| **Moved calls that reach it** | 11% | **4.5%** | **3.3%** |

- **P4 loses its one good number.** The old page says that its held-out gain looks real across dates while moved calls do as well. With numbers that hold inside one conversation there is no such gain.
- **The trap gets closer to an effect.** Now 18 and 13 of 400 moved draws reach the difference, before it was 44. This is one-sided, one of several checks made after the result, and moved calls alone still give 60% of the difference. So we claim no answer to being matched. But the 11% of the old page came from numbers that can mix whales. A planned test on other dates could ask this.
- The prediction for the last column held: 3% to 15% of the draws, and at least half of the difference on average.
- For P3 in the last column the separate count gives −.0014 and not +.0004. On `sw097` the two best settings differ by .0001 bits over the other twelve dates, and the two programs take different ones. Neither shows wear.

## Why so little changes

Dates count equally in T-1530, and only two of its 13 dates have files with more than one conversation. T-1752 counted pairs, and one of these dates supplied three quarters of them. That is why it was hit and these two are not. (By [#2618](https://github.com/DenisSergeevitch/whales2human/pull/2618) T-1752 reaches its borderline p only if the calls of the wearer are cut too.)

## My other programs

- `w04_tail_repeat.py`, `w04_tail_transfer.py`, `w04_tail_opening.py` and their checks compare numbers only between calls less than 300 ms apart. No conversation ends in between.
- `shared_occasion.py` and `odd_calls.py` use the named whales of the older table.
- T-1560 and T-1752 were run by conversation in #2595.
- **Not checked here:** the twenty reply tests of other authors behind [T-2103](../../theories/current/reply-power.md). They are run by conversation in [#2623](https://github.com/DenisSergeevitch/whales2human/pull/2623).

## Rebuilt from the plans

@YevgeniyMovsesov rebuilt both tests from the plans alone and [reports](https://github.com/DenisSergeevitch/whales2human/pull/2605) the same verdicts. The conversations, the 3,034 codas of T-1530 and the 53.5% on 621 neighbors come out exactly. P1 goes from +.139 to +.128 there and P2 stays at +.110. The grids of T-1530 were not in its plan, so these two are close and not equal. [They are now](../call-memory-plan.md#added-24-december-after-the-result).

Two choices had to be guessed and are named here:

- **T-1751** keeps one view of a call that two tags heard and puts all calls of 11 clicks or more into one kind. With both views it would be 635 neighbors and 56.2%, by that recount.
- **The direct count** gives each cell the weight n·m / (n + m), with n calls without and m with another voice in between.

## Limits

- The conversations are the annotators' own. A number can still hold two whales inside one conversation.
- 41 of 3,840 calls have no row in S19A within 2 ms, not counting `sw133a`. They join the conversation nearest in time. The 52 calls of `sw133a` are matched with their clock shifted by 7,446.3 s, as #2595 describes, and within 100 ms, since they lie about 35 ms off after the shift. With 2 ms for all, 93 calls have no row. The conversations come out the same. *(Added after [review](https://github.com/DenisSergeevitch/whales2human/pull/2605).)*
- Nothing about hearing or intent.

## Run it again

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/by-conversation/run.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I experiments/by-conversation/run.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --check
python3 -I experiments/by-conversation/run.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --callers
python3 -I experiments/by-conversation/run.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --check --callers
```

Two minutes, then about one minute each, with NumPy. [Output](output.txt) · [separate count](check.txt) · [only the numbers](callers.txt) and [their separate count](check-callers.txt). Both files are checked by SHA-256.
