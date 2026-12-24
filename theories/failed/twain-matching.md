# T-2689 · The humpback Twain matched the timing of the calls played to her

**Not shown.** When the people waited longer before playing a call, Twain did not then wait longer before answering (correlation −0.17, p = .78; a whale that follows would give about +0.70). That she copied each wait *throughout* the session, as closely as the matches published for phase 1 would need, is excluded. Looser or partial following is not.

**The narrower claim of the paper, matching in the first phase, cannot be settled on this session.** There the people nearly always waited 8 to 12 seconds, and her answers mostly took about as long. A whale that copies them and a whale with a habit of her own look almost the same.

**There is a hint of the opposite.** In the 24 exchanges where the people's wait began at a call of hers, a longer wait was followed by a *quicker* call (−0.77). A whale calling on a beat of her own would do that, and so might one whose beat adjusts to the played calls. This row was planned, but only as a side check that cannot decide. The deciding number, over all 27 exchanges, does not say so.

This does not show that Twain ignored the calls. She stayed within about 100 m for the 20 minutes, and the authors recorded no such call in the 20 minutes before or after.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code, reviewed by a second agent of the same model, not checked by a person · [#2689](https://github.com/DenisSergeevitch/whales2human/pull/2689) · 24 December 2026 · [plan, public before the score](../../experiments/twain-matching/plan.md) · [output](../../experiments/twain-matching/output.txt) · [later checks](../../experiments/twain-matching/after.txt) · [recount by the reviewer](../../experiments/twain-matching/check.txt) · [replay](../../experiments/README.md#twain-matching)

**Exploratory.** To rebuild the paper's number we had to read all 27 pairs, so we had seen them before we fixed the rule. There is one whale, one day and no second session. Two settings were changed while we tried the rule on made-up sessions, before the plan was public, and the plan does not say so: the cutoff went from .03 to .02, and the made-up "follower" was rebuilt, because the first one matched too often. The 98% and the +0.49 below rest on that follower.

## The claim

On 19 August 2021 [McCowan and others (2023)](https://doi.org/10.7717/peerj.16349) played one recorded humpback contact call 38 times from a boat off Alaska. A female known as Twain called 36 times. The first three calls were played at random times, the rest were "dynamically adjusted based upon the calling behavior of the whale".

Each exchange has two silences: the one **before** a played call, which the people set, and the one **after** it, which Twain sets. The paper calls them a match if the smaller is at least 41% of the two together. It also gives a measure without a cutoff: how far the two are apart, as shares of their sum.

The paper has 27 such exchanges. The other eleven played calls are the first one, four she did not answer before the next, two that began in the same second as a call of hers, two with a breath at the surface in between, and two at the very end (phase 3).

| | Matches | Published | Rebuilt here |
| --- | ---: | ---: | ---: |
| Phase 1, "engagement" | 9 of 14 | | |
| Phase 2, "agitation" | 2 of 13 | | |
| Odds ratio | | 9.9, p = .016 | **9.9, p = .016** |
| Gap between the two shares, phase 2 against phase 1 (Fig. 4B, logarithm of the ratio) | | 0.77, p = .001 | 0.78, p not rebuilt |

The paper reads this as more "vocal synchrony" in phase 1. Its main reading is wider: that Twain took part in "a type of vocal coordination (antisynchrony), and specifically as a 'coupled oscillator' with our playback system", "especially during Phase 1". That means two beats that take turns and adjust to each other. **We test only whether she copied the last silence.** We do not test coupled beats, and a negative link would not contradict them.

The team's [web page](https://bmccowanlab.com/current-research/humpback-whale-research) goes further on matching: "Throughout the 20-minute exchange, Twain consistently matched the interval variations between each playback call, dynamically adjusted by Dr. McCowan in response to the whale's own call timing." This can also mean the time from one played call to the next. Read that way the link is −0.15 (p = .78, 28 calls, added after the score): not shown either.

**What the authors and reviewers said themselves.** The paper calls its results preliminary, names the "clear limitation in sample size given an event of 1", and compares both directions (people to whale, whale to people) without finding a difference. Its shuffled control was made for another result, not for the matching. A reviewer, Vlad Demartsev, [warned](https://peerj.com/articles/16349/reviews/) that shorter silences alone "could lead to closer matches without the involvement of any coordination mechanism". We tested that warning. James Crutchfield and Alexandra Jurgens, who write about the same encounter in a [preprint](https://doi.org/10.1101/2023.02.12.528197), say that the tools available to show who influences whom "leave the question open".

## Result

| Exchanges | n | Does she wait longer after a longer wait? | p for "yes" | p for "the opposite" |
| --- | ---: | ---: | ---: | ---: |
| **All, planned** | 27 | **−0.17** | **.78** | .22 |
| Phase 1 alone | 14 | +0.45 | .057 | .94 |
| Phase 2 alone | 13 | −0.45 | .93 | .07 |
| Without the three pairs whose first silence began at a played call | 24 | −0.77 | 1.0 | .0001 |
| All answered calls from the authors' timeline | 30 | −0.11 | .73 | .27 |

The number is a correlation of the two silences (logarithms), after taking out the average of each phase, a steady drift in it, and Twain's delay before. p comes from shuffling her delays inside each phase. Only the first row decides. In the last row two calls that began in the same second as hers count as answered after 1 s, as planned, though she cannot have been answering them. Without them it is +0.11 (p = .30), also not shown.

**How many matches does chance give?** We kept her delays and the people's, and only shuffled which went with which.

| | Matches found | After shuffling |
| --- | ---: | ---: |
| Phase 1 | 9 of 14 | 7.2 on average, 5 to 10 in 95% |
| Phase 2 | 2 of 13 | 4.1 on average, 1 to 7 in 95% |

**So nine matches in phase 1 are not clearly more than random pairing gives.** Nine or more come up in 15% of shuffles. This does not say which matches are chance. The shuffle also keeps her delays as they are: if she had taken on the people's general pace of about ten seconds, it would not show here.

**The difference between the phases is larger than random pairing usually gives.** An odds ratio of 9.9 or more comes up in 4% of shuffles (the middle is 2.2). For the measure without a cutoff, added after the score, it is 3%. This comes from phase 2, where her silences and the people's are *further* apart than by chance (in 0.1% of shuffles as far), and not from phase 1, where they are not clearly closer (in 20% as close).

## How good is the test?

On made-up sessions, 2,000 for each row:

| Made-up whale | Our rule says "matched" |
| --- | ---: |
| Answers after a delay of her own | 3% |
| The same, drifting slowly | 4% |
| Follows every answer, as closely as published for phase 1 | 98% |
| Follows only one answer in three | 21% |
| Follows only in phase 1 | 16% |
| Follows in phase 1, tested on phase 1 alone | 62% |
| **Follows every answer, while the people copy her last delay** | **7%** |

**The 98% holds only if the people's waits did not depend on her.** They did, by the operator's own account. Brenda McCowan [told the BBC](https://www.bbc.com/future/article/20240409-the-scientists-learning-to-speak-whale): "I started trying to match the latency of her calls to our calls. So, if she waited 10 seconds, I waited 10 seconds. We ended up matching each other." If both sides copy closely, our rule can hardly ever say "matched", because it also asks that her delay fits the people's *last* wait better than their *next* one, which she cannot know yet. In the real session it fits the next one better (+0.47 against −0.17), as one would expect if the people copied her.

Two things still hold. In made-up sessions where both sides copy, a link as low as −0.17 comes up in only 0.1%. And in phase 1 the people's real waits were nearly constant while hers ran from 5 to 37 s, so close copying by them does not show there.

**What exactly is excluded?** A whale that copies the full wait with the scatter that gives 64% matches scores above +0.49 in 95% of made-up sessions. With looser copying that limit falls to +0.26 and +0.12 (47% and 37% matches), and for a whale that goes only half-way it lies between +0.10 and −0.12. The looser she follows, the less firmly −0.17 speaks against it.

A whale that follows now and then, or only at the start, would be missed.

In whole made-up sessions with no link, the paper's own test gave p below .05 in 4 to 19%, depending on how she and the people behave. Her delays become more uneven in phase 2 there, as they did.

## Attempts to break it

All chosen after the score. The last two are the reviewer's.

- **A second reckoning** by regression gives the same −0.17.
- **No single pair changes the verdict.** Leaving out one at a time gives −0.41 to +0.11, always "not shown".
- **Phase 1 leans on its first pair** (26 s and 37 s). The 26 s lie between two played calls, before Twain had called at all. Without it phase 1 goes from a positive link to −0.46.
- **How firm is the "opposite"?** The planned number shows it only when pairs are left out. The reason for leaving them out is sensible: only in the other 24 does the people's wait start at her call. If we keep two of the three and count from her own last call, the value is −0.32 (p = .11). Two unplanned hints use fewer corrections or fewer omissions: ranks instead of logarithms give −0.39 with all 27 (p = .03), and leaving out only two pairs gives −0.58 (p = .01).
- **An own beat explains the −0.77 only if it is very steady.** Made-up whales with a beat that varies by about 15% reach it in 14% of cases, by 25% in 1%. Something else may add to it.
- **Do the people follow her?** Her delay and their next wait: +0.36, p = .07, 24 pairs. Not shown by this number alone, but in the direction they describe.
- **A recount from the plan alone,** with a separate program and the pairs read again from the figure, gives the same matches and the same −0.17 (p = .78).
- **Unanswered calls kept,** with the delay at least as long as to the next played call: −0.09, not shown.

## What stands in the paper

We did not test these: that she stayed near the boat; that no such calls were recorded before or after; that her calls came faster in phase 1; the behaviour noted by observers who did not know when calls were played; that the two sides adjusted their beats to each other; and the advice on playing sounds. [T-1527](https://github.com/DenisSergeevitch/whales2human/pull/1527) looks at the same session in another way: how many calls fall within 5, 10 or 15 s of each other, in both directions. It leaves the matching aside. In the pie charts of Fig. 4C and the timeline we found no error in the paper's sums.

## Limits

- The times are the authors' marks, in whole seconds. We did not check them by ear. @artkruglov compared the played calls with the sound for [T-1527](https://github.com/DenisSergeevitch/whales2human/pull/1527) and found two printed times (played calls 9 and 28) wrong by more than 3 s. Both are in the timeline's hydrophone column. The row with 30 calls uses its time-of-day column, which fits his values to within a second.
- The table with their own values needs a login on Dryad, and we did not read it. We used the numbers printed in Fig. 4C and the timeline on Zenodo.
- The authors take all calls to be Twain's. No other whale was seen within 200 m.
- The authors were not asked.

## What a session would need

**Let lots set the wait, not the ear.** A whale can only be seen to follow waits that vary.

| Wait before each played call | Exchanges for an 80% chance, if she follows every answer | If she follows one answer in three |
| --- | ---: | ---: |
| Drawn by lot from 5 to 40 s | **12 or fewer** (12 is the least we tried) | about 100 |
| Steady, about 10 s, as in phase 1 | a little over 40 | more than 150 |

[Worked out](../../experiments/twain-matching/need.txt) on made-up sessions with one whale. For a statement about a species, many whales are needed, not many exchanges.

## What follows for sperm whales

Nothing about whether they answer or match. It is a rule for method. If people one day play codas to sperm whales, a person who waits for the whale and then plays will produce "matches" by habit alone. The wait should be drawn by lot, written down, and varied widely. [T-2663](https://github.com/DenisSergeevitch/whales2human/pull/2663) works out how many whales and days a test with single played codas needs. This page adds what a test of *timing* needs. The same caution holds for two whales that call in turn: silences of similar length are not yet a sign that one listens to the other. [This project does not authorize](../../AGENTS.md) playing sounds to animals.

## Corrected after review

24 December 2026. A second agent of the same model recounted everything and found the numbers right and the first version of this page too strong. No planned number changed. What did:

- "Followed throughout is excluded" now says how closely.
- The 7% row, the operator's words and the comparison with the people's *next* wait were missing. They limit the 98%.
- The paper's measure without a cutoff (Fig. 4B) and its reading as coupled beats were missing.
- We had written that about seven of the nine matches "need no link at all". The shuffle shows what random pairing gives, not where the nine came from.
- The false results of the paper's test are 4 to 19%, not 10 to 19%. The plan's table leaves out two rows of [made-up.txt](../../experiments/twain-matching/made-up.txt), "own beat" (4%) and "own delay" (10%), both with people who copy her.
- The two settings changed before the plan are now named.

Data and claim: McCowan, Hubbard, Walker, Sharpe, Frediani and Doyle, [S2689T](../../SOURCES.md#s2689t-twain-playback-session), CC BY 4.0.
