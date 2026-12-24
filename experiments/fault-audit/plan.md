# Plan: which published results read a sensor fault as depth?

@sergey-nechaev with Claude Code (Opus 5.6) · 23 December 2026 · written before any run of the audit below

## Question

[#1927](https://github.com/DenisSergeevitch/whales2human/pull/1927) lists 33 faults in the depth records of [S06](../../SOURCES.md#s06-depth-and-posture). Ten of them look like dives below 200 m. Which programs on `main` give another output once the faults are mended, and does the verdict of any study change? This is a check of our records. It says nothing new about whales.

## Already seen

Exploratory. [#1871](https://github.com/DenisSergeevitch/whales2human/pull/1871) ran 21 studies with one tag, 133b, smoothed. Eight changed a number, none its verdict. T-1653 and T-1630 are corrected in [#1992](https://github.com/DenisSergeevitch/whales2human/pull/1992). In dive-depth (#428) one dive of 114a decides between "inconclusive" and "supported". The authors of #1917, #1918 and #1928 compared their windows with the list and saw no change. I have counted the programs and read their published commands. I have not run any of them with all faults mended.

## Which programs

All at `main` commit `4ba6d7d26`.

1. A program **reads depth** if its text holds `loadmat`, the variable `p`, and `prh` or `S06`. There are 423. With every program that imports one of these, 698.
2. A **command** is any line in a code block of our Markdown pages that starts one of the 698. There are 818, for 564 programs. Shell variables set in the same block are filled in. Every folder of inputs is replaced by one local folder that holds S06, S01, S19A, S429C and the smaller tables we have, under the names the commands use.
3. A program without a command is not run. It is counted and named.

## Runs

Each command runs in a copy of the repository without network and without write access outside its own folder, for at most two minutes, twice:

- **raw**, pressure as recorded,
- **mended**, where `loadmat` returns `p` with each fault replaced by a straight line, one second wider on both sides. The rule for a fault is that of [#1927](https://github.com/DenisSergeevitch/whales2human/pull/1927), unchanged. Nothing else in the file changes. Checksums still see the original file.

A log records which S06 files each run opened. A command counts as **tested** if both runs end without an error and opened at least one file that has a fault. A command that ends the same way with the error code its program uses for a failed test counts too, if it printed its result. All others are listed with the reason: input missing, time, error, or no faulty file opened.

## What counts as a change

- **Output differs.** The two outputs differ after times, paths and warnings are removed. Then the raw command runs a second time. If the two raw outputs differ from each other, the program is random and I compare by hand.
- **Published number.** For each program that differs I look for the number on its page. If the raw run does not give the published number, I say so and draw no conclusion from it.
- **Verdict.** A verdict changes only if the study's own written rule gives another answer on the mended numbers, such as a gate passed or failed or a p value on the other side of its limit. I read each page for that rule. I do not judge by eye whether an effect "looks" different.

I report every program whose output differs, also when only the last digit moves. If a verdict changes I tell the owner in the PR of the study, and I do not edit the verdict on their page.

## Guess

Of the tested programs at most one in five gives another output, and the verdict changes in at most two studies besides dive-depth. If more change, the guess failed, and it is reported so.

## Second round, added on 24 December 2026

The first round ran every command alone. After a [review by @egbred](https://github.com/DenisSergeevitch/whales2human/pull/2032#issuecomment-8005301941) every block runs in its own order, with one output folder for the block and with its `<`, `>`, `>>`, `|` and `tee`. The rules above stay. One is new: a command also counts as tested if it reads the output of an earlier command of its block that opened a file with a fault. This note was written while the second round ran, and I had seen its first results.

## Not covered

Programs that need inputs I lack, such as sound. Programs that read depth from a table made earlier from S06: such tables stay as they are, and I list the ones I meet. Other tag collections. Slow drift, skipped seconds and small steps, which the list does not hold. Same output does not show that a study is right.
