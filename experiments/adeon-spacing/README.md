# Pulse spacing of sperm whale clicks, for the ADEON click trains

@yesetsissenov with Claude Code (Opus 5.6) · [#1857](https://github.com/DenisSergeevitch/whales2human/pull/1857) · 23 December 2026 · more columns for [the click trains](../adeon-trains/README.md), a by-product of [#1545](https://github.com/DenisSergeevitch/whales2human/pull/1545)

**942 click trains now have a pulse spacing in milliseconds, on which two programs agree.** A sperm whale click is a row of pulses, and the gap between them grows with the whale's head. So the spacing sorts whales by size. **It is given in ms, not in metres:** we found no stated prediction error for any equation that turns it into a length.

- [spacing.csv](spacing.csv): one row for each of the 3,640 trains tried, 942 with a value.
- [pairs.csv](pairs.csv), [planted.csv](planted.csv): the checks. [planted-hosts.csv](planted-hosts.csv): the 144 recordings that made-up whales were laid into. [second-files.csv](second-files.csv): the 158 recordings of the second recorder.
- [adeon_spacing.py](../adeon_spacing.py) prints every number below and measures trains again from the public sound. [adeon_spacing_planted.py](../adeon_spacing_planted.py) makes the planted whales again and measures them.

## How to join it

`file` and `train` are the same as in [adeon-trains/trains.csv](../adeon-trains/trains.csv). 692 values belong to rows with `echo = no` there. The other 250 are from the second Blake Escarpment recorder, which that table leaves out. They repeat the same encounter, so their `train` is empty. **Leave them out when you count.**

| Column | Meaning |
| --- | --- |
| `spacing_ms` | Mean of the two programs. Empty unless both accept and differ by at most 0.3 ms. **Use this one** |
| `first_ms`, `second_ms` | Each program's own value, empty if it did not accept the train |
| `first_grade`, `second_grade` | A: both halves of the train agree within 0.15 ms. B: they do not. none: not accepted |
| `unclipped_ms` | The same mean without the limit that both programs put on single peaks. See the known flaw |
| `row`, `recorder`, `start_s`, `end_s`, `clicks_used` | Row number used by pairs.csv, recorder, first and last click used, clicks without another within 18 ms |

## How it is measured

Twelve clicks in a row give one curve (a cepstrum), and the curves of a train are added. A spacing that belongs to the whale stays at one lag. A moving echo does not. A value counts if its peak beats 400 sets of randomly shifted curves and the autocorrelation shows the same lag within 0.15 ms. The search runs from 1.9 to 9 ms. The second program was written from a description, before its author read the first one's code. Both use the same click trains.

## How good is it?

| Check | Trains or pairs | Within 0.15 ms | Within 0.3 ms |
| --- | ---: | ---: | ---: |
| Same train, two programs, both accept | 964 | **96%** | 98% |
| Same whale at two recorders, first program | 106 | 76% | 89% |
| Same, second program | 112 | 80% | 93% |
| Same, second program, both graded A | 64 | 95% | 98% |
| Other whales of that day, for comparison | 966 | 37% | 70% |
| Planted whales, where both programs agree | 124 | **89%** | **93%** |
| of these, pulses leave the head near its axis | 95 | 100% | 100% |
| of these, pulses leave far from the axis | 29 | 52% | **69%** |

- **The error against a known spacing is measured only on planted whales:** made-up pulses laid into real recordings. No real whale here has a known size.
- **Of the planted values, 9 of 124 are wrong by more than 0.3 ms,** all of them among the 29 with a far exit. This 7% belongs to our mixture of planted whales. It is not an error rate for the real rows, because nobody knows how many real whales are heard far off their axis. No agreed value was half or double the true one. Of 90 planted trains with one pulse and echoes, one got a value on which both agree.
- **Whales heard far off their axis are the weak point,** and agreement of two programs does not cure it. Such values also lean low, by about 0.11 ms. We do not know how many real whales are like this.
- **The two recorders stand 89 m apart,** so they hear a whale from nearly the same side. Their agreement tests noise, not angle. All 448 pairs are from one encounter (28 October to 4 November 2019), and none of the 64 best pairs is over 3.5 ms. **It is a check of small whales in one encounter.**
- **22 trains got two values more than 0.3 ms apart** although both programs accepted them. They have no `spacing_ms`. In five of them (rows 1034, 1214, 2113, 3296 and 3456) one value is about half the other (ratio 0.45 to 0.55), as in the [half-interval readings of tags](../../discoveries/pulse-views.md). In all five the two halves of the train also disagree in both programs (grade B). So a lone `first_ms` or `second_ms` can be a half or a double. We have not tested what causes the other 17.
- **Large values are few:** 39 over 5.5 ms, of which 17 are from 6 and 7 June 2020. Twelve are from the encounter of October 2019, where they are 1 in 40 and stay doubtful.
- **An echo from the bottom does not explain the values.** Its lag would change with the whale's elevation. In all 12 groups of 12 or more trains (one encounter, one size class, second program, grade A) one fixed spacing fits better: the median miss is 0.04 to 0.16 ms, against 0.33 to 1.78 ms for one fixed height. Ringing of the instrument is not tested here.
- **Known flaw:** both programs limit single peaks, which can flatten the top of a very clear train and shift the value. In the real trains it moves 5 of 942 values by more than 0.1 ms. `unclipped_ms` shows it.

### The planted whales

Each of the 144 hosts got three made-up whales, 120° apart, and went through the same detector, tracker and two programs. 72 hosts had no steady train of their own and 72 had at least four (`kind`). They were drawn once at random from the 804 development recordings of #1545, and planted-hosts.csv lists the result. The self-test checks that none shares an encounter with a reserved date. Eight of them have no other row in our tables. A whale's spacing is drawn from 2.1 to 8 ms, its level from 12 to 34 dB over the noise. Half of the whales with several pulses also get a drifting echo, and all get one from the bottom. All other settings are in the program and follow from `seed`. The mixture was our choice: the whales with a far exit are half of it, and made-up pulses are simpler than real ones. An earlier set was too high-pitched for the click detector, so we lowered the pitch and weakened the later pulses before this set. The measuring rules did not change.

One row of planted.csv is one train of which at least 70% of the clicks belong to one planted whale:

| Column | Meaning |
| --- | --- |
| `seed`, `host`, `whale`, `train` | Seed and recording, as in planted-hosts.csv; which of the three whales; number of the train in the tracker |
| `level_db`, `exit_ms`, `weak_db`, `echo` | Settings of the whale: level over the noise; the most by which its pulse exit moves the spacing; how much its later pulses are weakened; 1 with a drifting echo |
| `one_pulse` | 1 if the whale has a single pulse and echoes, so any value is false |
| `whale_ms` | The whale's own spacing, on its axis. **The errors above are against this** |
| `sound_ms` | Median spacing really present in the clicks found, which moves with the angle to the whale |
| `far_exit` | 1 if `exit_ms` is over a tenth of `whale_ms`: the pulses leave far from the axis |
| `clicks_used`, `first_ms`, `second_ms` | As in spacing.csv |

## Not good for

- **A balanced sample.** Of the 692 rows, 635 (92%) are from Blake Escarpment (506 BLE3, 129 BLE4) and 57 from SAV. 249 (36%) are from one encounter, 28 October to 4 November 2019. They fall on 32 dates.
- **Isolated whales.** 558 of the 692 (81%) have `near_15 = 1`: another train ran within 15° at the same time, and the two may have swapped clicks. That is as common among all `echo = no` rows (80%).
- **Length in metres.** The equations rest on 11 to 33 whales each. Two theses say that theirs may not suit [small whales](https://hdl.handle.net/10523/9551) or [females and calves](https://ourarchive.otago.ac.nz/handle/10523/10260). At 6.5 ms the equations we compared give 13.3 to 14.3 m.
- **Counting whales.** One whale leaves several trains.
- **How common each size is.** 74% of the trains tried have no value, and loud, near whales get one more often. No value does not mean a small whale. Calves under 1.9 ms were not searched.
- **Sex or age.**

## Is anything reserved in here?

No. All recordings are development files of #1545, on the dates of the click trains. The second recorder's files are checked in the same way: [no encounter is shared with a reserved date](../adeon-trains/README.md#is-anything-reserved-in-here). No single click times are included.

## Rebuild and compare

Set up the environment of the [click trains](../adeon-trains/README.md#rebuild-and-compare), then from the root of a clone:

```sh
"$D/env/bin/python" -s -E experiments/adeon_spacing.py                          # all numbers in the tables, 3 random recordings from sound
"$D/env/bin/python" -s -E experiments/adeon_spacing.py --check all --procs 4    # all 593 recordings
"$D/env/bin/python" -s -E experiments/adeon_spacing_planted.py                          # 3 random hosts with their planted whales again
"$D/env/bin/python" -s -E experiments/adeon_spacing_planted.py --check all --procs 4    # all 144 hosts, 3.5 GB pass through
```

Expect `3 recordings give the same two values and grades`. We ran the full check twice, on two different processors: 3,640 of 3,640 trains in all 593 recordings give the same two values and grades. For the planted whales expect `3 of 3 hosts give the same rows of planted.csv`. The full check gave 144 of 144 hosts and all 347 rows, and 15 random hosts gave the same rows on a processor of another make with other versions of numpy and scipy.

## Source, terms and credit

Sound: University of New Hampshire and JASCO Applied Sciences. 2020. ADEON Raw Passive Acoustic Data. NOAA National Centers for Environmental Information. https://doi.org/10.25921/0ysj-0c90, accessed 22 December 2026. **Please cite ADEON.** The archive names no licence. No sound is included. [Terms](../adeon-trains/README.md#source-terms-and-credit).

The planted pulses follow [Zimmer et al. 2005](https://doi.org/10.1121/1.2082707). Equations: [Gordon 1991](https://doi.org/10.1111/j.1469-7998.1991.tb04807.x) and Rhinelander and Dawson 2004, both only as quoted in the [thesis of Growcott](https://hdl.handle.net/10523/9551), [Growcott et al. 2011](https://doi.org/10.1121/1.3578455) (abstract only), and the [thesis of Dickson](https://ourarchive.otago.ac.nz/handle/10523/10260). A helper agent read these. No person has checked this table.
