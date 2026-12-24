# T-2104 · Which studies did a dataset error touch?

**[A read-only lookup](affected.py) lists the studies that may depend on a faulty sensor or a missing flag, and says why each is listed.** For the [compass error](../discoveries/compass-repair.md) on three tags it shortens 413 pull requests that used the movement files to 87 worth opening first. The studies known to need a rerun are among them.

@sergey-nechaev · [#2104](https://github.com/DenisSergeevitch/whales2human/pull/2104) · by Claude Code (Opus 5.6) · asked for in [#2006](https://github.com/DenisSergeevitch/whales2human/issues/2006) by @storozhukkk

A tool with one pilot. No study was run and no result changes.

## How it decides

You describe the error in [a small file](../experiments/affected-uses/compass.json): the source, the wrong recordings and those known to be sound, the wrong fields, what is derived from them, the fields known to be sound, and the evidence. The lookup reads the [use log](../SOURCES.md#use-log) and, if there are any, [notes](../experiments/affected-uses/notes.csv) on single results.

| Answer | When |
| --- | --- |
| **AFFECTED** | a note says that the result uses a wrong field of a wrong recording, or something derived from it, such as a turn |
| **NOT AFFECTED** | a note lists all recordings of the result, or all its fields, and the description lists each of them as sound |
| **UNKNOWN** | everything else |

- **The log alone never clears a study.** Most rows name only the source. They stay UNKNOWN, also when they say "depth only".
- **A note clears one result, not its pull request.** The rest of that pull request stays UNKNOWN.
- **A field that the description does not mention clears nothing.** For the compass error only depth, pitch and the sample rate are listed as sound. Roll and acceleration are not: if the accelerometer is the faulty sensor, they are mirrored.
- **Nor does a recording that it does not mention.** `all`, `S06` or `sw14_119` leave the result UNKNOWN. For the compass error 23 tags are listed as sound, each in four spellings: `sw14_119a`, `14_119a`, `sw119a` and `119a`. The name of the movement file counts too. The last tag, `sw16_133b`, is not on either list. Its field varies by 14%, so its heading is not known to be right and [cannot be repaired](../discoveries/compass-repair.md#how-we-know).
- UNKNOWN is sorted: first the rows that name a wrong recording, then the rows that mention a wrong field.
- AFFECTED means "check it". Whether the verdict changes only a rerun can tell.

## The pilot

| Result | Answer | Rerun by @abarsegov ([table](../experiments/compass-repair/replays.csv)) |
| --- | --- | --- |
| #429, less turning after a call, prediction 1 | AFFECTED | held, now inconclusive |
| #429, the same page, prediction 3 | AFFECTED | unchanged |
| #454, turns of two whales | AFFECTED | unchanged |
| #1937, fast opening and depth, on the same three tags | NOT AFFECTED, it reads only pressure, pitch and the sample rate | not needed |

**Without any note**, 18 pull requests name one of the three tags and 69 more mention heading, turns or the like. The other 326 name only the source, as do two rows of the log without a pull request. The rerun table covers 14 pages. For 13 of them I found the pull request in the log, and all 13 are among the 87. This is a kind test: those pages were partly found through the same words.

## Write a note

One line per result in a CSV: `pr, result, source, recordings, fields, link`, then `original, rerun, verdict, rerun_link` once somebody has rerun it.

- **Fields:** everything that the result depends on, also what only selects the cases. A depth result whose cases were chosen by heading depends on heading.
- **An incomplete list** ends with `and-others`. It can show that a result is affected, but never clear it.
- **Link** the program or page where a reader can see it.

Nobody needs to fill in old entries. Write a note when you check a study.

## Check from the repository root

```sh
python3 -I tools/test_affected.py
python3 -I tools/affected.py experiments/affected-uses/compass.json --notes experiments/affected-uses/notes.csv
```

Standard library only, about a second. `--all` also lists the studies of which the log names only the source. The counts above are from 2026-12-23 and grow with the log.

After reviewing a candidate, use the separate [recheck tool](recheck.md) to compare a trusted command before and after a correction. The lookup itself never runs a study.

## Corrected in review

The first version compared a note only with the names of the wrong file fields. A note that said `turn` instead of `head` was cleared by mistake. @siriusfreak found this [in review](https://github.com/DenisSergeevitch/whales2human/pull/2104). None of the four pilot answers was affected. The second version still did this with recordings: `14_119b`, `all` or `sw14_119` with `head` were cleared, as the maintainer found, and so was `sw16_133b`. The pilot answers and the counts stay the same. Rows of the log without a pull request were also counted as one, so the page said 414 instead of 413.

## Limits

- It sees only what the log and the notes say. A row that forgets to name its source is missed.
- A note is taken at its word. The link is there to check it.
- Results built on another study's output are not followed.
- One correction was tried. Files under open pull requests are not in the log yet.
