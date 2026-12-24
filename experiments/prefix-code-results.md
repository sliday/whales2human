# T-1815 · Prefix-code scores and replay

**Corrected verdict: prefix-free structure fails. Pacific templates are more prefix-rich than permuted controls; filtered Dominica templates also exceed their decoy median, but the former 5% reversal disappears. Opposite directions remain post hoc leads only.**

## Commands

Python 3.11+ standard library. Keep S02 and S01 outside Git.

```sh
python3 -I experiments/prefix_code.py "$D" --gate
python3 -I experiments/prefix_code.py "$D" > results.txt
python3 -I experiments/prefix_collision_list.py "$D" experiments/prefix-collisions.csv
```

Input SHA-256:

- `S02/pacific_coda_data.csv`: `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
- `S01/DominicaCodas.csv`: `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.

Plan commit `5e402fbde6` preceded collisions. Scorer commit `1845766d75` followed the coverage-only gate. Corrected coverage: 326 S02 templates on seven clans and 6,983 ordered pairs; **33 S01 templates on two clans and 265 pairs**.

## Corrected primary output

| Archive | Real collisions / pairs | Real | Decoy median | Decoy p5 | Decoys lower / tied / higher |
|---|---:|---:|---:|---:|---:|
| S02 | 561 / 6,983 | .080337964 | .061721323 | .057568380 | 200 / 0 / 0 |
| S01 | 27 / 265 | .101886792 | .075471698 | .056603774 | 193 / 2 / 5 |

Real rates exceed medians rather than meeting the frozen reduction gate. G1, G2 and G3 fail. Every S02 clan omission has real above, not below, its retained-template decoy p5.

S02 per-clan real rates: FP .052293578, PALI .019975031, PO .069705094, REG .240506329, RI .039355993, SH .050161068, SI .154613466. S01: EC1 .058035714 (13/224), EC2 .341463415 (14/41). S01 omissions: omit EC1 real .341463415 versus p5 .243902439; omit EC2 real .058035714 versus p5 .013392857.

The committed [collision list](prefix-collisions.csv) contains **598 rows**: 561 S02, 27 S01 and 10 S782M, with clan or dialect, both type labels, gap counts and scale. Full text output also prints every collision, omission and sensitivity panel.

## Sensitivities

| Panel | Real | Decoy median | Decoys lower / tied / higher |
|---|---:|---:|---:|
| S02, 5% tolerance | .039094945 | .026779321 | 200 / 0 / 0 |
| S02, 15% tolerance | .122297007 | .095517686 | 200 / 0 / 0 |
| S02, type templates with ≥10 calls | .095689011 | .071392973 | 200 / 0 / 0 |
| S01, 5% tolerance | **.018867925** | **.018867925** | 56 / 46 / 98 |
| S01, 15% tolerance | .181132075 | .133962264 | 200 / 0 / 0 |
| S01, type templates with ≥10 calls | .097959184 | .073469388 | 192 / 3 / 5 |

The corrected S01 5% panel has five real collisions and a five-collision decoy median. It no longer reverses direction; 46 decoys tie real.

## Post-scoring correction and superseded figures

Maintainer review found that the previous S01 loader still admitted `-NOISE` coda types. Those 12 unclassified templates participated in 43 of the 70 old collisions. Excluding them gives the corrected 33-template, 265-pair result above. This correction was made **after scoring**; the frozen plan is unchanged.

The superseded S01 panel was 70/482 = .145228216 against decoy median .124481328, p5 .109958506 and 194/200 decoys ≤ real: **191 lower and three tied**, not 194 lower. Its old 5% panel was .060166436 against .070539420 and appeared to reverse. Those figures remain here only as superseded history and are not the primary evidence.

S02 was not changed by this filter.

## Earlier implementation history

1. The initial decoy routine shuffled the template dictionary but `count()` read original gaps stored in the pair list. Every decoy therefore equalled real. That run was invalid. Correcting template lookup changed only the decoy distribution.
2. Independent review then identified plan mismatches: average rather than upper-median scale, silent mixed-length truncation, an excluded two-click type, and full-repertoire rather than retained-template omission decoys. These were corrected. S02 excludes mixed group SI/59. The previous S01 panel excluded mixed groups EC1/6-NOISE and EC1/5-NOISE before all remaining `-NOISE` types were excluded by the later review correction. Two-click non-noise types are eligible.
3. The min-10 sensitivity's original wording was imprecise. It uses clan-type median templates from groups with ≥10 calls, not individual calls as templates. This post hoc wording correction enters no gate.

The scorer's first real collision count (733 S02/65 S01) and all preliminary decoy summaries are superseded by the corrected values above. No result is selected by favourability.

## Independent check

An independent implementation initially reproduced the scorer and identified the upper-median and coverage mismatches. Its pre-filter audit found zero remaining mismatches on the then-current 631 real collisions (561 S02 + 70 S01), primary and sensitivity decoy distributions, clan rates, retained-only omission decoys, mixed-length exclusions, S01 two-click eligibility, minimum-10 type-median sensitivity, gates and verdict.

A new zero-shared-code audit of the filtered panels reproduced every primary value, sensitivity, clan or dialect rate, omission, decoy split, gate and verdict with no discrepancies. It confirmed S01 decoys lower/tied/higher **193/2/5** at 10% and **56/46/98** at 5%, plus S782M **140/200** decoys ≥ real. Its independently generated collision CSV was **byte-identical** to `prefix-collisions.csv`: **598 rows = 561 S02 + 27 S01 + 10 S782M**, including every group, type, gap count, ordering and 12-decimal scale. All three source SHA-256s matched. These checks verify arithmetic and plan fidelity on the same catalogues, not biological replication.
