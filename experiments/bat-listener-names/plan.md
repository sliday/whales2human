# Plan: does a call tell whom it is meant for, once everything else is kept?

24 December 2026, @NikitaZhidkov with Claude (Opus 5.6) through Claude Code. Written and pushed before any real label was scored. Control on another species. Nothing about whales can come out of it.

## Question

A coda meant for one whale would be the clearest sign of a message. A few studies report calls that hold the identity of the one they are meant for. The method would be easy to copy on codas. **Does the strongest such case with open data survive when calls to different partners are compared only inside the same caller, situation, night, microphone and hour? And if it does, is it a name?**

## Which study, and why not the elephants

| Study | Claim | Open table | Why (not) here |
| --- | --- | --- | --- |
| [Pardo and others 2024](https://doi.org/10.1038/s41559-024-02420-w), African elephants | 27.5% of 437 calls given the right receiver, 8.0% by chance; stronger reactions to calls once meant for the listener | [Dryad](https://doi.org/10.5061/dryad.hmgqnk9nj) | Done by others. [Dharmarajan 2026](https://doi.org/10.1016/j.anbehav.2026.123547) finds caller and time behind the result and calls it inconclusive; the authors [answer](https://zenodo.org/records/23284924) (under review). An [outside test](https://munimtech.com/research/elephant-names-cannot-be-tested-within-days) that keeps caller, date and kind of partner can move 11 of 469 calls and found a planted name in 1 of 20 trials. Too few |
| [Oren and others 2024](https://doi.org/10.1126/science.adp3757), marmosets | Calls differ by the partner | [Figure data only](https://zenodo.org/records/12721811) | No day or session per call, as an [outside note](https://github.com/munimtechnologies/marmoset-labels-test) reports |
| [Prat, Taub and Yovel 2016](https://doi.org/10.1038/srep39419), Egyptian fruit bats | Calls hold the addressee, for 12 of 14 cases with caller and situation fixed | [Labels and sound, CC0](https://doi.org/10.6084/m9.figshare.c.3666502) | **Taken.** Tens of thousands of calls with caller, partner, situation and time |

**What the bat authors tested.** They took each caller alone, then each caller in one situation (their Table S5: the right one of two partners in 55 to 83%, mean 66%, chance 50%; the table lists 13 of the 14). They left males out, and checked that background sound does not tell the *situation*. The paper names no control for night, bout or place for the *addressee*. One call at a time was left out, and partners were dealt freely for the chance level.

**What an outside re-test added** ([November 2026](https://munimtech.com/research/fruit-bat-addressee-calls-survive-day-blocking), seven adult females of autumn 2012). With partners dealt again inside a day the claim holds: 0.526 against 0.447. It lists the bout as a possible fault left open, and did not ask whether the sign is a name.

**What is new here.** (1) Other animals: the ten young bats of the colonies of December 2012 to February 2014, which neither used for this claim as far as we could find. (2) Bout, hour and microphone are kept as well. (3) Tests that separate a name from other causes.

Closest work in this project: [T-1936](../../theories/current/bat-control.md) used the labels and times of the same archive to see whether rhythm tells if the addressee leaves. It opened no sound and did not ask who was addressed.

## Rivals and what separates them

| Cause of a difference between calls to A and to B | 1 strict test | 2 across callers | 3 other situations | 4 listener's voice |
| --- | --- | --- | --- | --- |
| Night, bout, hour, place | no | no | no | no |
| Way of dealing with this partner in this situation | yes | no | **no** | no |
| A private sign of one caller for a partner | yes | no | **yes** | no |
| A name that callers share, or something in A that everybody reacts to | yes | **yes** | yes | no |
| A's own voice in the recording, or wrong caller labels | yes | yes | yes | **yes** |

## Data

Prat, Taub, Pratt and Yovel 2017, figshare collection 3666502, version 1, CC0. SHA-256 of `Annotations.csv` `e53558a459c1ed5484ce57b24fb94c2b78fb3988aace6971aa6ade10dc7f3b24`, `FileInfo.csv` `753529d166f8cbb6f900fa54d3d5122d1e47bae5d6be59669e37f33e4cc1ed34`. The sound is 24 zip files of about 80 GB. We read the front of the chosen recordings by range request and kept sound measures only.

**Which calls** (`select_calls.py`, labels and times only):

1. Treatments 16 to 20. Caller and partner both known and different. One label in the recording. Situation known and not isolation calls of pups or protest against mating.
2. A **cell** is one caller, treatment, situation, night (noon to noon) and microphone.
3. A **block** is a chain of calls in one cell with gaps of at most 10 minutes, at most 60 minutes long.
4. A **run** is a stretch of a block to one partner without another in between.
5. A partner needs 10 runs from that caller in blocks with two partners or more. Others are dropped and blocks built again until nothing changes.
6. Of bat 215, which has most, 45 nights are drawn (seed 20261224). At most the first two recordings of a run are read.

| Step | Calls |
| --- | ---: |
| Labelled in treatments 16 to 20 | 53,194 |
| Caller or partner not sure | −32,871 |
| Situation unknown, isolation, mating protest | −1,071 |
| More than one label in the recording | −1,316 |
| Partner with fewer than 10 runs | −792 |
| Left | 17,144 |
| of these in blocks with two partners or more | 5,147 |
| after drawing 45 nights of bat 215 | 3,965 |
| **read, two per run at most** | **3,256** |

So the claim is tested on the 30% of the sure calls that have a call to somebody else close by. **9 callers, 2,472 runs, 979 blocks, 486 caller-nights, 150 nights.** 2,860 of the calls come from the sleeping cluster, 396 in 152 blocks from elsewhere (feeding, bites, unclear and others).

| Caller | Nights | Blocks | Runs | Calls read | Runs by partner |
| --- | ---: | ---: | ---: | ---: | --- |
| 207 | 27 | 55 | 140 | 177 | 208: 17, 210: 19, 215: 37, 220: 32, 221: 22, 230: 13 |
| 208 | 20 | 33 | 74 | 93 | 211: 12, 216: 16, 221: 27, 231: 19 |
| 210 | 51 | 66 | 150 | 187 | 207: 73, 215: 37, 220: 14, 221: 13, 230: 13 |
| 211 | 71 | 119 | 289 | 363 | 208: 113, 216: 43, 221: 81, 231: 52 |
| 215 | 45 | 193 | 512 | 707 | 207: 161, 208: 34, 210: 18, 211: 21, 220: 195, 230: 58, 231: 25 |
| 216 | 77 | 131 | 316 | 408 | 208: 98, 211: 36, 221: 100, 231: 82 |
| 220 | 37 | 47 | 109 | 133 | 207: 50, 210: 17, 215: 42 |
| 230 | 76 | 179 | 462 | 636 | 207: 198, 210: 17, 215: 100, 220: 125, 221: 22 |
| 231 | 82 | 156 | 420 | 552 | 208: 198, 211: 31, 216: 36, 221: 155 |

**Sound** (`read_sound.py`): the first 200 ms of voice by the times in `FileInfo.csv`, in windows of 20 ms every 5 ms; as many windows of the background that ends 5 ms before the first voice. 96 mel bands from 1 to 125 kHz, log, 64 cepstral coefficients. A call becomes the mean and the log spread of coefficients 1 to 40: 80 numbers. Coefficient 0, the loudness, is left out.

## The strict test

- Every number is taken as the difference from the mean of its block, then all are scaled by their joint spread without labels. What a night, bout or place gives to a whole block is gone.
- For each caller, ridge regression learns the partner from these numbers. Nights are split into ten groups by a fixed draw. A call is scored by a model that saw no call of its night. Strength of the penalty: 1 times the number of measures, not tuned.
- **Score.** Take two calls of one block from two runs, to partners A and B. The pair is right when the call to A looks more like A than B, compared with the call to B. **Chance is one half.** Pairs are averaged in a block, blocks in a caller with weight runs minus 1, callers equally.
- **Chance.** Partners are dealt again among the runs of the same block, 999 times, with the models learned anew.
- The same is done with the background before the voice.

**Yes** when all hold: p ≤ .05; p ≤ .05 without the caller that adds most; and if the background alone has p ≤ .05, voice minus background also has p ≤ .05. **No, not at the published size** when p > .05 and the share right plus 1.645 chance spreads is below 0.58. **Undecided** otherwise.

## Is it a name? Read only after a yes

2. **Across callers.** The partner is learned from all *other* callers on other nights.
3. **Other situations.** Learned from the caller's calls in the sleeping cluster, tested on its calls elsewhere, other nights.
4. **The listener's own voice.** Learn the voice of each bat from its own calls, made by callers other than the one tested. Is a call to A nearer to A's voice than a call to B?

Each has the same dealing, 999 times, p ≤ .05.

- 4 yes: the difference may be the partner's voice in the recording or wrong labels. No word about a name.
- 4 no, 2 yes: fits a name that callers share, or a trait of the partner to which all react.
- 4 no, 2 no, 3 yes: fits a private sign for the partner.
- 4 no, 2 no, 3 no: **no name shown.** Calls differ by partner in a way bound to caller and situation. As test 3 is only fairly strong, a private sign is then "not shown" and not "excluded".

## The published test, rebuilt

`published_style.py` follows the 2016 paper: 64 coefficients, a Gaussian mixture of 16 parts as background, means adapted to each partner, one call left out, partners dealt freely 100 times, one caller and situation, its two commonest partners. It is run on one adult female (205, autumn 2012; the outside rebuild gave 79%) and on the young bats, next to the paper's mean of 66%. It decides nothing.

## Could the test find it, and does it cry wolf?

All with the real sound and with partners that were dealt again or made up ([output](calibration.txt)). A sign is planted as a fixed direction in the 80 numbers for each caller and partner.

**Published size:** the plant that gives a published-style test on three partners 0.08 above partners dealt again inside the night, as the outside re-test found on real calls. That is a size of 0.055, and a share right of about 0.59 in the strict test.

| Planted | Strict test says yes |
| --- | ---: |
| A little under the published size (0.05) | 57 of 60 |
| A little over it (0.06) | 59 of 60 |
| The same average, but only in every third call | 8 to 21 of 60 |
| Nothing, partners dealt again | 0 of 200 (p ≤ .05 alone: 10) |

| World without a sign, real sound | Published-style test says yes | Strict test |
| --- | ---: | ---: |
| Partners change from night to night | 36 of 40 | 0 of 40 |
| Partners stay on through a bout | 19 of 40 | 1 of 40 |
| Partners depend on the hour | 37 of 40 | 0 of 40 |
| Partners depend on microphone and situation | 39 of 40 | 0 of 40 |

| Test | Finds | Cries wolf |
| --- | --- | --- |
| 2 across callers | shared sign of 0.05: 60 of 60 | private sign: 3 to 4 of 60 |
| 3 other situations | the same sign everywhere: 23 of 60 at 0.05, 37 at 0.06, 52 at 0.08 | sign bound to the situation: 1 to 3 of 60 |
| 4 listener's voice | in 5% of calls: 10 of 40; in 10%: 23; in 20%: 39 | none: 1 of 40 |

The strict test itself is fooled by the partner's voice only when it is in many calls: 1 of 40 at 10%, 6 at 20%, 24 at 30%.

**No mirror in time.** Neighbouring runs of a block go to different partners by construction, so "does the call fit the partner before or after" is not a separate question here.

## What was seen before

The papers and the outside re-test, that is the result on seven *adult* females. Counts and times of the young bats. T-1936's result on rhythm. The sound measures of the chosen calls, only with partners dealt again or made up. **No real partner of a young bat has been scored.**

## What it cannot show

Whether bats mean to address, or hear the difference. Whether a difference is about who the partner is or how it behaves at that moment. Young bats born in captivity, in groups of five, mostly squabbling in the sleeping cluster. Labels are by the authors, with about 2% wrong animals by their own check. Nothing about sperm whales.
