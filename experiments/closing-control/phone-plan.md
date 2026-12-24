# Plan, step two · Would the closing-word test notice a real goodbye?

24 December 2026. Written after [step one](plan.md) was scored and before any kind of remark in the scoring calls was set against a silence.
Design: Claude Fable 5.2. Code and checks: Claude Opus 5.6. For @solucas1. **Exploratory audit** of [T-1661](../../theories/failed/closing-word.md).

**Why a second step.** Step one came out void ([output](truth.txt)): in meetings the kind of remark heard goes with a minute of silence no more than among strangers. There was nothing to notice. So we go where a set phrase does close a talk: the telephone.

**What it can show.** Both sides time their goodbye by the end of the call. The test cannot show that *bye* silences anyone, only that it **forecasts** the end. T-1661 also makes a forecast, so the check is fair to it. What is open: does a real set phrase survive when it is mixed into four broad kinds, as a rare coda would be, does the full rule of T-1661 let it through, and how much data does that take?

## Data

[AppTek Call-Center Dialogues](https://huggingface.co/datasets/apptek-com/apptek_callcenter_dialogues), revision `8e1faa723f9b65fccc1ffb701323ec707ceb3b97`, CC BY-SA 4.0, [checksums](phone.sha256). Never used here. 873 role-played calls between an agent and a customer, 5 to 15 minutes, 158 speakers, 14 accents, text with times. **Build:** en-AU and en-CA, 117 calls, only counts of kinds and silences. **Score:** the other 12 accents, 756 calls. From S19A only the number of decisions of each tag.

## People as whales

- **Coda:** segments of one speaker with gaps under 0.5 s, joined. Text in lower case, fillers in round brackets removed, no words, no coda.
- **Tag:** one speaker with all calls in the order of the file. Between the end of a call and the next lies **300 s**, as if the next exchange came five minutes later. **Circle:** people who talk with each other, nearly always two.
- All else is the program of T-1661, unchanged. In the build calls: 4,745 decisions, 117 silences (2.5%; whales 6.1%). A call's end shows as a silence only if the other side has the last word. If the listener replies last, there is no decision. The same holds for whales.

**Kinds.** F and S exactly as in step one. **G:** 0 leave-taking, the run contains *bye, goodbye, see you, see ya, take care, cheers* or *have a* (very, really) *good, great, nice, lovely, wonderful, fantastic, pleasant, blessed* (rest of the, your) *day, one, evening, night, afternoon, morning, weekend, week*; 1 else contains *thank you, thanks, thank*; 2 other, up to 5 words; 3 other, 6 or more. **O,** only backwards: 0 greeting, the run starts with *hello, hi, hey, good morning, afternoon, evening, day* or contains *thank you* or *thanks for calling, contacting* or *how can, may I help, assist*; 1 to 3 as G. The lists come from general knowledge.

**Strangers.** The other side is someone in the same role from the next circle of the accent, in the first of their calls that ends at least 120 s earlier or later. *From the start:* both calls start together, what lies after the listener's end is cut. This measures false alarms. *Same end:* moved so that both calls end together. This measures how much is the timing of the ritual and not the partner.

**Sample.** Each of the 14 whale dates takes one accent at random. Each of its tags takes a speaker with enough decisions and one unbroken block. No circle twice in a sample. 100 samples of 460 decisions, and 100 of three times that, which hold about as many silences as the whale table.

**Coverage.** T-1661 drops a silence if nothing is listed for ten minutes, 12 of 40 in whales. We make 30% of the pauses 1,000 s long, and then all of them.

## Rules

- **Truth gate,** for each coding, as in step one: at least 2 points, range over circles excludes 0, both halves agree, strangers from the start within 1 point with a range that includes 0.
- **Plant gate,** as in step one, on strangers from the start: 20% found in 32 of 40 on average, false alarms in 4 of 40 or fewer.
- **Notices,** as in step one. For G the kind on top must be 0 or 1.
- **Void:** no kind passes. For G this ends the study. For F and S it is a finding: broad kinds dissolve a real goodbye even with all the data.
- **Unreliable:** strangers from the start give p ≤ .05 in more than 10 of 100.
- **Sees:** notices 80 or more at the whale size. **Blind:** 50 or fewer at three times that. **Partly:** all else.
- **Defect of the full rule:** G notices 80 or more and the full rule passes 50 or fewer.
- **Coverage harms** if the 30% arm lowers G by 20 or more.
- Broad kinds are judged by F, and by S if F is void.

## We expect

After leave-taking 30 to 45% fall silent, after the rest about 1.5%. G is noticed in 95 or more, at both sizes. S in 35 to 65, then 75 to 95. F in 20 to 50, then 50 to 85. Strangers from the start in 8 or fewer. Strangers with the same end notice G in 90 or more. The full rule passes G in 70 to 95. The greeting, read backwards, is found in 90 or more. 30% long pauses change little, all long pauses leave 10 or fewer.

## What follows

- **G seen, broad kinds not:** the test finds a set phrase that is a kind of its own. T-1661's sentence about a set phrase should say so. A real one can hide in the four kinds.
- **Broad kinds seen:** the sentence stands.
- **G blind:** planted answers overstate the power.

We compute nothing new on whales. T-1661 already gives the result without the ten minute rule (p = .46).

## Checks that decide nothing

Silence of 30 and 120 s, wait of 10 s, segments as they are. Leave-taking without *cheers* and *take care*. Leave-taking and thanks as one kind. Agents or customers as listeners. Each accent left out. Twice the size, and random blocks of all speakers up to all decisions. A second program that shares no code.

## Limits known now

Calls are role-played, agents follow a script (*wrong, see the note below*), and most speakers have one partner. After *bye* the effect is likely far above one in five, so G checks the power table less than the broad kinds do.

## Rules that were only in the program

*Added 24 December 2026, after the score, at the request of @siriusfreak in review. Nothing above was changed but one mark. No result was changed.*

- **Words** are the runs of `a` to `z` and `'` that hold a letter. A hyphen splits a word: *uh-huh* becomes *uh huh* and is no yes-word, *mm-hmm* becomes *mm hmm* and still is one. In the meetings such words stay whole. Kept whole here too, F gives 72 and not 71, S 53 and not 49, G 58 at 999 draws in both cases ([output](phone-words.txt)).
- **A segment without words** (only fillers or marks) is dropped before segments are joined, so it does not bridge a gap. Joined first, the reviewer gets 35,603 decisions and 774 silences.
- **"Rest of the, your"** in the list means *rest of the* or *rest of your* before the word for the time of day.
- **The end of a call** is the end of its last run with words. The next call's clock starts 300 s (or 1,000 s) after that, so the pause that is heard also holds the silence at the start of the next recording.
- **Drawing a sample.** Dates are filled from the one with the largest tag down. The accent is drawn with replacement. Three times the size means the 14 whale dates three times over.
- **The next circle** for strangers follows the order of one speaker code of each circle, the one the program happens to keep as its root. Ordered by the smallest code, the reviewer gets 78 and not 83 for strangers with the same end.
- **Not a script.** The data card calls the talk spontaneous and says it is not read or scripted. Our line on scripted agents was wrong.
