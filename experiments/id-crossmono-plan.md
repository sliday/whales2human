# Can an array query recover individual marks in ungrouped mono audio?

Before mono scores. #1612 took pre-grouped candidates and found
47/64 earlier associations. #1435 used inferred click times as input.
Here remove all timing and grouping input from the receiving side.
Keep the AMAR384 query train and coarse -51 s correction, use raw
AMAR705 channel 2 rather than its channel 1 trigger stream. Both
channels participate in the four-channel reference, so this is not
validation by an independent receiver label.

Primary queries are the same 64 transfer rows as #1612. Extract all
channel 2 #1060 initial peaks (8 dB, 12 ms spacing), before coherence
or species filters. Score the same [9.01,19) pool against the same
[11.02,16) query with +/-2 s search, 1 ms grid and 5 ms tolerance.
Choose peak count maximum as in #1612. Require >=4, >=70%, and a
two-hit lead over the best lag outside +/-20 ms from the winner.
Issue the closest peak within tolerance per query mark with earlier
peak breaking ties. Deduplicate identical peak indices within a query.

A predicted mark is correct if within 1 ms of a reference mark of
the earlier linked 705 track. Match one-to-one in chronological order.
Report precision including all unconfirmed picks, count on other
tracks, and recall against every linked-track mark in the pool.
A recovered query requires >=4 correct and >=80% of its picks correct.
Compare to the identical scorer with pooled SW times (no labels),
to channel 1 peaks, and to time-reversed query intervals on channel 2.
Require >=90% pooled precision, >=40% of queries recovered, >20 points
more recovery than reversed and positive gain omitting each date.
Report days, earliest per file-local pairing and second clock-screen
subset separately. For false link sensitivity pair the unchanged
queries with each other time window in their file. Report issue
rate (require <=5%) regardless of track labels. Reference sparsity,
relative path delays, echoes and shared detections can bias either way.

## Peak clutter follow-up

After 5/64 recovered despite 44/64 on pooled timestamps. Try a
fixed lower peak density. Rank the original channel 2 candidates
within each integer second of the original receiving file by peak
bandpass envelope, breaking ties by earlier mark. Keep up to eight
per second. Halve the timing tolerance to 2.5 ms to reduce accidental
coincidences. Cross both interventions so all four cells are visible.
Retain all other settings including runner-up exclusion, reporting
both recording splits, dates, distinct pairs, reversals and shifts.
Apply the original criteria to the combined rule. As a diagnostic on
the same anchor queries, count the true reference marks still within
1 ms of an available channel 2 peak before lag scoring. No tuning.

## Use an earlier raw interval to disambiguate peaks

After the four cells, test a two-interval rule on the identical
64 queries and eight screen cases. Do not input AMAR705 reference
marks or an early lag. Use the same AMAR384 ID in seconds [2,7)
and [11.02,16), and raw channel 2 peaks in [0,10) and [9.01,19).
Use all peaks at 2.5 ms. Sum match counts at each common lag and
require a lead of two over every lag more than 20 ms away. Use
the winning common lag as a center, then maximize each interval's
matches within 10 ms of that center, breaking ties by proximity to
the center, then signed lag. Require >=4 and >=70% in each interval.
Score only later picks. Compare with the sparse version and score
reversal within both intervals and shifting both to the same wrong
20 s window. Retain all criteria. This is post-score exploration on
a subset selected by an early four-channel match. It cannot measure
performance on arbitrary query trains.

## Delayed mark verification after the two-interval result

Freeze the dense two-interval channel 2 links, all 47 issued rows.
A candidate peak should share the delay of other marks on its track.
Within the later interval compute each selected peak's observed delay
from its nearest anchor at the fitted lag. Retain the peak only if
its delay is within 1 ms of the median of the remaining observed
delays for that query. Keep at least four surviving picks or abstain.
Do not rerun or alter lag selection. The omitted peak still influences
initial shared lag estimation, so this is a consistency check only.

Compare with retaining only peaks in the previously defined top eight
per receiving-file second after fitting the dense lag. Include their
intersection. Primary is the median rule alone. Use the same precision,
recovery, reversal, omission and shift goals and report the change in
correct picks, unseen screen subset and unique pairs. The screen set
has already been scored by previous rules. It is not a new holdout.

## Audit unmatched picks without rescoring

The median rule left 40 of 317 picks unmatched to any inferred
SW track within 1 ms. Keep them all as errors. Ask whether they show
four-channel evidence compatible with the earlier partner direction.
Run the #1060 waveform, envelope, lag consistency, closure and
unit-vector tests centered directly at the selected channel 2
peak, omitting the channel 1 trigger and SNR cuts. Use the #1600
AMAR705 length 0.4931 m. For the direction reference, take the
normalized mean unit vector over valid partner marks from the
earlier [0,10) block on 705. Require >=3 earlier marks, average
vector norm >=0.95 and angular separation <=6.5 degrees to accept
compatibility. Report failures at each stage and agreement with
other early tracks. Compare the 277 confirmed picks, the 40 misses
and a 50 ms delayed control per pick. Also count misses within 5 ms
of the partner. These labels and tests share channels and model
assumptions. They cannot establish true positive status.
