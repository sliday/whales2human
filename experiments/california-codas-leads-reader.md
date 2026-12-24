# The fresh reader of the second look

A model-assisted, exploratory look. No person has listened. Copied on 22 December 2026 from the saved log of the session, after the [review of #1686](https://github.com/DenisSergeevitch/whales2human/pull/1686) asked for it. Nothing was judged again.

- **Model:** `claude-opus-5-6`, as the log names it on every reply, in Claude Code 2.1.355 at effort "medium". The log holds no temperature or random seed, so the marks cannot be reproduced exactly.
- **When:** 22 December 2026, 18:54 to 18:55 UTC, one pass, before the key was opened.
- **Not independent:** the same model built the sheets, in another session. The reader's context also held our general working notes for this project, with nothing about these clips.
- **What it opened, by the log:** the marking rule, then sheets 1 to 18 in order, each once. Its only other step was to write the marks.
- **Order of items:** 1 to 54, three a sheet, shuffled with seed 1507 by [california_second_look.py](california_second_look.py). [What each number was](california-codas-leads-items.csv) was not in its folder.
- **Marks:** [all 54 with its reasons](california-codas-leads-marks.csv), as it wrote them.

## Prompt
The folder name is shortened, the rest is complete.

> You are a blind judge of underwater sound pictures. Folder: FOLDER . Read RULE.md there, then view all 18 pictures sheet01.png to sheet18.png with the Read tool (three numbered items each, 54 items in all).
>
> For every item decide by the rule in RULE.md: coda, unsure or no. Work from the pictures only. Do not open, list or search for any other file or folder, do not use the web, and do not start other agents: anything else would break the blinding. If you notice that some items look artificial or recognisable, still mark them by the rule and tell me which.
>
> Write FOLDER/marks.csv with the header `number,mark,reason` (reason: up to 12 words, no commas), one line per item, every number 1 to 54 once.
>
> Then report: how many of each mark, the numbers marked coda, in which coda items you see a second row at another height that also looks like a coda, any items that looked artificial, and what limited your judgement. Under 200 words.

## Marking rule it read (RULE.md)
> Sound was recorded in the open ocean by two hydrophones hanging one above the other. Each sheet shows three numbered items. In each:
> - top left: spectrogram, seconds from the start of the marked stretch; two vertical lines mark the stretch.
> - bottom left: detected clicks. Height is the arrival delay between the hydrophones (clicks of one still animal share one height), size is loudness, colour is the share of energy above 12 kHz (dark low, yellow high). The short red bar on the left edge shows the height of the row to judge.
> - top right: the same for ten seconds before and after.
> - bottom right: waveforms of the row's clicks, first on top.
>
> Question for each item: is the marked row a sperm whale coda (a short, separate, patterned series of at least four similar clicks from one animal)?
> - **coda**: at least four similar clicks in one row at one height, standing apart from other clicks at that height, not a piece of a longer train, not inside a dolphin train.
> - **no**: chance mixture, piece of a train, dolphins, noise, or nothing there.
> - **unsure**: otherwise.
> The marked places hold an unknown mix of codas and other things. Do not assume any share. Some items are cut by the edge of the recording.
> Judge each item by itself, from the pictures only.

## What it reported besides the marks

- **A second row that also looks like a coda:** clear in items 32 and 4, partial in 29, 31 and 49, and in the unsure item 25. The key shows that 4, 25, 31 and 32 are real codas with a planted surface copy and 29 is one without. **Item 49 is the only lead, clip 328:** "about ±1.5 ms".
- **Artificial or recognisable:** "none clearly artificial", but "many codas share one pattern, four clicks about 0.3 s apart" (1, 4, 5, 12, 29, 30, 32, 54). All eight are real codas put in, so the pattern could have helped it.
- **Limits it named:** chance rows in dense clutter, a possible masked fourth click in 33, 34 and 50, times read by eye, one pass, and even rows (15, 47) that are hard to tell from short pieces of ordinary click trains.

## The builder's marks
The rule also asked the session that built the sheets to mark them before opening the key. It knew the gaps of the leads, so its marks decide nothing: coda for 5 of 9 leads (99, 132, 181, 223, 328), 11 of 18 real codas and none of the 27 rejected runs and empty places.

## The sheets
Not in the repository (9 MB). A rebuild after the review gave all 18 byte for byte (Python 3.12, numpy 2.3.5, scipy 1.16.3, matplotlib 3.11.2). SHA-256:

```text
9d1e4a0a84b15c40cc8349811ec822f1795baf515d8efa4f379ee7859ae0bac2  sheet01.png
26e4be78706bb0f0c4219aed35ff968d20e6c9befb7d132d9e31953e45a46faa  sheet02.png
9cf2a3e9c6fa6e47e3b602496a29ad1722a32d02dd89e2c05cd1b44a02a55abb  sheet03.png
7b2a18423c1179f7bc5450ed5ac562643a736c8b6da2df65ca1917f6dfa7bc10  sheet04.png
7f05394c9d51c5e3c1fc83290d590391facc938ec37eb8ed71daca6452fd2064  sheet05.png
e745feaac3f4d1165280275cea47b16527d313fab587f8ee504905b8d430e889  sheet06.png
55dba0020326638b1413bf105e9eca2c7cb9cae759ffc4f0f751cc273280c825  sheet07.png
56b7680f08ffc6bb32b4823e82a677cb121883ffb4cc0ba448207d87ab42495f  sheet08.png
075385f6966ccd129f96b5e0f0b2b4315c05811284e066447e2d50ccb143c93b  sheet09.png
0aa19da4b48c60120309cd52a2f57d76059a843b802018333582fa056ba00550  sheet10.png
108274a4ca6b07a0d82dd0185d83502a79c113a906e908c3f1e53a79b1b092cf  sheet11.png
8cc7baed022571f4233a2b3cac535889709894c69aa2d7251eb3628b836a3643  sheet12.png
6081f3836037d6bff4b0312e71971a4a3bdf75d4c3876b8d134d47c05ae555d6  sheet13.png
dcde89c38a65083b947b1a9cede2751c24bcca0f9a3c32c896fe5649695a0b0e  sheet14.png
46457eb1ec392e86a47e7b53367bf70dcdb2c84dfe0b73338defa7ef03ef9af9  sheet15.png
f5217dafb8d426b7e826d63e0129c65cdbcf3cd923c59186b4ddaae5e99d03ac  sheet16.png
067a1418367e1c589bc15b2f5a3725bec3d0d01eed8501468db4ce564c3ab154  sheet17.png
c63764e5e17490c4fa5a096ca22e0f558d505010cbdf69abf83ef91dad2d8c87  sheet18.png
```
