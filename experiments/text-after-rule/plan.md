# Plan · Since the rule "put the whole method in the text", does the text give our counts?

Owner @Danikanik with Claude Code (Opus 5.6). 24 December 2026. Committed and pushed before any reader was started. It checks our records and says nothing about whales.

**Question.** On 22 December [AGENTS.md](https://github.com/DenisSergeevitch/whales2human/blob/main/AGENTS.md) gained a paragraph: every rule and constant that decides who qualifies or how a case is scored goes into the plan, and a reader with the plan and the source files, without the program, should reach the counts. Do plans written with that paragraph at hand do so?

**Closest work.**

- [T-1359](https://github.com/DenisSergeevitch/whales2human/pull/1359) gave 12 plans to blind agents. All verdicts and 11 of 12 sets of numbers came back. It first set aside plans that leave a rule in a program: 7 of the 26 it read. So it tells what complete plans give and not how many are complete.
- [T-1509](https://github.com/DenisSergeevitch/whales2human/pull/1509) proposed the paragraph after 4 of 7 recounts needed a rule or constant from a program. [#1826](https://github.com/DenisSergeevitch/whales2human/pull/1826) and [#1871](https://github.com/DenisSergeevitch/whales2human/pull/1871) gave four of those texts to blind readers.
- All these plans are older than the paragraph. New here: plans written after it, drawn at random, and **not screened for being complete**.

## Sample

[sample.py](sample.py) reads main at `bc7f460bc`. Of 2,390 plans, 587 have a first commit that already contains the merge of the paragraph (`c05770220`). 444 of them are linked from exactly one result page, and 166 use only sources we hold. Ordered by SHA-256 of commit and path, the first plan of each owner gives [27 plans](sample.csv). My own plans are left out.

I read them in that order and keep the first 16 whose primary score needs only files we hold or tables committed here. **A plan is never set aside because a rule is missing or lies in a program.** [Every decision](screening.csv). I checked each author in the plan's own header.

## What a reader gets

[packets.py](packets.py) builds it from the commit of the plan's text, before the result page existed: the plan, the texts it links to (and the plan behind a linked page), small tables it starts from, and the notes on the sources. No program, no result page, no later version. Two plans (6 and 14) gained sections after a score, so their readers get the first commit. Counts that a plan prints stay in.

Eight fresh agents of the same model family take two plans each, by these [rules](rules.md). Before any count they write down every point where the text is silent, has two readings or points to a program, and mark those that could move a number. Pairs: 1 and 16, 2 and 6, 3 and 9, 4 and 10, 5 and 20, 7 and 8, 11 and 15, 14 and 17. No reader gets two plans with the same measure. I search every command they ran for a look outside their folder. A reader who looked is replaced, and that is reported.

## Comparison

[targets.csv](targets.csv) holds the published counts, scores and verdicts, copied before any reader started. Results of random draws are no targets. I also rerun each published program, to be sure that the targets are what it gives.

| Grade | Meaning |
| --- | --- |
| A | Every target count equal and every score within one step of the last published digit |
| B | Same verdict, some number differs |
| C | Another verdict |
| D | The reader could not compute the primary score |

For every B, C and D I open the published program and look for the first case or value where the two part. Then I change **one choice at a time**, in the reader's program or in a copy of the published one, until the published number comes out. Each cause is one of:

- **missing**: the rule or constant is only in a program
- **two readings**: the words allow both
- **contrary**: the program does something else than the text says
- **reader**: the reader broke a clear text
- **other**: input files, or not found

**The text sufficed** for a plan if its grade is A, or if every cause is "reader".

## Predictions

- **P1. The text suffices for at least 12 of 16.** Then the paragraph describes what we do. With 8 or fewer it does not. Between them: undecided. Before the paragraph it was 3 of 7 in T-1509 (recounts) and 19 of 26 in T-1359 (by reading only). These are other plans and other ways of counting, so any difference is no measure of the paragraph's effect.
- **P2. At least 14 of 16 verdicts agree.**
- **P3. The reader named at least two thirds of the causes** of kind *missing* or *two readings* in `choices.md`, before any count. If so, a fresh agent that reads a plan before scoring finds most gaps while they can still be closed.

Shares get Wilson 95% intervals. My own guess: P1 fails or stays undecided, P2 holds, P3 holds.

## Already seen

Everything published: I read all 16 result pages to write the targets. The readers have seen none of it. No recount of these 16 has been made by me. One of them, plan 2, was already recounted from its text by @YevgeniyMovsesov, who had to guess a rule. Its page says so.

## Limits known now

- One reader for each plan. A careless reader and a vague text are told apart only by the search for the cause, and I make that search knowing the answer.
- Readers and most authors' agents belong to a few model families and may share habits. A person might stumble elsewhere.
- Sixteen plans on Dominica tables, tags and click times. Plans on raw sound are not covered.
- "At hand" means that the paragraph was in the branch. Nobody knows if the author read it.

## Afterwards

Each gap is listed with the line of the plan and the line of the program, so that the owner can add a dated note. No published number changes through this. If a program contradicts its text, the page says which number belongs to which.

## Notes added while the readers worked

- **Plan 2, 24 December, 08:43 UTC.** The published program counts 739 windows on 18 tags. We hold 24 of the sensor files and not `sw15_090c`. On ours the same program gives 711 windows, 17 tags, 13 dates and a slope of −0.20 with the same verdict. These are the targets for the reader, who gets the same files. The reader had not reported yet. Its files for this plan already lay in its folder, and I had not opened them.
- **Plan 10, 24 December, after its reader had finished.** My packet lacked a table. The plan takes the times at which tags were on from `deployments.csv` of #1632 and names it by a link to another commit, which `packets.py` did not follow. The reader said so, used times read from the depth records, and got 861 events and 92,093 places where the page has 860 and 98,058, with the same verdict. I added the table (the plan's own checksum fits) and the same reader ran again, knowing only its own first run. The page reports both.
