# Preserving cyclic lag order makes 72 matches common

The observed 72/130 matches allowing series swaps reach the maximum
under both rotation controls. **4,800 of 10,000 shared date shifts**
reach that maximum. Independent rotations within pairs give 43.2%.
The earlier all-permutation tail of 0.81% depends strongly on how
lag order is disturbed.

[Plan](id-audioguardcycle-plan.md) · [Rotations](id-audioguardcycle-rotations.csv) · [Summary](id-audioguardcycle-summary.csv) · [Exact distributions](id-audioguardcycle-distributions.csv)

| Outcome | Observed | All-permutation mean | Rotation mean | Pair tail | Date tail |
|---|---:|---:|---:|---:|---:|
| Marks allowing swaps |72|66.16|70.8|0.432|0.480|
| Full series allowing swaps |8|4.40|7.1|0.540|0.600|
| Both allowing swaps |2|0.60|1.6|0.600|0.600|
| Assigned marks |48|48.96|47.2|0.540|0.600|
| Assigned full series |5|3.13|4.1|0.540|0.600|
| Both assigned |1|0.13|0.6|0.600|0.600|

Both rotation models have the same means because each pair has
the same ten equally weighted shifts. Only 174/185, 179/189 and
237/256 change the number of matches allowing swaps. Two of four
dates supply any variation. On February 7 every shift yields 19
swap matches and zero assigned matches.

| February date | Swap observed / mean | Assigned observed / mean | Swap gain omitting date | Pair / date tails omitting date |
|---|---|---|---:|---|
| 1 |25 / 24|25 / 24|0.2|0.800 / 0.800|
| 2 |7 / 7|7 / 7|1.2|0.432 / 0.480|
| 3 |21 / 20.8|16 / 16.2|1.0|0.540 / 0.600|
| 7 |19 / 19|0 / 0|1.2|0.432 / 0.480|

The planned directional comparison survives every date omission,
but most rotations reproduce or nearly reproduce the count.
Rotation retains cyclic neighbors while joining the last pulse
to the first across an artificial edge. Spacing is irregular.
A common index shift also imposes phase alignment within dates.
Neither assumption is validated. These are exploratory sensitivity
checks on selected duplicated crops with no independent validation
or source attribution. A future test needs independent paired events
with enough distinct alternative assignments.

## Replay

[Code](id_audioguardcycle.py) verifies identity against
audioguardpartition b80deac60 and compares audioguardnull cb8b32e05.
Direct enumeration verifies shared-date convolution. Other local
inputs are audioguardassign 92351bd77, audioguarddual fc5950989,
audioguardduplicate f278ebda7 and audiopeakcut e169736df.
Credit to the Dominica Sperm Whale Project via Paradise et al.
[S07](../SOURCES.md#s07-wham-clips) and Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues).

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardcycle.py ../inputs
```
