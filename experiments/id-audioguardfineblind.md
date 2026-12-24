# Fractional lags double guarded errors on commonly searchable slots

The [planned transfer check](id-audioguardfineblind-plan.md) fails. On 1,021 broad slots, interpolation adds 26 guarded hits and 52 errors. All common slots are from February 3. At equal volume both searches reproduce exactly the native issued slots and names. The thresholds were calibrated on marked history while all three test clips use blind search. This measures transfer across processing methods.

| Common input | Lag | Issues | Hits | Wrong member | False outsider | Refusals |
|---|---|---:|---:|---:|---:|---:|
| Height |Native|155|103|16|36|866|
| Height |Fractional|175|110|25|40|846|
| Guard |Native|213|161|8|44|808|
| Guard |Fractional|291|187|38|66|730|

All common false outsider issues reuse exactly the five raw windows of a different catalogue query facing the same pair of recordings. On height the fractional rule issues 30 to 256 and ten to 257. On guard it issues 48 and 18. The corresponding identical query inputs come from 237 and 238. Among 38 fractional guard member errors, 22 also have duplicate inputs. The 187 hits and 38 member errors come from 237–240 alone.

| Clip | Height fractional hits / wrong / outsider | Guard fractional hits / wrong / outsider |
|---|---:|---:|
|237|27 / 7 / 0|44 / 13 / 0|
|238|26 / 8 / 0|42 / 15 / 0|
|239|29 / 5 / 0|52 / 5 / 0|
|240|28 / 5 / 0|49 / 5 / 0|
|256|0 / 0 / 30|0 / 0 / 48|
|257|0 / 0 / 10|0 / 0 / 18|

On all 1,753 broad slots, guard lacks 732 inputs and makes the same issues as above. Height changes from 124 / 37 / 78 to 157 / 49 / 86. At 239 issues the fractional comparison gives 125 / 36 / 78. On 20 common unmixed slots all variants give five hits and eight outsider errors with no duplicate input on the same pair. On all 34 unmixed slots height goes from 5 / 1 / 15 to 11 / 1 / 15. Equal volume removes that gain. Guard lacks 14 inputs.

## Replay

[Code](id_audioguardfineblind.py) · [Blind positions and lags](id-audioguardfineblind-inventory.csv) · [Slots](id-audioguardfineblind-slots.csv) · [Identical inputs](id-audioguardfineblind-duplicates.csv) · [Clip and daily counts](id-audioguardfineblind-summary.csv). Rebuild both blind methods and verify all native decisions against audioguardreject 0d75c01c7. Apply the fixed three-point correction and the corresponding historical limits of audioguardfine e3b75bcae. Offline quotas rank unique winners within date and pair by nearest lag distance. Candidate status precedes acceptance. Ordered query windows are compared by direct PCM bytes. This conditioned comparison uses supplied rhythm, clipped recordings and selected candidate pairs. It cannot verify the caller or predict live performance.

Save [guard clips](https://github.com/alitsvin/whales2human/blob/5a833b671ca2eef5c6fc4c523a1ed34c20884b20/experiments/id-audiorhythmguard-clips.csv) in `../inputs/`. Other inputs are audiopeakcut e169736df, audiorhythmguard 120984b4a and local S01/S07 with audioindependence metadata.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardfineblind.py ../inputs
```
