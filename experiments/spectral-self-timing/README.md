# Reproduce T-2683 · Same-wearer spectral timing

The [evidence-gap report](../../theories/current/spectral-self-timing.md) follows the [frozen plan](plan.md). The same-wearer sample fell below all three coverage requirements.

## Inputs

Keep both files outside the repository. Use the pinned [S19A retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) and pinned [S58B `codamd.csv`](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/codamd.csv). The scripts verify these SHA-256 values:

| Input | SHA-256 |
| --- | --- |
| S19A | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| S58B `codamd.csv` | `e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899` |

The source ledger identifies the original teams and states that separate table terms are unclear. This repository links to the files and does not redistribute them.

## Run

With Python 3.11 or newer, from the repository root:

```sh
python3 -I experiments/spectral-self-timing/score.py /path/to/dswp-2014-2016-retagged-maor-2025.csv /path/to/codamd.csv > /tmp/self-score.json
python3 -I experiments/spectral-self-timing/check.py /path/to/dswp-2014-2016-retagged-maor-2025.csv /path/to/codamd.csv > /tmp/self-check.json
```

`score.py` uses `csv.DictReader`; `check.py` has an independent RFC 4180 reader. Both verified the same pinned hashes and returned 1,142 joined focal labels, 527 eligible non-overlapping triggers, 16 pairs on four dates, no shared next-target pair, and pair-list SHA-256 `6d60b5e9073c23e33a97e3fdca799a2f79ac47f23b0372b52713cb781fdf50ab`.

## Result

The floor requires 30 pairs, six dates and five pairs on every date. Only 16 pairs on four dates qualified, with pair counts 1, 3, 4 and 8. Both scripts report an evidence gap and stop before inference.

## Review on 24 December 2026

The earlier scorer formed pair contrasts and date means internally before checking coverage. It never reported them or computed an overall estimate, interval or p-value. The revised scorer checks coverage first. If it passes, agreement means the date mean has the same nonzero sign as the overall estimate. The old code counted negative dates only. Neither version reached this decision rule on these inputs. The independent recount checks eligibility, targets and coverage only.

Both programs now emit `counts_by_date_and_label` for all 14 dates. Their JSON outputs agree, including every status and the pair hash. On these records counting endpoint-only contact as overlap also gives 527 eligible triggers and the same 16 pairs. This last check was done after review.
