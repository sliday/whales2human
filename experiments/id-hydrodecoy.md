# A single wrong-minute peak attracted 59 June answers

Post hoc [plan](id-hydrodecoy-plan.md) · [Code](id_hydrodecoy.py) · [Decisions](id-hydrodecoy-decisions.csv) · [Windows and dates](id-hydrodecoy-summary.csv)

With the exact event absent, the raw spectrum gave 59 answers on
218 later June queries after minute replacement. All came from
13:04 and selected frame 1071649 of the 12:57 recording. Dividing
by each recorder's earlier peak spectrum reduced this to one offer.
**One repeated target dominates the apparent reduction.** The
separate next-minute checks gave no reduction under replacement.

## Frozen cutoff

Keep [hydrocontext](id-hydrocontext.md) features, candidate ranges
and strict relative gap above 0.20457400070136805. Never tune
the gate to missing events. Exclude all B peaks within 50 ms
either side of the predicted time. Separately replace B with
the next available minute for the device pair, wrapping at the
end. Compare at the smaller pool size per query using evenly
spaced time ranks. The paired columns give raw / prior-peak
normalized offers. An offer is wrong for exact event retrieval
after replacement. Under removal that judgment uses the clock.

| Stage and date | Queries | Intact | Removed | Removed, size matched | Replaced, size matched | Replaced refusals |
|---|---:|---:|---:|---:|---:|---:|
| Later May 12 |420|36 / 9|37 / 4|36 / 5|21 / 2|399 / 418|
| Later June 13 |218|28 / 35|9 / 3|9 / 3|59 / 1|159 / 217|
| Next May 12 |222|0 / 3|0 / 3|1 / 4|1 / 1|221 / 221|
| Next June 13 |89|37 / 27|10 / 2|10 / 4|2 / 2|87 / 87|

Background normalization gave 15 and 27 replacement offers on
the later May and June files. Candidate pools ranged from 12 to
55 before size matching. The summary includes all nine windows,
each method, refusals and counts of distinct issued targets.

## Which queries lost a time link?

Every fixed and local link was removed. All 219 fixed-linked
queries lost exactly one candidate, so the raw linked comparison
repeats #2155. Among 730 unlinked queries, 648 lost nothing, 81
lost one and one lost two. Treat these as separate from definite
removals. The masked counts below precede size matching.

| Stage and date | Linked queries | Linked offers | Unlinked queries | Unlinked offers |
|---|---:|---:|---:|---:|
| Later May 12 |74|3 / 0|346|34 / 4|
| Later June 13 |52|8 / 1|166|1 / 2|
| Next May 12 |63|0 / 1|159|0 / 2|
| Next June 13 |30|1 / 1|59|9 / 1|

No timing agreement establishes identity. The minutes share
equipment and deployments. An unlinked peak can be real. Repeated
answers and shifted candidate distributions prevent interpreting
these error counts as calibrated probabilities.

## Replay

Follow [hydrocontext](id-hydrocontext.md) for WAVs, versions and
the temporary directory of three input tables. Jankauskaite et al.,
[HydroMoth data](https://doi.org/10.5281/zenodo.17282717),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

```bash
python3 -IB experiments/id_hydrodecoy.py ../inputs/externalpanel/wav \
  "$tmp/id-hydroblind-hashes.txt" "$tmp/id-hydrohold-hashes.txt" \
  "$tmp/id-phasebank-decisions.csv"
git diff --exit-code -- experiments/id-hydrodecoy-*.csv
```

The optional final argument specifies the hydrocontext decisions
CSV in another directory. Intact winners, gaps and decisions and
all raw fixed-linked masked gaps and decisions matched previous
tables. A separate unit-vector dot product reproduced all 8541
cosine decisions and gaps within 1e-10.
