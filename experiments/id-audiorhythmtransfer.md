# The interval guard loses complete trains on both additional dates

The [planned transfer check](id-audiorhythmtransfer-plan.md) fails.
On the 15 clips outside both prior query and reference dates, the
four-gap rule recovers **48/75 marks and five complete sets**.
Height alone gives 53 and seven. The historical duration rule gives
49 and seven. All methods use identical clips and candidate pools.

| 2005 date | Clips | PCM components | Height marks / complete | Duration | Four gaps and duration |
|---|---:|---:|---:|---:|---:|
| Jan 26 |7|7|32 / 6|32 / 6|33 / 5|
| Feb 17 |8|7|21 / 1|17 / 1|15 / 0|
| Three reused query dates |14|12|39 / 4|40 / 4|48 / 5|
| All eligible |29|26|92 / 11|89 / 11|96 / 10|

On the first two dates, equal-day mean recovered marks per clip
are 3.60, 3.35 and 3.29 in table order. Equal-component means
are 3.57, 3.32 and 3.25. The height pool offers eight complete
sets. Duration preserves all eight, while interval limits exclude
two on January 26 and one on February 17. All five remaining
complete sets win their rankings. No refusal occurs on these dates.
On the reused dates one height and one duration selection lack a
usable cut. Both have one matched mark before the usability check.

## How independent are these dates?

Each query uses only strictly earlier screened [S01](../SOURCES.md#s01-dominica-dialogues)
rows. January 26 has 66 positive examples from January 23.
February 17 has 147 from six earlier dates. The original 43 queries
supply no shared PCM to this test. However, both additional dates
already contributed to later training limits in audiorhythmguard
120984b4a. A post-score [influence audit](id-audiorhythmtransfer-influence.csv)
shows that removing January 26 changes two extrema on each of
February 1, 2, 3 and 7. Removing February 17 changes four on
February 18. No qualifying clip follows that last query date.
The detector also reused mono clips for tuning in #1011.
This is chronological sensitivity on familiar recordings.

## Support losses

Of 362 [S07](../SOURCES.md#s07-wham-clips) mono clips, 158 map
to 1+1+3. The #1395 timing audit retains 127. All have five spaced
marks. The full 8,719-row comparison finds 498 near pairs touching
861 rows. Removing both endpoints costs two of these clips and
leaves the five original query dates' sample limits unchanged.
Excluding 43 original queries leaves 82. Removing ten more linked
by PCM leaves 72. **43 lack any earlier template**, leaving 29.
All have catalogue names, although eligibility required none.
Seven of the 14 clips on reused dates served as earlier references.
No stereo clips were substituted after the [join audit](s07-join-audit/README.md).

The decisive missing evidence is a later encounter with independently
annotated marks. All matching remains conditional on pre-cut files,
supplied rhythm and the anchor detector. No physical caller assignment
or continuous detection claim follows.

[Code](id_audiorhythmtransfer.py) · [Flow by date](id-audiorhythmtransfer-support.csv) · [Clip checks](id-audiorhythmtransfer-clips.csv) · [Scores](id-audiorhythmtransfer-summary.csv)

## Replay

The script reproduces 257 timing links including all 231 labelled
#2144 sets, checks the 362 mono file digests, verifies the historical
limits and independently verifies rank and match counts. It uses
audioblindpulse 55cb16dfe, [pcmshort 99ebd0950](https://github.com/alitsvin/whales2human/blob/99ebd0950dad7553d05e803e666a3c005c41f58c/experiments/id-pcmshort-all.csv) (save under `../inputs/`) and audiorhythmguard
120984b4a. Credit to the Dominica Sperm Whale Project via Paradise
et al. and Sharma et al.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiorhythmtransfer.py ../inputs
```
