# Plan: which published results change with the three compass records repaired?

@sergey-nechaev with Claude Code (Opus 5.6) · 23 December 2026 · written before any run below

## Question

[Three tags](../../discoveries/compass-repair.md) (`sw14_106b`, `sw14_114b`, `sw14_119b`) have a wrong sign on one compass axis, found by @abarsegov (#1613). 14 programs were run again there and one verdict changed. "About 40 more programs and recounts name one of the three tags and read a heading. We did not run them." Here they are run. This checks our records and says nothing new about whales.

## Already seen

The 14 reruns of [replays.csv](../compass-repair/replays.csv). The raw outputs of all commands below, from my audit of depth faults ([#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032)). No command has been run with a repaired compass by me.

## Which programs

All at `main` commit `4ba6d7d26`. From the 818 published commands of the programs that read S06 depth (list and rules in #2032) I keep those whose program, or a program that it imports, has `'head'`, `'M'` or `'Mw'` in quotes: **264 commands of 176 programs**. Programs without a published command are counted and not run. 36 programs hold one of these names and a `loadmat` but are not in the list of commands.

## Runs

Each command runs in a copy of the repository, without network and without write access outside its own folder, for at most ten minutes:

- **raw**, the files as published,
- **repaired**, where `loadmat` returns `M`, `Mw` and `head` of the three tags after [`repair.py`](../compass-repair/repair.py), function `repair(d, "mag")`, unchanged. Pressure, pitch, roll and acceleration stay as published. Depth faults stay in both runs. Checksums still see the original file.

A log records whether a run was handed `M`, `Mw` or `head` of one of the three tags. A command is **tested** if both runs end alike and the log has such an entry. The others are listed with the reason.

If the output differs, the raw command runs again. If two raw outputs differ, the program is random and I compare by hand. Then the command runs a third way, with the accelerometer to blame (`"acc"`), because #1613 could not decide which sensor is wrong.

## What counts as a change

- **Output differs:** the texts or tables differ after times and paths are removed.
- **Verdict changes:** the study's own written rule gives another answer on the repaired numbers, such as a gate passed or failed or a p value on the other side of its limit. I read the page for the rule. A change with only one of the two sensors to blame is reported as open.
- If the raw run does not give the published number, I say so and draw no conclusion.

As a check of the method, the programs of `replays.csv` that are among the 264 must give the numbers printed there.

I report every program whose output differs. If a verdict changes I tell the owner in the PR of the study and do not edit their page.

## Guess

At most two studies besides the one already known change their verdict. More than half of the tested programs give another output.

## Not covered

Programs that need inputs I lack, such as sound. Tables made earlier from a heading. `sw16_133b`, whose compass cannot be repaired. Same output does not show that a study is right.
