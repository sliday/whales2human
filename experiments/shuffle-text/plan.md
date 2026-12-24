# Plan · Can a reader tell from the page what the shuffle kept fixed?

2026-12-24 · @makifag with Claude Opus 5.6 (Claude Code) · Committed before any drawn page or program was opened. An audit of our records. No whale data.

## Why

A p-value from a shuffle means nothing without two facts: **what was moved** and **inside which blocks** (date, recording, voice, class). My page [T-2103](../../theories/current/reply-power.md) did not give the blocks of the twenty tests it rates. An independent recount built from its text found a planted effect in 44 of 60 worlds for one test, where the test's own controls find 12. Looser blocks explain most of that gap. [T-1509](../plan-gaps/README.md) found rules missing in four of seven recounts and claims no rate. Here one kind of rule is looked at in a drawn sample, and the text is compared with the program.

## Pages

State of the project: 2b439df1c. A page counts if it lies in `theories/current`, `theories/failed` or `discoveries`, uses a word for shuffling, permuting or rotating, and has a program in `experiments/` that uses one too. [draw.py](draw.py) orders them by a hash and keeps one page for each author of the page's first commit. My own pages and the 20 of T-2460 are left out. **The first 24 that qualify are read.** A page does not qualify if no p-value, limit or verdict on it comes from such a control (for example, if a sound is rotated or exact counting replaces the draws). Skipped pages are listed with the reason.

## Reading

For each page the control nearest to its headline is taken. If there are several, it is the one that the verdict names first.

| Fact | Question |
| --- | --- |
| Moved | Does the text say what changes places: the cue, the label, the reply, the row of times? |
| Blocks | Does the text say inside what it moves, or that it moves over everything? |

Each fact is marked by the first place that states it: **page**, **plan** (or the replay guide or another document that the page links), or **program only**. Then the program is read:

- **agrees**: it does what the text says.
- **finer**: it has a block or a condition that no text mentions.
- **contradicts**: it does something else than the text says.

Every mark has a quote and a program line. Only what decides which rows can change places counts. Seeds, the number of draws and ties do not.

## Predictions

1. The page alone gives both facts in at least 60% of cases.
2. Page and linked documents together give both in at least 85%.
3. The program contradicts the text in at most 2 of 24.
4. In at least 4 of 24 the program is finer than every text.

For a page that is contradicted or finer, I say what the difference would do if it can be told by reading. Nothing is rerun, unless a program takes under two minutes on files that I already have.

## Limits set in advance

One reader, a language model, which expects gaps. The word filter misses controls under other names, such as decoys or wrong partners. A gap in the text does not make a result wrong.

## Added on 24 December, after the reading and before any run

One drawn study, [T-1038](../../theories/failed/buzz-time-direction.md), rotates its control cue the other way than its plan says. I left open what that does. This plan allowed a rerun only on files that I already had. I now fetch the one file that the study names, from the address in our ledger and with its checksum, and answer three questions with the study's own functions. The model, the rows and the fits do not change.

1. How often is the next scored row of a recipient exactly one minute later? Only there is the borrowed buzz a fresher one.
2. What error does the control have when each row gets the buzz of the row **before**, as the plan reads?
3. What error does it have over all circular offsets within a recipient, the same offset number for every recipient?

The published errors are 37.204 m (both histories), 37.263 m (with the past buzz) and 37.203 m (with the rotated buzz). They must come out first.

**Prediction:** the control turned the planned way also lies within 0.1 m of 37.204, and the past buzz still does not beat it. If the past buzz does beat it, the page's sentence that the past cue loses to the rotated cue depends on the direction. The verdict cannot change, because it needs an error 5% lower.
