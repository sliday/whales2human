# T-2387 · Does a whale's sound move toward the whale it has just heard?

**Not confirmed.** In recordings of 2022–23 off Dominica, a whale's next coda sounded about 11% nearer to the whale that had just called. The test was fixed beforehand and passed. It then failed twice. With a second way of telling the callers apart the shift is +1% (−6% to +14%). Off Hawaii, where direction tells them apart, it is +2% (−11% to +15%). A shift of 20% is excluded there. One of 11% is not.

2026-12-24 · @tot1342 · [#2387](https://github.com/DenisSergeevitch/whales2human/pull/2387) · Claude Code chose the question, wrote the programs and tried to break the result · [Plan](../../experiments/spectral-mirror/plan.md), [committed before scoring](https://github.com/tot1342/whales2human/commit/ed171374f) · [Output](../../experiments/spectral-mirror/output.txt) · [Replay](../../experiments/README.md#spectral-mirror)

## The question

[T-1017](../current/spectral-imitation.md), [T-168](../current/vowel-match.md) and [T-445](../current/vowel-switch.md) asked whether a whale copies the vowel, *a* or *i*, of the whale before it. Whales almost never change vowel, so there was little to see. T-1017 asked for new dates, one common recorder and callers told apart independently. Here we measure the sound itself, not its label.

Take whale B, then whale A, then B again: B1, A, B2. If both only drift, with depth, mood or the recorder, the tape looks the same played backwards, and B1 and B2 are on average equally near A. If B copies A, B2 is nearer. The share says how much of the way B went: 0 is none, 1 is all of it.

The sound is the spectrum of each click from 1.5 to 12 kHz, without its loudness and with the noise taken off. Callers are told apart by the pulse interval inside their clicks, as in [T-1056](../current/remote-shortage.md).

## Result

| Recordings | Sequences | Share of the way to A (95%) |
| --- | ---: | ---: |
| May 2018, tags, used to fix the method | 77 | +0.014 (−0.045 to +0.114) |
| **2022–23, distant recorders, scored once** | **194** | **+0.112 (+0.059 to +0.206)** |
| the same, background noise in place of the clicks | 194 | −0.017 (−0.128 to +0.037) |

The 194 sequences come from 110 pairs B1, B2 in 11 recordings. The interval resamples recordings. Flipping the order of each pair at random gave as much in 1% of trials. The frozen verdict was "moves toward the other whale".

With the true order hidden, a planted share of .2 was found in 74% of trials and .3 in 92%. With none, the interval alone gave a false alarm in 6.5% of trials, not 2.5%. That is why the rule also asks for the flips.

## What broke it

A second program, written without the code of the first, gave +0.011 (−0.092 to +0.219). So we asked what the two do differently.

**Not the sound.** With the first program's sequences, 15 of 17 other windows, bands and noise rules kept the interval above zero, and 14 also passed the flips (p < .05). A 10 ms window and the band 3 to 20 kHz did not.

**The callers.** The two estimates of the pulse interval agree within .05 ms in 72% of the codas that both trust. They differ by more than .1 ms, the limit for "another whale", in 11%.

| Sequences | n | Share (95%) |
| --- | ---: | ---: |
| First way of telling callers | 194 | +0.112 (+0.060 to +0.208) |
| Second way | 128 | +0.011 (−0.061 to +0.138) |
| In both | 22 | +0.068 (−0.039 to +0.230) |
| First way, all three codas agreed on | 25 | +0.070 (−0.025 to +0.785) |
| First way, some coda disputed | 169 | +0.123 (+0.050 to +0.219) |

Most of the evidence comes from codas whose caller is in dispute. The second estimate may simply be the worse one. We did not test that, and it would not show who called.

## What did not break it

These use the first way of telling callers. Those from the plan are marked P, the others were chosen after the score.

| Check | Share (95%) |
| --- | ---: |
| P. Without recordings 222 and 223 | +0.122 (+0.034 to +0.266) |
| P. Recordings 213 and 222 to 225 as one day | +0.112 (+0.059 to +0.200) |
| P. Any one recording left out | +0.090 to +0.129, never down to zero |
| B2 at least 2 s after A, so no echo of A in it | +0.170 (+0.063 to +0.302) |
| Recordings played backwards | −0.099 (−0.182 to −0.044) |
| Loudness taken out of the spectrum | +0.107 (+0.052 to +0.195) |
| The coda heard, 160 sequences | +0.092 (+0.055 to +0.134) |
| That voice's mean sound elsewhere, same sequences | +0.026 (−0.025 to +0.088) |

Three things speak for caution even so. B moved toward A in only 56% of sequences. Without the ten strongest of 194 the share is +0.016 (without the five strongest on either side +0.082). And the 2018 tags show nothing, though there the recorder sits on B itself, which hides much.

## Hawaii: callers by direction

Four encounters of 2017, one towed array, callers at least 1 ms (about 2°) apart. The [plan](../../experiments/spectral-mirror/plan-hawaii.md) was [published](https://github.com/tot1342/whales2human/commit/68c4ca0f5) before 24 of its 26 minutes of sound had arrived. Of 48 sequences, 22 had a clear enough signal.

| Sequences | n | Share (95%) |
| --- | ---: | ---: |
| **Score: 6 dB, .3 ms, 15 s** | **22** | **+0.019 (−0.108 to +0.145)**, p .38 |
| .5 ms, 30 s | 34 | −0.014 (−0.124 to +0.096) |
| Signal of 3 dB | 35 | +0.029 (−0.070 to +0.129) |
| Signal of 10 dB | 9 | +0.106 (−0.078 to +0.291) |
| Measured again with separate code | 27 | −0.073, spread 0.089, p .72 |

The frozen verdict is "a shift of .2 excluded". With the order hidden, a planted share of .2 was found in 80% of trials and .3 in 95%, but .1 in only 27%. So Hawaii speaks against a clear shift and is silent about a small one. These are also other clans in another ocean.

The background noise gave +0.195 (−0.015 to +0.405) in the score, larger than the clicks did. It does not help the claim, and with 22 sequences we make nothing of it. The planned look at 19 July, groups kilometres apart, was not made: only 1 of its 18 minutes had been downloaded.

## What it would mean

Nothing yet about a listener. Had it held, a whale's next coda would carry something of the coda it heard. Even then it need not have been a change of voice: a whale turning toward the caller also sounds different at a distant recorder.

Before this test we had looked at rhythm on the 2014–16 tags in several other ways and found no reply there. Those looks are not part of this claim, but they are part of the search that led here.

## What to keep

- **The mirror.** B1, A, B2 played backwards is a control that shared drift cannot pass. It finds a share of .2 with some 20 to 200 sequences.
- **The warning.** A result with p .01, stable without any one recording, vanished when the callers were told apart another way. Work that takes callers from pulse intervals should repeat its score with a second estimate.
- **What would reopen it.** Tags on both whales of an exchange, or an array, with at least 100 clear sequences. That is a guess from the spread here, for a share of .1.

**Sources.** Project CETI, the Dominica Sperm Whale Project and the University of Haifa team ([S62R](../../SOURCES.md#s62r-remote-codas)), Gubnitsky, Mevorach, Gero, Gruber and Diamant ([S04](../../SOURCES.md#s04-may-recordings)), NOAA PIFSC ([S08](../../SOURCES.md#s08-hawaiian-array)). Hawaiian calls and directions are from [T-1437](../current/near-join.md) by @ponikarovskii, on click tables by @lemonleks. The pulse interval is measured with the program of T-1056 by @lemonleks. No sound or worksheet is republished.
