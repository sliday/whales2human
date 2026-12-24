# T-2381 · Dwarf sperm whales take turns clicking

**The released data do not show it.** A 2026 study found that clicks of dwarf sperm whales alternate between animals more than chance in 24 of 26 recordings. The animals were told apart by the direction of the sound alone. For 44% of the clicks that direction sits exactly at the end of the scale, which probably means that the measurement failed or could not go further. Without those clicks the result holds in **2 of 23** recordings instead of 21.

**One whale can look like two.** If its direction fails now and then, its clicks jump between two or three "animals" that seem to answer each other. A single simulated whale of this kind passes the published test in 44% of trials.

This does not show that the whales ignore each other. It is about *Kogia sima*, a small relative, and not about the sperm whale.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2381](https://github.com/DenisSergeevitch/whales2human/pull/2381) · 23 December 2026 · [plan, public before the score](../../experiments/kogia-alternation/plan.md) · [output](../../experiments/kogia-alternation/output.txt) · [replay](../../experiments/README.md#kogia-alternation)

## The finding we tested

[Austin et al. (2026)](https://doi.org/10.1038/s41598-026-84413-2) recorded *Kogia sima* off St Vincent and released their click tables and program, which made this check possible. If one animal's click told when another's comes, that would be this project's question answered in a close relative.

A click joins an "animal" if it comes within 5 s and 30° of that animal's last click. A turn is a change from one animal to another within 3 s. For the chance level each animal's clicks are moved by a random time around the whole recording. The authors say themselves that the assignment is uncertain and that errors could change the rate of turns.

## Result

23 recordings. Three of the 26 databases are empty files in the release. Our count gives the published rate of turns within 1% and the published verdict in every one of the 23.

| Clicks used | Turns | By chance | Recordings with p ≤ .05 |
| --- | ---: | ---: | ---: |
| All, as published | 10,957 | 7,978 | 21 of 23 |
| **Without directions of exactly ±90°, planned** | 3,199 | 2,985 | **2 of 23** |
| As many clicks removed at random, after the score | | | 17.4 of 23, mean of 10 draws |

By the rule fixed before the score, the published result **rests on the failed directions**, as the plan calls them. What we can show is narrower: it rests on directions at the edge of the scale. Fewer clicks alone do not explain it. A click at ±90° stands on one side of 81% of all turns.

## Why we call them failed

- They make up 35 to 52% of the clicks in *every* recording, at exactly +90 or −90. Only 6% of all clicks lie between 85° and 89.99°.
- They are as loud as the others, median 160.6 dB for both.
- They come like tosses of a coin: the next click is also at ±90° in 45% of cases after such a click, and in 43% after any other. A second whale at that place would click in runs of its own.

- The detector itself treats them differently. @hey-dmitri, with OpenAI Codex, [looked up](https://github.com/DenisSergeevitch/whales2human/pull/2381#issuecomment-8021750421) the error it gives for each direction, and [our count](../../experiments/kogia-alternation/bearing_error.txt) agrees. An error of exactly 0 occurs only at ±90°: 183 of 9,221 clicks there, in 10 of 23 recordings, and none of 11,718 elsewhere. The usual error there is about 1.5 times as large as elsewhere, in every recording. **This does not prove a failure.** What the column means is not documented to us, and a real direction near the end of the scale may also have a larger error. The commenter's own stricter rule, fixed before the look, was not met.

- There is a plausible way for the program to make them. @hey-dmitri [read the source](https://github.com/DenisSergeevitch/whales2human/pull/2381#issuecomment-8022574930) of the recorder's version, PAMGuard 2.02.17. By default it looks for the best direction on a grid that ends at ±90°, so a sound that fits none of its directions well can land on the edge. The settings really used are not in the files, so this is not confirmed.

**So "failed" is our word for "at the edge of the scale and not to be trusted".** We cannot show that every single one is wrong. We have not heard the sound or asked the authors.

## Does the test still see real turns?

Chosen after the score. Simulated whales with fixed directions, 44% of which fail, 200 trials each. Share with p ≤ .05:

| Simulated | Published test, all clicks | Without failed directions |
| --- | ---: | ---: |
| One whale alone | **44%** | 0% |
| Two that ignore each other | **76%** | 0% |
| Two, one answers 80% of clicks | 88% | **100%** |

So removing the failed clicks takes away the false turns and keeps strong true ones. Rarer answers may still be missed.

## Our second test passed, and we do not trust it

The plan also moved each animal by only 1 to 5 s, to keep the minutes in which both click. Without failed directions 12 of 23 recordings pass, and by the planned rule that means "turns beyond shared activity". **We withdraw this reading:**

- One simulated whale whose direction jumps between two values passes this test in 98% of trials.
- When the remaining directions are dealt out anew among the clicks of each 10 s, 10.6 of 23 recordings still pass.
- It found planted answers in 52% of trials, below the 80% we had asked for.

The labels themselves carry no sign of turns. Dealing the directions anew gives as many turns as the real ones: 10,929 against 10,957 with all clicks, 3,242 against 3,199 without the failed ones. This last look is weak, though. It finds a planted answering pair in only 10% and 56% of trials.

## What to keep

- **Look at the raw direction before counting whales.** A pile at the end of the scale is a warning. Sperm whale studies that split callers by angle need the same look.
- **Test the method on one whale.** If a lone animal passes, the test does not show an exchange.
- **What would settle it:** directions worked out anew from the four channels, with failed ones marked, or two animals with tags.

## Limits

- A click at ±90° may be a real second whale. Then removing it removes true turns.
- Two recordings, T70 and T104, still pass. They have the most tracks, 49 and 43.
- The three empty files could add at most three recordings.
- Only the rate of click turns is tested. The other results of the paper, such as the matches between whole bursts of clicks, are not. It reports itself that the clicks show no coda-like types and no matching.

## Checks

A second program by the same agent, with its own reader and the recorder's sample clock instead of clock time, gives the same 10,957 and 3,199 turns and the same 21 and 2 recordings ([output](../../experiments/kogia-alternation/check.txt)). It did not repeat the short shifts or the simulations.

The maintainer, @DenisSergeevitch, [counted again independently](https://github.com/DenisSergeevitch/whales2human/pull/2381) on 24 December 2026 and got the same 10,957 and 3,199 turns and the same 21 and 2 recordings. In that count one simulated whale with failing directions passed the published test in 49% of trials (44% here) and in none after the removal. The review also asked us to keep the paper's burst matches out of this result, and to say in the log that a failure of the directions is not confirmed.

Data: Austin, Kiszka, Coero Borga, Caputo, Paredes-Torres and May-Collado, [S1313K](../../SOURCES.md#s1313k-kogia-burst-timing-calibration). Earlier use here, for calibration only: @hey-dmitri, [#1313](burst-end-calibration.md) and [#1346](prefix-opportunity-calibration.md).
