# T-1111 · A caller's own last coda predicts its next one; the partner's adds too little to confirm

**The partner's codas did not pass.** Adding what another whale had just called saved 0.033 bits per coda, below the 0.05 we required, on 9 of 14 dates, with an interval that includes zero. The caller's own last coda carried most of what could be predicted. Frequent copying would have shown. **Copying on about one coda in twenty could be missed.**

[PR #1111](https://github.com/DenisSergeevitch/whales2human/pull/1111) · @crimeacs with Claude (Opus 5.6) · 22 December 2026 · **Exploratory**, every date was already used here · [Plan, committed before scoring](https://github.com/crimeacs/whales2human/blob/d106db5b1/experiments/coda-context-plan.md) · [Replay](../../experiments/README.md#coda-context)

## Why we asked

[WhaleLM](https://doi.org/10.1101/2024.10.31.621071) trains a neural network to predict the next coda. It reports that eight codas of shared context beat short ones, that their order matters, and that production depends on codas "produced by conspecifics" too. Its main text shows no comparison with the other whales' codas removed, and says simple n-gram counts did "nearly as well" as the network.

There is a plainer reading. Whales often repeat a coda. In the full onset-ordered shared sequence (including codas that have not yet ended), the caller's own last coda was the coda just before in only 40% of our cases (39.8%), two back in another 40% (40.3%), and further back in the rest (20.0%); among completed codas available at forecast time, the shares are 53.8 / 33.6 / 12.6% in sample A and 43.4 / 40.7 / 15.8% in sample B (recounted by @YevgeniyMovsesov). A longer shared memory helps by reaching it.

## What we compared

[S19A](../../SOURCES.md#s19a-retagged-deployment), one tag on each of 14 dates, 3,070 codas of at most ten clicks. A coda is its published type plus one of five duration bins. The forecast knows who is calling. Each date is predicted from the other thirteen, and dates count equally. Lower is better.

| What the forecast sees (2,739 codas) | Bits per coda |
| --- | ---: |
| How common each coda is | 4.212 |
| The last coda by anyone | 2.830 |
| The caller's own last coda | 2.014 |
| The caller's last eight, order ignored | 2.324 |
| The caller's last coda and its last eight | 1.868 |
| The same, plus the order of its last two | 1.866 |

| Step | Bits saved | 95% interval | Dates improved |
| --- | ---: | ---: | ---: |
| Caller's own last coda instead of anyone's | **+0.816** | +0.632 to +1.035 | 14/14 |
| Adding the caller's last eight | +0.146 | +0.023 to +0.342 | 10/14 |
| Adding second-order sequence | +0.002 | −0.004 to +0.006 | 10/14 |

On the 2,065 codas with a partner coda both before and after:

| Added to the caller's own history | Bits saved | 95% interval | Dates improved |
| --- | ---: | ---: | ---: |
| Partner's completed codas | +0.033 | −0.033 to +0.124 | 9/14 |
| Partner's **later** codas, unheard | +0.058 | −0.022 to +0.170 | 9/14 |
| Completed minus later | −0.025 | −0.052 to −0.001 | 5/14 |

The first three parts of the rule failed: size, interval and share of dates. The fourth, beating the unheard codas, failed too, but **we withdraw it as evidence** (next section). In plain counts (post hoc): when the two whales' last codas differed, the caller made its own again in 908 of 1,429 cases and the partner's in 135 (9%).

## A flaw in our plan, and what the test could have seen

We planned to treat a loss against unheard codas as a sign of shared state. The independent check showed why that fails. If whales copy each other, the partner's later codas contain echoes of the caller's, so they predict it well too. Our planned copying check replaced only the target and hid this.

So we let copies carry on into later codas (added after review, five simulations each):

| Planted copying | Partner added, mean (lowest) | Runs passing the first three parts | Partner minus unheard |
| --- | ---: | ---: | ---: |
| Every caller, 5% of codas | +0.105 (+0.077) | 2/5 | −0.018 |
| Every caller, 10% | +0.200 (+0.174) | 5/5 | −0.014 |
| Every caller, 20% | +0.330 (+0.272) | 5/5 | −0.004 |
| One role only, 5% | +0.060 (+0.048) | 1/5 | −0.034 |
| One role only, 10% | +0.097 (+0.076) | 4/5 | −0.027 |
| One role only, 20% | +0.159 (+0.116) | 5/5 | −0.005 |

These copies are added on top of whatever the recordings already hold. The unheard comparison is negative in every row, so it cannot separate copying from shared state. The other three parts reliably detect frequent copying: about one coda in ten if every caller does it (5/5 seeds) or if one role does (4/5). At 5%, our 5-seed check passed 2/5 when every caller copied and 1/5 when only one role copied (in @DenisSergeevitch's 40-seed check at review, 5% copying by every caller passed 32/40 times, whereas 5% by one role passed 9/40 times — so rare single-role copying is usually missed, while 5% all-caller copying is often detected).

## Checks

| Partner added, sample B | Bits saved | Against unheard codas |
| --- | ---: | ---: |
| Coda type alone, no duration | +0.011 (−0.014 to +0.041) | −0.006 (−0.019 to +0.006) |
| Only the tag wearer as caller, 9 dates | +0.044 (−0.021 to +0.145) | +0.008 (−0.019 to +0.042) |
| Without 2 March 2015, 48% of the codas | +0.007 (−0.050 to +0.075) | −0.042 (−0.116 to +0.008) |
| Only when the caller changed its coda, 9 dates | +0.170 (−0.012 to +0.383) | −0.059 (−0.121 to +0.000) |

**The case a critic should examine** is the last row. When the caller switches, partner codas look most useful, though the interval still includes zero. One date, sw103a, supplies the largest gain (+0.876 on its 38 changed codas; +0.555 across all 70 codas on that date). Also note that `sw078a` and `sw085a` share one wearer (FORK, IDN 5151, noted by @YevgeniyMovsesov), so the 14 dates represent at most 13 distinct wearers while the date bootstrap treats dates as independent.

Requiring a later partner coda selects targets using the future. Without that requirement (added after review) there are 2,399 targets and the gain is +0.042 bits (−0.017 to +0.132), on 10 of 14 dates. It still misses the size and interval parts, but passes the share of dates.

**Independent recount.** A separate agent wrote [its own version](../../experiments/coda_context_check.py) from the plan without seeing our code, with a different optimiser. Samples and exclusions match, and every number agrees within 0.0001 bits. The same agent reviewed the design and found the flaw above.

## What this changes in how to read WhaleLM

- **Order and long memory are not yet evidence of grammar here.** On this table, the place of the last own coda matters a lot (0.457 bits over an unordered bag). The order of its last two adds nothing we can measure. WhaleLM's shuffling also moves the last coda, so it cannot tell these apart.
- **Its 86.4% is about the tagged whale's own next dive, against 50% chance.** The main text gives no majority-class score. It says a model given only past behaviour is also better than chance and leaves the comparison to a supplement we could not open. [W02](../../discoveries/dive.md) found a coda clue to dives too, and prior movement did at least as well.
- **Its dive motif is still open.** It reports a dive after 67.35% of all-`1+1+3` exchanges and 19.61% of others. An [open replication, #474](https://github.com/DenisSergeevitch/whales2human/pull/474), counts 6 of 15 and 19 of 70. The two published percentages imply an odds ratio of 8.46, while the text prints 8.94. The counts are not given in the main text, so we cannot say which is off.

## Limits

This is not a rerun of WhaleLM: the model, the coda labels and the cleaned table differ, so the scores cannot be compared with its perplexities. We read the bioRxiv main text, not its supplement. Local roles are annotations, not verified animals, and if coda type helped annotators assign them, the caller's own history would look better than it is. A stable personal repertoire would also favour it. In 1,189 of the 2,065 sample B cases (58%) another role's coda overlaps the target. Those overlapping codas enter neither history, so this is mainly a test of completed calls, not of choruses. One date supplies 48% of sample B and shapes the weights for the rest. The second-order test uses sparse pairs and one global weight, so it can miss weak order. The result concerns coda form after own history, not when a whale calls or how it moves. **It does not show that whales ignore each other.**

It agrees with narrower tests here: [type switches](type-switch.md), [click-count order](count-order.md), [preceding sequences](sequence-heldout.md) and open [#4](https://github.com/DenisSergeevitch/whales2human/pull/4) and [#896](https://github.com/DenisSergeevitch/whales2human/pull/896). They share recordings, so they are not independent confirmation.

**What would reopen it:** new dates with callers located independently, overlapping calls included, and a control that copying cannot contaminate. Any next-coda model should report the caller's own last coda as its baseline.
