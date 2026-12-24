# T-2648 · Rebuild the Norwegian comparisons without downloading OSF

[Review request](https://github.com/DenisSergeevitch/whales2human/pull/2648#pullrequestreview-6499038794) · [Plan](review-plan.md) · [Program](review.py) · [Intervals](stretch_intervals.csv) · [Ship signals](transmission_slots.csv)

The two CSVs total 36,498 bytes. With the original click file they reproduce all 50 first-mark sides, including abstentions, and the entire ship-clock calculation. This is a check of the **same encounter** on 29–30 August 2019. The clock estimate [still fails](pings.md#where-this-breaks).

## One local join

Use [the input commands](README.md#inputs-and-commands) through the download of `$D/S429C/clall.txt` only. From the repository root, with D outside the checkout and a fresh name for the joined file, run

```sh
C=experiments/click-imprint
uv run --no-project --python 3.12 --with numpy==2.2.6 python -I "$C/review.py" \
  "$D/S429C/clall.txt" --joined "$D/stretches-with-times.csv" > "$D/rebuilt.txt"
head -n 4 "$D/rebuilt.txt"
tail -n +5 "$D/rebuilt.txt" > "$D/check-clock.txt"
tail -n +3 "$C/pings.txt" | cmp - "$D/check-clock.txt"
```

The program verifies the [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and [matching code](../click-maker/click_maker.py) hashes. Keep the joined table local. Tiago A. Marques and collaborators assembled the detections from multiple field teams, here 3S-2019-OPS. We found no separate redistribution terms for that file. The printed scores are agreements followed by comparisons. The last command should be silent. Only the two counts of rows in the full OSF audit are skipped in [pings.txt](pings.txt).

```text
RC first aaa--abbbbbbbabaaaaabaaabaaabbaaaaaabbbbbbaaaaaaaa
edge 44 44
occupied 35 44
generic 21 22
```

## Read the intervals by hand

In [stretch_intervals.csv](stretch_intervals.csv) each stretch has a row per tag. For that tag alone sort distinct S429C `sss` times ascending. Look up `first_rank` counting from one. That time x is also `first_s` in the local join. The join adds `last_s`, `covered` and all `stretch_marks_s` separated by vertical bars, in pair order across the two rows (2,050 pairs). Times on both lists are in local tag seconds. **Do not add 4230 s to B for the interval lookup.**

Among positive-duration regular-click intervals (RC) starting by x, `previous` gives the one ending latest. At least one interval covers x if and only if this end exceeds x. The next start is strictly later. Six rows have no later start. Row numbers count from one in the 53,567-row audit. See the [plan](review-plan.md) for ties. Only A is covered in 30 stretches, only B in 18 and neither in two. Missing coverage says nothing about silence.

The repeated columns `edge`, `occupied` and `generic` give the [three choices](intervals-plan.md) for that stretch, checked again from the click file. A dash means no choice. Of 45 named stretches, 44 have a single reference side. Compare each choice to that side when both exist. See [intervals.txt](intervals.txt) for the full-file result. Other reference points, narrower labels, shifted clocks and clearance checks need the original archive.

## Rebuild the medians

[transmission_slots.csv](transmission_slots.csv) contains three chronological sessions of 121 scheduled signals. The session and slot indices start at one. The schedule time `t_s` is RLdata GMTtime less 1567067566.040627. Ranges are RLdata range × 1000 in metres. The two SON columns store all local starts in seconds, grouped by nearest scheduled time for space. Unpack each column separately, skipping blanks and splitting on vertical bars. **Recompute the matches** across the complete schedule.

Add 4230 s to B only. On each tag, pair a start with a slot if it lies within 7 s inclusive of t + range/1500 and each is the other's only candidate. This keeps 292 of 297 starts on A and 291 of 295 on B. Keep 267 slots with both tags. Compute each residual e as adjusted start minus t minus range/1500. Within each signal take the lowest tenth of eA + eB, rounding the count up and breaking ties by earlier t. Take the median of the paired differences eA − eB and the median t separately. See [all clock controls](pings-plan.md).

| Signal | Paired | Selected | Selected median t (s) | Selected correction (s) | All pairs (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| HPC | 101 | 11 | 31713.959373 | +0.114388 | +0.841459 |
| HPD | 86 | 9 | 40093.959373 | +0.317876 | +0.241505 |
| HP6 | 80 | 8 | 69783.959373 | +0.853096 | +0.183678 |

A second extraction with separate code agreed on all 100 ranks and interval brackets, all 363 slot times, labels and ranges and every accepted or missing match. Only the original archive can establish whether the extracts are complete. Reproducing these medians does not identify first arrivals or callers.

## Origin and regeneration

Both CSVs adapt [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), Alec Burslem, Patrick Miller and Saana Isojunno, [digital supplement](https://doi.org/10.17605/osf.io/g698z), [experiment_clean.RData v1](https://api.osf.io/v2/files/6ac6e69e73f202a07cf7ce6f/), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the 3S-2019-OPS field, sonar, tracking and annotation teams. @gulldan with OpenAI Codex selected sw19_241a/b, converted start and duration to endpoints, added ranks and decisions, changed the schedule origin and range units, and grouped the SON starts. No source code from the archive runs.

With the [pinned OSF download](intervals.md#replay) in D and a fresh output folder, regenerate both tables and compare

```sh
uv run --no-project --python 3.12 --with numpy==2.2.6 python -I "$C/review.py" \
  "$D/S429C/clall.txt" --extract "$D/experiment_clean.RData" --out "$D/regenerated" \
  > "$D/from-archive.txt"
cmp "$D/from-archive.txt" "$D/rebuilt.txt"
for file in stretch_intervals.csv transmission_slots.csv; do
  cmp "$C/$file" "$D/regenerated/$file"
done
```
