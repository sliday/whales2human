# Before scoring · 23 December 2026

The clock statement in the [plan](plan.md) describes the end of the
measurement window. The zero-phase filters use the full excerpt, so
the procedure as implemented is retrospective. Code and constants are
frozen before reading the evaluation samples. Reported positions are
sample indices relative to the beginning of the selected excerpt.

## Versioned inputs

- [NOAA DCLDE 2015 audio](https://doi.org/10.25921/shcg-1p67).
  Full object lengths and MD5s are in [inputs.tsv](inputs.tsv).
- NOAA HF development annotation CSV SHA-256. In the bucket
  `dclde/2015/products/detections/`, append
  `dclde_2015_<site-lowercase>_annotations_hf_dev/data/<SITE>.csv`.

  | Site | SHA-256 |
  | --- | --- |
  | SOCAL-E | `7fc160049cecddcee1ae13dac3b3108cb0559418aab6db1db1aa7d7081eb4ecb` |
  | SOCAL-R | `8955da1b7e9df575f66516d5544264aca9fd6ea2c94a5840e33b43e31253ef01` |
  | DCPP-C | `41d17817842d8f63277c2574b33b36a10779ba59f27525c4a8d39e330f8c142a` |

- [Svalbard audio supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC10924940.1/41598_2024_56287_MOESM1_ESM.zip)
  SHA-256 `7fc0d9ecb55946eedfc6088ac2657c9e331b61f1876cae34c6895b416ce822e5`.
  The [PDF appendix](https://pmc-oa-opendata.s3.amazonaws.com/PMC10924940.1/41598_2024_56287_MOESM2_ESM.pdf)
  SHA-256 is `d76479f835e8a2ffa831273481b9c81ede19f70e49f99c0e967f76b67d6dc310`.
  We inspected public metadata, filename list, WAV headers and figure
  captions before scoring.
