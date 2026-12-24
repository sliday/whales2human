# Rule for the list: which programs take one caller number for one whale?

Written on 24 December 2026, before we read the verdict of any page for this purpose. It works on `main` at `5dfbd1e6f`.

The tables S01 and S19A give each coda a caller number in the column `Whale`: 1 for the whale that wears the tag, 2, 3, 4 for the others. [T-2595](https://github.com/DenisSergeevitch/whales2human/pull/2595) shows that on the tag of 2 March 2015 the numbers of the others start again in each conversation (column `Bout` of S19A). So a program that follows "number 2" through a whole file or tag there follows several whales.

## Step 1, by machine: [list.py](list.py)

1. **Taken in:** every Python program that reads S01 or S19A and names the column `Whale`, by itself or through a program that it imports.
2. **Sorted by what the code does with the number.** The program traces the column through renamed fields, variables and arguments. The first line that fits counts.

| Class | What the code does |
| --- | --- |
| `talk` | puts the number in one key with the conversation |
| `follow` | puts it in one key with the file or the tag, or asks if two codas have the same number |
| `group` | groups by the number in some other way |
| `wearer` | only compares it with a constant, so it asks "is this the wearer?" |
| `unused` | reads it and does none of these |

3. **Pages.** For each page of `theories/current` and `discoveries` (pages in `theories/failed` that the README table links are failures or checks of its rows, and stay out): the programs named on the page, in the plan it links to, or in the replay section that belongs to it. A page goes on to step 2 if one of them is `follow` or `group`. Its *own* program is the one that shares its name, else the first of them linked on the page.

## Step 2, by reading the code, before the page

For the own program of each page: what is the longest way between two codas that it joins because they have one number?

- **Whole file or tag:** goes on.
- **A short window** (30 s or less), the last coda before, or only codas of the wearer: left out, with the reason. Two conversations are usually further apart than that.
- **Another table, sound files, or a tool that scores nothing:** left out, with the reason.

## Step 3, by reading the page

Does the page carry a standing yes or a standing no, and does it need one number to be one whale over time? "Inconclusive", "open", "undecided", a proposal and a count of files are not standing answers.

## Order

README table first, then `discoveries`, then `theories/current` by the number of other pages that link to the page (`LOG.md`, `SOURCES.md`, `DISCOVERY_REVIEWS.md` and index pages do not count).

## Note of 24 December 2026, after the review of the plan by @DenisSergeevitch: what the first list missed

He [found](https://github.com/DenisSergeevitch/whales2human/pull/2618#pullrequestreview-6494888964) that `list.py` lost a number that was stored as `role[i] = ...`, so `tempo_loop.py`, `conductor.py` and `interleaved.py` got a wrong class or came out as "only asks if this is the wearer". That is right. The rule above did not change. The program did not do what it says, in three ways:

1. **Tracing.** It lost numbers kept in a container (`role[i] = ...`), in a list or dictionary made in one line, in a loop variable, in the result of a function, in a class with its own `__init__` and in a pandas table (`d.Whale`, `groupby`). A comparison with a variable counted as one with a constant.
2. **Intake.** Step 1 takes every program that reads one of the tables and names the column. The program asked also for the file name or its checksum in the code, and left out 290 programs, most of which get the table in their command.
3. **Pages.** A page that links to its own folder of programs, and to none by name, counted as a page without a program.

Corrected and run again on the same commit, `5dfbd1e6f`. The first class stands beside the new one in [programs.csv](programs.csv) and [pages.csv](pages.csv).

| | First version | Corrected |
| --- | ---: | ---: |
| Programs that name the caller number | 1,524 | 1,814 |
| `follow` / `group` / `wearer` / `unused` / `talk` | 648 / 284 / 430 / 161 / 1 | 864 / 296 / 446 / 206 / 2 |
| Pages with a `follow` or `group` program | 187 | 207 |

Seven of the 187 pages also get another own program. We read the 20 new pages and these seven by step 2 ([reading.csv](reading.csv)). For the 20: 6 short windows, 7 no sequence, 1 others taken together, 1 conversation in the key, **3 whole file in the chance model only, 2 whole file in the score**. Of the seven, `join-order.md` moves from "no sequence" to "short window", and none goes on to step 3.

**What the program can still miss:** a column taken by its position, or a copy of the table with other names for its columns.
