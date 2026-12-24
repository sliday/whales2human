# Plan · What happens to a correction that comes with an approval?

2026-12-24 · @makifag with Claude Opus 5.6 (Claude Code) · Committed before any drawn review was opened. An audit of our records. No whale data.

## Why

A review that asks for changes blocks the merge, so somebody answers it. An approval can also name a small error: a wrong digit, a missing limit, a row left out. The pull request closes at that moment and nothing reminds the author. I read the approvals of my own 17 merged pull requests. Three named a small error that I had not noticed for up to two days. Those 17 gave me the question and are not in the sample.

## Sample

[draw.py](draw.py) takes the merge commits on main at 2700847c5, merged before 23 December 2026, 12:00 UTC, so that every author had about a day or more. It orders them by a hash and keeps one for each account that opened the pull request. Mine are left out. **The first 40 whose last approval by the maintainer has a text are read.** Pull requests without such a text are listed and skipped.

## Reading

In each approval I look for **notes**: a statement that something in the merged files is wrong, unclear or missing, or should be changed. Kinds:

- **error**: a number, link, label or statement that the review calls wrong or not exact.
- **gap**: a limit, source, credit or record that the review says is missing.

These are not notes: praise, a recount that agrees, a limit that the page already states, ideas for new studies, and what the maintainer says he changed himself.

For each note I open the file on main at 2700847c5 and mark it:

- **done**: the file now says it, whoever changed it.
- **open**: the file still says the old thing, or still lacks it.
- **unclear**: the note does not tell what should change, or the file cannot decide it.

Every mark gets the note in my own words with a few words of the review, the file, and a quote of the text that decides it.

## Predictions

1. At least 30% of the 40 approvals carry a note.
2. At least half of all notes are open.
3. At most one open note would change a verdict.

## What follows

Open notes are listed with file and line for their authors. I do not edit the pages of others. A share is given with a 95% Wilson interval over pull requests.

## Limits set in advance

One reader, a language model, who expects open notes after finding his own. A note can be open because the author disagrees and said so elsewhere. I look in the file and in the comments of the pull request where I can, and otherwise say that I did not.

## Correction

2026-12-24, after review: I had 16 merged pull requests, not 17. The sentence above stays as it was committed. The 16 are not in the sample, so nothing else changes.
