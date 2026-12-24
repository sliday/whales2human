# A third separated delay range is too sparse for a rejection test

[Plan ddaf2cf84](id-delayreject-plan.md) · [Per-file counts and candidate bins](id-delayreject-coverage.txt) · [Replay](id_delayreject.py)

**Stop at coverage.** The original panel has 21 matched outsider events
on only two nearby July dates. The [pilot](id-delayreplicate.md) has two
on one date. Neither meets the planned minimum of ten pairs and three
dates with two or more pairs per date. No channel 3/4 lag was scored,
no rejection threshold was fit and the panels were kept separate.

| Late event count | Original | Pilot |
|---|---:|---:|
| Inside the two fixed groups | 183 | 140 |
| Outside both | 31 | 69 |
| Separated by at least one unused lag bin from both | 28 | 2 |
| Also away from ±8 search boundaries | 28 | 2 |
| In a separated two-bin range with ≥2 marks in each half | 24 | 2 |
| Also matched to an inside event by level and time | 21 | 2 |

The gap requirement accounts for 67 of 69 pilot exclusions from the
outside pool before matching. In the original panel, June 20 has four
late events but none early in the separated range. July 3 supplies
four pairs and July 4 supplies 17. These files start only about
2 hours 20 minutes apart on the same AMAR705 unit. The two dates
could represent one encounter.

## Scope

All 633 original and pilot group marks reproduce on channels 1/2.
Keep the previously selected ranges and require a correlation peak
of at least .6. Take the union of all qualifying two-bin ranges so
one event can count only once. The last column of the coverage table
lists occupied eligible geometries by lower bin and early/late counts,
before minimum count filtering. Overlapping ranges may share events.
The matching step uses only channel 3 RMS within 3 dB and a separation
of 30–1000 ms, without reusing marks. Future evaluation needs several
additional dates with reliably separated third ranges in both halves.
A third range need not correspond to a third source. Reflections and
changes in geometry could also yield distinct delays.

## Replay

[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
via University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA
NCEI. Use the [#2187 directory](https://github.com/alitsvin/whales2human/tree/e05f1981fdcfcc36319676256b8d53cd7f02142d/experiments)
and [pilot directory](id-delayreplicate.md) with the respective marks,
results, prefix manifests and frozen FLAC prefixes. Python 3.11.6,
NumPy 2.3.5, SciPy 1.17.1 and soundfile 0.13.1.

```bash
set -eo pipefail
python3 -IB experiments/id_delayreject.py ../research-id-channelcheck/experiments experiments \
  ../inputs/channelcheck ../inputs/holdchannel | cmp - experiments/id-delayreject-coverage.txt
```
