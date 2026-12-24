# Plan: which published results count hours after the tag had come off the whale?

@sergey-nechaev with Claude Code (Opus 5.6) · 24 December 2026 · written before any program on `main` was run on the shortened records

## Question

The 27 records of [S06](../../SOURCES.md#s06-depth-and-posture) last 253.1 hours. In 25 of them the tag came off the whale and went on recording, for 58.8 hours in all, 23% of the time ([times](../behaviour-labels/deployments.csv), T-1632). A tag adrift rises slowly without turning, then lies in the waves and hears whales. A program that does not know this can take it for a slow, quiet or resting whale. Which published results change when these hours are left out, and does the verdict of any study change? This is a check of our records. It says nothing new about whales.

## Already seen

Exploratory. Every recording was used before.

- [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) by @boris-timofeenko cut 16 of the 27 records and ran 24 programs of their own again. No main verdict changed. They had "not checked the pages of others". This audit does, for all 25 tags.
- Many studies already cut some records at the release times of W02 or their own. I have not listed them.
- I ran the programs of three open pull requests on shortened records. In #2074 the main score fell from +0.056 to −0.021. #1606 and #2042 kept their verdicts.
- From the audit of sensor faults ([#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032)) I know which programs run here and what they print on the whole records.

## The times

`off_whale_s` of the T-1632 table, in seconds from the start of the record. 061a and 078b end on the whale and are not cut. Before this plan I checked the other 25 in two ways.

1. **A second rule.** Go back from the last arrival at the surface, 10 s at a time, as long as the depth falls at 0.08 to 0.45 m/s, the direction of gravity in the tag stays within 25 degrees of its mean over the last minute of the rise, and nine tenths of the samples of each 10 s lie within 12 degrees of their median. An arrival is the last 10 s with a median depth over 5 m. The faults of 133b at 20,461 s and of 134a at 25,077 s are passed over. For 17 tags that came off below the surface this start of the still rise lies 47 to 117 s after the time in the table, which has a margin of 30 s. Six tags came off at the surface, and there the rule says nothing.
2. **Clicks.** [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) lists the clicks of the wearer for 23 of the 25. Our sw16_134a is called `sw16_134ad` there. None has a click more than 100 s after the time in the table, and 18 have their last one within 100 s of it or in the 11 minutes before.

**Two times are changed.** On sw16_115b and sw16_134a the still rise starts 342 and 346 s after the time in the table. In between the depth falls at 1.0 to 1.4 m/s, which is a whale swimming up. I use **3,220 s** for 115b and **13,510 s** for 134a, the start of the still rise less 30 s.

## Which programs

All at `main` commit `9973cf3e2`.

1. A program **reads a record** if its text holds `loadmat` and either `prh` or `S06`. There are 471. With every program that imports one of these, 751.
2. A **command** is any line in a code block of our Markdown pages that starts one of the 751. There are 868, of 609 programs, in 445 blocks on 112 pages. Shell variables set in the same block are filled in. Every folder of inputs is replaced by one local folder that holds S06, S01, S19A, S429C and the smaller tables I have, under the names the commands use.
3. A program without a command is not run. It is counted.

## Runs

Each block runs in its own order in a copy of the repository, without network and without write access outside its own folder, with at most two minutes for a command. It runs twice.

- **Whole.** The inputs as published.
- **Cut.** Every array of a `prh` file that is as long as `p` ends at the off time. In the tables of S01 and S19A and in the click list of S429C the rows of that tag from that time on are left out. These are 61 calls of sw14_106a, 27 of them given to the wearer, 6 calls of sw16_133b, and 965 clicks. The clock of S01 on sw16_133a runs 7,446.3 s ahead (#79), so there the limit is later by that much. Nothing else changes. A program that checks an input by its SHA-256 gets the sum of the original file.

A command counts as **tested** if both runs end and open at least one of the 25 records. A command that ends both times with the error code its program uses for a failed test counts too. If only the cut run stops with an error, I name the program.

**Note, 24 December, after 114 of the 445 blocks.** Two things came up. Rows that are missing in a table shift the row numbers that many programs print, so an output can differ without any other result. And the 61 calls after the tag of 106a had come off are real calls, even if its wearer did not make them. So a command that differs also runs a third way, with `inside.py`: the records end at the same times and all tables stay whole. I report both. A study whose result changes only through the tables is listed apart. That first run ended early and was started again with this change.

## What counts as a change

- **Output differs.** The printed lines or the files differ, with numbers taken to nine digits. If so, the whole run is repeated. Lines that differ between the two whole runs are random and do not count.
- **To be read.** I read a command next to its page if a number changes its sign, a p value or a chance crosses .01, .05 or .1, or a printed word changes. A program that draws at random gets other draws when the records are shorter, so its p values move a little without any cause in the data.
- **Verdict.** A verdict changes only if the study's own written rule gives another answer on the cut records. I read the page for that rule. If a page has no rule, the main number counts as changed when it changes its sign or its p value crosses .05. I do not judge by eye whether an effect looks different.
- **Sentence.** If the verdict stays but a sentence of the page is no longer true, I list the sentence.

For each verdict that changes I do two more things. I repeat it with a second program that ends the arrays inside `loadmat` and leaves all tables whole. And I look for what in the lost hours made the difference. Then I tell the owner in the pull request of the study. The verdict on their page is theirs to edit.

## Guess

Of the tested programs at least half give another output, and between two and six studies change their verdict. If fewer or more do, the guess failed, and it is reported so.

If no verdict changes, that is the result, and the table shows for which programs it was tested.

## Not covered

- **The start of seven records**, 6.6 hours before the tag was on a whale. No call or click is listed there. Leaving it out would shift the clock of the record against every table. I only count the programs that open one of the seven.
- Programs that need inputs I lack, such as sound.
- Tables made earlier from S06, such as the behaviour labels. They stay as they are. So do the tables of S58B, which give dates and not seconds, and the workbook of S81A.
- Tag collections other than S06, which have their own release times.
- The nine tags that moved on the whale (T-1632) and the sensor faults (#2032). Each audit makes one change at a time.

A result that stays the same is not thereby right.

## Note after the runs

**24 December 2026, after a [review](https://github.com/DenisSergeevitch/whales2human/pull/2403#pullrequestreview-6493785579).** Nothing above was changed. S429C also holds a record named `sw16_134a`. That is a male off Norway, not our tag, and it is not cut. Ours is `sw16_134ad`, as the plan says: the depths beside its 16,025 clicks follow the pressure of our 134a (r = .9995 with its clock moved by 5 s, against r = .09 for the other record). Its last click, at 13,189.7 s, lies 4 s before the time in the table and 320 s before 13,510 s. If the Norwegian record is taken for it, 5,546 clicks seem to come after 13,510 s, and 17 tags instead of 18 have their last click near the time in the table.
