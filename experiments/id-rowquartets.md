# A balanced lag split transfers unevenly to worksheet rows

[Plan](id-rowquartets-plan.md) · [Coverage](id-rowquartets-coverage.txt) · [Counts by day and omission](id-rowquartets-summary.csv)

The [namesupport](id-namesupport.md) rule more often offered a split on
four matches to two rows in equal numbers than on four matches to one
row. The planned second requirement failed on S04. There log RMS
returned 13 exact splits in 15 opportunities and lag returned eight.
On Remote lag returned six more exact splits than log RMS but also
split 14 more single-row examples. Thresholds were fixed, volumes differ.

| Panel and method | All offers | Incomplete among offers | Clean offers | 4+0 offers | 3+1 offers | 2+2 exact / wrong / withheld |
|---|---:|---:|---:|---:|---:|---:|
| Remote lag | 679/3702 | 600 | 79/467 | 51/344 | 0/75 | 26 / 1 / 18 |
| Remote log RMS | 688/3702 | 623 | 65/467 | 37/344 | 7/75 | 20 / 1 / 24 |
| S04 lag | 702/3712 | 648 | 54/383 | 44/316 | 2/52 | 8 / 0 / 7 |
| S04 log RMS | 581/3712 | 542 | 39/383 | 25/316 | 1/52 | 13 / 0 / 2 |

Three other clean Remote seconds had more than two rows, one offered
by lag. Two incomplete Remote seconds lacked valid features for both
methods. Counts include clipped inputs. After dropping each of 23
Remote date groups, lag offered 40.78–48.00 percentage points more
often on 2+2 than 4+0 and returned 2–8 more exact partitions than
log RMS. Dropping each S04 date left 31.23–62.14 points and **1–4
fewer** exact partitions. Remote CETI keys include filename proxies.
Recordings and adjacent seconds may share events. Neither date
deletions nor reusing these known panels provides independent trials.

Only 850 of 7414 seconds have four clean matches. An incomplete
offer cannot be verified against all four row labels. It does not
establish a false detection. Rows describe annotation structure.
Reflections, gain, source motion and channel response could all
affect the features. No caller counts or identity labels follow.

## Reproduce

Use Python 3.11.6 with numpy 2.3.5, scipy 1.17.1, soundfile 0.13.1
and xlrd 2.0.2. Place the 27 [S04](../SOURCES.md#s04-may-recordings)
audio and worksheet pairs from Gubnitsky et al. in INPUTS/S04 and
the 33 [S62R](../SOURCES.md#s62r-remote-codas) pairs from Project CETI,
DSWP and the University of Haifa in INPUTS/Remote. Filenames and SHA256
are checked via paired-opening.sha256, inputs.sha256 and may-audio.sha256
in experiments. Save [the #2290 grid](https://github.com/alitsvin/whales2human/blob/cdedb8a529c69791ab2a09a4f629514a949d30fd/experiments/id-filepool-seconds.csv)
as GRID.csv. From repository root run

```sh
python -IB experiments/id_rowquartets_coverage.py INPUTS GRID.csv
python -IB experiments/id_rowquartets.py INPUTS
python -IB experiments/id_rowquartets_check.py
```

[Support](id-rowquartets-support.csv) records sample offsets within
the second by descending height. Worksheet lines are one-based.
A dash indicates no match, x indicates crowded marks and ? indicates a
tie. [Decisions](id-rowquartets-decisions.csv) give the one-based
partner rank for peak one, features in milliseconds or log RMS,
and gain. Unsupported combines incomplete and clean non-2+2 offers.
The check uses twice the middle gap divided by the sum of the range
and middle gap to verify gains and pairings independently of the
three-partition implementation. Replay reproduced both CSV stages.
