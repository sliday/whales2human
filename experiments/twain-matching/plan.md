# Plan: did the humpback Twain match the timing of the calls played to her?

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code, 24 December 2026. Written before the score. **Exploratory**: see "Already seen".

## Question

On 19 August 2021 a team off Alaska played one recorded humpback contact call 38 times. A female named Twain stayed within about 100 m and called 36 times ([McCowan and others 2023](https://doi.org/10.7717/peerj.16349)). The paper compares two silences in each exchange:

- **x**, the silence before a played call (usually from Twain's call to the next played call, so set by the people);
- **y**, the silence from the played call to Twain's next call (set by Twain).

They "match" if the smaller is at least 41% of x + y. Matches: 9 of 14 in phase 1, 2 of 13 in phase 2, odds ratio 9.9, p = .016. The team's [web page](https://bmccowanlab.com/current-research/humpback-whale-research) says that "throughout the 20-minute exchange, Twain consistently matched the interval variations between each playback call".

**We ask: when the people waited longer than usual, did Twain then also wait longer than usual?**

## Closest results, and what is new

- [T-1527](https://github.com/DenisSergeevitch/whales2human/pull/1527) (@artkruglov, open) uses the same session. It counts calls within 5, 10 and 15 s in both directions and leaves the matching of silences aside in so many words. We test the matching and do not repeat its counts.
- [T-2526](https://github.com/DenisSergeevitch/whales2human/pull/2526): tempo of dolphins that call in turn. [T-2663](https://github.com/DenisSergeevitch/whales2human/pull/2663): how many whales a test with played codas needs. Neither treats silences inside one exchange.
- A reviewer of the paper, Vlad Demartsev, wrote in the [open review](https://peerj.com/articles/16349/reviews/) that "overall shorter latencies could lead to closer matches without the involvement of any coordination mechanism". This plan puts a number on that.

## Rivals

| Whale | What y does when x is longer | Correlation |
| --- | --- | --- |
| Matches the last silence | longer | above 0 |
| Answers after a delay of her own | nothing | about 0 |
| Calls on a beat of her own, whatever is played | shorter: part of her wait is already over | below 0 |

Two silences that are both near ten seconds "match" under all three.

## Data

- Figure 4C of the paper (CC BY 4.0) prints x and y in whole seconds for all 27 pairs. They are written out in the program.
- `TimelineOfInteraction.pdf`, [Zenodo 8247515](https://doi.org/10.5281/zenodo.8247515), CC BY 4.0, SHA-256 `5b7462f2e146e5164b1ab44c4814609e1fdaa6a9ede9d3b806b1f9798fab6559`: start of each call to the second.
- Not read: `DataFiles.xlsx` on [Dryad](https://doi.org/10.5061/dryad.ht76hdrn0). The site asks for a login to download it.

**Counts.** One whale, one day, one session. 38 played calls, 36 of Twain. 27 published pairs: 14 in phase 1, 13 in phase 2. In three pairs (1, 15, 21) x runs from the played call before, because Twain had not called in between. Eleven of the 38 played calls are not in the paper's 27: the first (E1); four with no call of Twain before the next one (E2, E19, E26, E35); two that began in the same second as a call of hers (E8, E17); two with a breath at the surface before her call (E31, E36); and two in phase 3 (E37, E38). Pair 13 is E16 with T14, although E17 began in the same second as T14. Every broadcast is listed in [rebuild.txt](rebuild.txt).

## Already seen

Rebuilding the paper meant reading Fig. 4C, so **we saw all 27 pairs before writing this plan**. By eye, several long silences of the people in phase 2 were followed by very short ones of Twain (17:3, 19:3, 21:3). No correlation, shuffle or other score of the link was worked out. The rule was set on made-up sessions. Still, this is no blind test, and there is no second session to confirm it on.

## Score

1. Take logarithms of x and y.
2. From both, take out by least squares: the average of each phase; a steady drift inside each phase (order of the pair); and the logarithm of Twain's previous y (for the first pair, the average). This removes a slow drift that both sides share, and people who copy her last delay.
3. **r** is the correlation of what is left.
4. Chance: shuffle the left-over y inside each phase, 19,999 times. Upper p and lower p are the shares at least as high and at least as low.
5. **Mirror in time:** the same number with the *next* x in place of the last one. She cannot have heard it yet.

## Decision

| Verdict | Rule |
| --- | --- |
| **Matched** | upper p at most .02, and r above the mirror |
| **Opposite** | lower p at most .02 |
| **Not shown** | anything else |

If r is also below **+0.49**, "she followed throughout with the published closeness" is excluded: 95% of made-up whales that do so score higher.

The verdict is for the 27 pairs together. Planned extra rows, which cannot change it: each phase alone; without pairs 1, 15 and 21; the timeline with every answered broadcast of phases 1 and 2 (a delay of 0 s set to 1 s; 30 pairs, because E16 has no answer there and E8, E17, E31 and E36 come in); and the number of matches by the authors' own rule when her delays are shuffled inside each phase.

## What the test can do (made-up sessions only)

From [made-up.txt](made-up.txt), 2,000 sessions per row.

With the real x and invented answers:

| Invented whale | Says "matched" |
| --- | ---: |
| Delay of her own | 3% |
| The same, drifting slowly | 4% |
| Follows every answer, with the scatter that gives 64% matches | **98%** |
| Follows in two answers of three | 64% |
| Follows in one answer of three (also gives about 64% matches) | **21%** |
| Follows in phase 1 only | 16% |
| Phase 1 tested alone, she follows every answer there | **62%** |

With whole invented sessions, where the people also act by a rule:

| Whale | People | Published p below .05 | We say "matched" | "Opposite" |
| --- | --- | ---: | ---: | ---: |
| Own beat | steady wait | 10% | 0% | 33% |
| Own delay | steady wait | 19% | 2% | 2% |
| Own delay, drifting | steady wait | 19% | 4% | 1% |
| Own delay, drifting | copy her last delay (the planted artefact) | 10% | 0% | 1% |
| Follows | steady wait | 1% | 100% | 0% |
| Follows | copy her last delay | 1% | 7% | 0% |

So:

- The claim "throughout" can be tested: power 98%, false yes at most 4%.
- **The paper's narrower claim, matching in phase 1, cannot**: 62% is under the 70% we ask for. Its row is shown without a verdict.
- A whale who follows only now and then would be missed.
- If both sides copied each other, the test could not see it.

## What it cannot show

Anything about other humpbacks or sperm whales. Whether Twain answered at all: that is another question. Whether she knew she was in an exchange. The marks are the authors'; we did not check them by ear.

**Correction, 24 December 2026, before the score:** the first version of "Counts" listed the left-out calls wrongly (it named E16 and missed E31 and E36). The data, program and rule are unchanged.

**Added after the score and the review, 24 December 2026. Nothing above is changed.** (1) The second table under "What the test can do" leaves out two rows of [made-up.txt](made-up.txt): own beat with people who copy (published p below .05 in 4%, "matched" 0%, "opposite" 16%) and own delay with people who copy (10%, 0%, 3%). (2) Before this plan was committed, on made-up sessions only, the cutoff went from .03 to .02, and the made-up follower was rebuilt because the first one gave too many matches.
