# Both .90 crossings follow the waveform channel at either click center

Applying centers detected on A or B to both channels reproduces
the two threshold crossings seen with common midpoint cuts on
March 2, 2015. The top name is unchanged in both examples.
Moving the center alone never changes a .90 decision on 172 clips.

| Model and clip | A using A | A using B | B using A | B using B |
|---|---:|---:|---:|---:|
| Full 1421 |.914|.917|.825|.821|
| Profile 1363 |.762|.783|.921|.919|

## How often the top name changes

The first four counts contrast just one factor. Own compares A
using A with B using B. Midpoint repeats audiochannel 771744f76.

| Model | Channel at A centers | Channel at B centers | Center on A | Center on B | Own | Midpoint |
|---|---:|---:|---:|---:|---:|---:|
| Full |5|6|2|1|6|5|
| Profile |16|15|5|4|18|17|

Across the four crossed views, the full model changes winner on
five clips for channel alone, one for center alone and one for
both factors. Profile counts are 14, three and three. Both means
at least one contrast of each kind changes the winner. It does
not require a change across the diagonal. All center-only changes
occur outside the tighter timing subset (full 1422, profile 1329,
1368 and 1422).

Of 172 clips, 171 have some native time difference. After rounding
to 44.1 kHz, 474 of 882 matched slots differ on 159 clips. One
repeated position pair in clip 1384 counts once. No clip loses
support through many-to-one matches. Requiring all native slots
within 2 ms leaves 158 clips. Channel-only, center-only and both
counts become 5/0/1 full and 14/0/2 profile. Both threshold
crossings remain. All 66 paired slots across 13 February 2007
near-copy controls have identical centers, so that date supplies
no center contrast.

## Maximum probability sensitivity

Average the signed channel contrast across centers per clip and
take its absolute value, and vice versa. Interaction uses the
absolute difference of the channel contrasts.

| Model | Clips | Mean channel | Mean center | Mean interaction |
|---|---:|---:|---:|---:|
| Full |172|.0298|.0093|.0059|
| Profile |172|.0291|.0125|.0105|
| Full within 2 ms |158|.0300|.0033|.0034|
| Profile within 2 ms |158|.0300|.0049|.0062|

## Replay

[Plan 632ae366f](id-audiocenter-plan.md) · [Code](id_audiocenter.py)
· [Slots](id-audiocenter-inventory.csv) · [Scores](id-audiocenter-scores.csv)
· [Contrasts](id-audiocenter-contrasts.csv) · [Summary](id-audiocenter-summary.csv)

Run `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiocenter.py ../inputs`
with S01/S07 (Sharma et al., Paradise et al. and DSWP, CC BY 4.0)
and the included [channel scores](id-audiochannel-scores.csv). The script checks
all midpoint orders and scores against that ledger. The first
letter identifies the waveform, the second the detector or m
for midpoint. Both models train only on 231 clips from 2005.
These are changes on one stereo recording date with repeated
audio. An annotation slot may contain different physical pulses,
especially at wide center differences. No identity validation.
