# Post hoc nearest count control

[Plan](id-donortransfer-close-plan.md) · [Predictions](id-donortransfer-close-predictions.csv)
· [Loss and omissions](id-donortransfer-close-results.csv)

A same-recorder alternative from another donor recording with inserted
click count within 10% was available for **73/81 queries (90.1%)**,
covering 25 templates on 32 held host dates. Exactly equal counts
were rare, 3/81 (3.7%) or 3/73 of supported queries (4.1%).
All three came from one query template on AMAR705. They cannot
establish replication across templates under exact matching.

Mean Brier loss, lower is better. The last column uses only the
nearest eligible template's training history. All four original
predictions were reproduced unchanged on these same 365 gain rows.

| Subset | Hosts | Recorder | Five nearby | Own | Equal mix | One close |
|---|---:|---:|---:|---:|---:|---:|
| All supported | 73 | .2220 | .2011 | .0529 | .0829 | .3095 |
| AMAR384 | 38/41 | .2249 | .1941 | .0577 | .0814 | .3513 |
| AMAR705 | 35/40 | .2191 | .2081 | .0481 | .0844 | .2677 |
| Nonexact | 70 | .2163 | .1955 | .0556 | .0837 | .3064 |
| Exact | 3 | .3903 | .4053 | .0000 | .1013 | .4000 |

The equal mix kept a lower loss than one close alternative after
all 32 host-date and 19 donor-file omissions. Using only one other
template can itself add variance. The five-neighbor average performed
better than the single-neighbor comparison. The repeated donor feature
uses the **same inserted audio** at different noise-scaled amplitudes.
This comparison does not address a new recording of the same whale.

Use the [original inputs](id-donortransfer.md#replay) and run

```sh
python3 -IB experiments/id_donortransfer_close.py ../inputs/pr1857/trains-planted.csv
```
