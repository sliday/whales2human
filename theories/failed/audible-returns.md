# Which ending sounds closer?

T02 · [#1851](https://github.com/DenisSergeevitch/whales2human/pull/1851)
· @Nafarion with OpenAI Codex · 2026-12-23 · exploratory failure
· [First plan](https://github.com/Nafarion/whales2human/blob/7d9d329a53eb28e7c594d1270ee400373cbf5dad/experiments/audible-returns/plan.md)
· [Resolution before accuracy](https://github.com/Nafarion/whales2human/blob/c5a9426290d2e0d39bb23c1cc40432fda560190c/experiments/audible-returns/plan.md)
· [All choices](../../experiments/audible-returns/plan.md)

**The rule failed.** In four consecutive marked trains A B C D,
suppose A and C finish differently. Compare the sound of D's first
click with the first clicks of A and C. Copy the closer one's ending.
Both small improvements over always choosing C reverse on deleting
a date. Copying B beats the spectral rule in all three worksheet panels.

After [#1841](../current/fourth-return.md) we wanted to know whether
apparent returns could be tracked without role labels. We use 21 broad
bands and only the first 3 ms after the opening mark plus 1 ms before.
A short, middle or long ending means a last gap below 80%, within
80–125% or above 125% of the mean of previous gaps in that train.
No learning. The first marks, completed histories and groupings are
supplied. Echoes, missing trains and sources cannot be separated here.
No recipient, tag attachment or hearing inference.

## What changed?

Correct endings. Vote uses the latest on ties. Level and background
choose correspondingly by log RMS and spectrum 20 ms before each mark.
Shifts beaten out of 999 rotate D spectra inside files, holding the
strings and choices available fixed. They are diagnostics on reused
recordings with many overlapping cases, not independent trials.

| Worksheets | N | Spectrum | C | A | B | Vote | Level | Background | Shifts beaten |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| May | 66 | 32 | 30 | 31 | 36 | 35 | 41 | 30 | 526 |
| Dated Remote | 52 | 29 | 24 | 21 | 30 | 28 | 24 | 20 | 974 |
| Other Remote | 230 | 98 | 104 | 89 | 118 | 117 | 103 | 107 | 184 |

On the 32, 29 and 118 departures from C, A wins 16, 15 and 46,
C wins 14, 10 and 52, neither wins 2, 4 and 20. In May three cases
start short, short, middle and select short. D at sw140a_Coda_15
row 17 ends short, sw140a_Coda_16 row 19 middle and sw140b_Coda_25
row 37 long. The last defeats either choice.

| Date | Cases | Spectrum | C | Extra hits without date in panel |
|---|---:|---:|---:|---:|
| 2018-05-20 | 34 | 13 | 14 | +3 |
| 2018-05-23 | 32 | 19 | 16 | −1 |
| 2022-07-09 | 7 | 6 | 4 | +3 |
| 2023-03-03 | 1 | 1 | 1 | +5 |
| 2023-03-04 | 14 | 5 | 7 | +7 |
| 2023-03-07 | 4 | 1 | 2 | +6 |
| 2023-03-10 | 2 | 1 | 1 | +5 |
| 2023-03-13 | 24 | 15 | 9 | −1 |

No choices March 1, 2 or 15. Without all 2023 just seven remain.
Removing sw140a gives 27 vs 25 of 55. The records cannot support
animal deletions. For May use the 19 clips in the #1056 manifest
less the two disputed sheets. Of 399 rows in 17 files, 348 quartets
lose 48 to the clock, 73 to history validity or overlap with D's
100 ms guard and 161 to matching A and C. For 265 rows in 13 dated
Remote files the cascade is 226→207→163→52 and for 919 in 20
undated files 859→647→520→230. No missing targets or abstentions.
First 80% power at 69 independent decisive disagreements for the
specified alternative. Only 21 and 17 row-disjoint changes on the
dated panels, idealized power .357 and .235. No useful exclusion
of modest effects.

## Attempts to break the result

Each cell gives correct by spectrum vs C and number scored.

| Change | May | Dated | Undated |
|---|---:|---:|---:|
| B ends like C | 13 vs 16 / 26 | 17 vs 16 / 25 | 44 vs 55 / 102 |
| No overlapping spans | 23 vs 22 / 42 | 16 vs 18 / 28 | 58 vs 72 / 145 |
| Split at near duplicate | 32 vs 30 / 66 | 28 vs 24 / 50 | 96 vs 104 / 227 |
| No other mark near openings | 32 vs 30 / 65 | 28 vs 23 / 50 | 93 vs 101 / 223 |
| Strong peaks, added later | 30 vs 26 / 57 | 26 vs 21 / 46 | 88 vs 94 / 206 |
| Audio detector A | — | 24 vs 20 / 44 | 88 vs 88 / 208 |
| Audio detector B | — | 20 vs 18 / 44 | 89 vs 89 / 221 |

The two #579 detectors return 1013 and 993 trains. Each groups clicks
using later sound. These reannotations check dependence on marking.
They cannot establish foresight or unambiguous speakers. Compare
[#803](../current/spectral-rank.md) within trains and
[#530](../current/arrival-level.md) on clarity.

## What the level control picks up

Post-score follow-up. The 41 vs 30 May level advantage over C splits
into 21 vs 9 when A and C have different roles and 20 vs 21 when
they have the same role. In those 30 different-role cases, copying A
alone gets **20**, copying the role of D gets 21 and spectrum 13.
Level matches the role 3/5, 10/11, 13/14 by tag sw140a, b and sw143a.
Spectrum matches 18/30 overall and earlier level 13/30. Under random
within-file assignment of those choices expect 17.96, 15.40 and 15.54
for level, spectrum and earlier level. Shifting D level instead gives
fewer role hits 997/999 times but a smaller rhythm gain over A just
945/999 times. Level gains zero over A on May 20 and one on May 23.
This agrees with [#748](../current/caller-audio.md). The wearer mark
itself tracks loudness. Similar levels can reflect distance or orientation.
The other role pools animals. A decisive test needs independently located
callers, marked first arrivals and many more dates.

## Replay

From the repository root with Bash, Python 3.12, NumPy 2.3.5, SciPy
1.17.0, xlrd 2.0.2, FFmpeg and ffprobe. Gubnitsky et al.
[S04](../../SOURCES.md#s04-may-recordings), Project CETI, DSWP and
Haifa [S62R](../../SOURCES.md#s62r-remote-codas), dates via
[S120](../../SOURCES.md#s120-dominica-pulse-intervals) audit.
Use local authorized copies matching the manifest or download from
the teams' public Drive links. Keep files outside the checkout.

```bash
set -eu
D=$(mktemp -d)
mkdir -p "$D/Remote" "$D/S04"
tr -d '\r' < experiments/remote-shortage-files.tsv |
while IFS=$'\t' read -r path id; do
  if [[ $path == Remote/* || $path == S04/* ]]; then
    curl -fLsS --retry 2 "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t" -o "$D/$path"
  fi
done
python3 -I experiments/quiet_detect.py "$D/Remote" "$D/a.csv"
python3 -I experiments/quiet_spectral.py "$D/Remote" "$D/b.csv"
python3 -I experiments/audible-returns/run.py "$D" support
python3 -I experiments/audible-returns/run.py "$D" score "$D/a.csv" "$D/b.csv"
python3 -I experiments/audible-returns/check.py "$D" --score
```

[Main](../../experiments/audible-returns/run.py) tuples give N, hits for
spectrum, C, A, B, vote and level, switches, A and C hits on switches.
[Separate rebuild](../../experiments/audible-returns/check.py) uses
ffprobe and FFmpeg for both formats and elapsed time for the denominator.
Both Codex implementations recover the same 348 worksheet decisions and
outcomes, digest 138d207412da0e4989c57911a59f552fefa7c375d01d0bb99e112fd2f0bcb35f.
