# T-1779 · Complement-rhythm result

**The frozen contrast code failed.** Exchanging the previous coda's longest and shortest gaps did not predict the next coda. On seven reused S01 dates the strict role-2 equal-date combined contrast was **−0.038647089**; all three required component gains were negative. The planned two-sided exact sign-flip test over the seven date values gave **p = 0.03125**, in the direction against the complement.

- Owner: @siriusfreak · [PR #1779](https://github.com/DenisSergeevitch/whales2human/pull/1779)
- [Frozen plan](complement-rhythm-plan.md), commit `3a089e0b98`, before any complement score
- Scorer committed in `b0c93a8989` after a gate and before reading outcomes
- Parent control: [T-1775](https://github.com/DenisSergeevitch/whales2human/pull/1775), which tested time reversal rather than rank inversion
- Reused exploratory annotations, not independent biological replication

## Commands

Raw inputs remain outside Git. The exact pinned downloads are:

```sh
curl -fsSL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o /tmp/complement/S01.csv
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o /tmp/complement/S19A.csv
python3 -I experiments/complement_rhythm.py --self-test
python3 -I experiments/complement_rhythm.py --s01 /tmp/complement/S01.csv --gate
python3 -I experiments/complement_rhythm.py --s01 /tmp/complement/S01.csv \
  --s19a /tmp/complement/S19A.csv --rows /tmp/complement/rows.csv
```

Expected SHA-256s are `1856c8bf…15da2` for S01 and `17b37605…69856` for S19A. The first full command stopped on an S19A row whose click count exceeded the available ICI columns; the parser was changed only to abstain on that malformed row (`KeyError`), and the complete command was rerun. No selection threshold or outcome formula changed.

## Review correction before publication

The first implementation admitted every non-role-1 A, although the frozen plan specifies role 2. An independent reconstruction caught this after scoring. That variant produced 205 S01 exchanges and combined −0.038494982. It is preserved in the branch history but **is not the primary result**. Restricting A to role 2 as planned gives 177 exchanges and the table below. The verdict is unchanged. The independent checker then repeated the strict comparison.

The shape text is also clarified without changing numbers: normalized cumulative click time is interpolated at quarter **click-index positions**, not at absolute-time quarters.

2026-12-23 maintainer review corrected three reporting/analysis errors without changing the frozen plan or primary contrast. The sign-flip test now enumerates all 128 sign assignments and compares the absolute signed sum of the seven date-level combined values with the observed absolute sum, rather than counting positive signs. The S19A panel now selects only synchronized tag `sw103a`; the earlier whole-table panel mixed tags and dates and is withdrawn. The role-1-overlap audit and its strict 60-exchange subset are reported below.

## Main result

Errors are mean squared differences of normalized cumulative click positions; lower is better. `E_C` is the proposed complement. `E_D` averages equally complemented decoys from the same recording and role.

| Date | Exchanges | E_C | E_F forward | E_R reverse | E_H history | E_D decoys | Combined |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 5 | 0.002176 | 0.006786 | 0.002702 | 0.001397 | 0.001424 | +0.001027 |
| 2014-04-24 | 9 | 0.082757 | 0.000373 | 0.083579 | 0.000074 | 0.079319 | −0.056168 |
| 2014-04-29 | 1 | 0.084589 | 0.002402 | 0.084589 | 0.000062 | 0.080346 | −0.056986 |
| 2015-03-02 | 73 | 0.062419 | 0.004316 | 0.063774 | 0.002092 | 0.060016 | −0.040278 |
| 2015-03-19 | 11 | 0.064327 | 0.001733 | 0.064570 | 0.001121 | 0.057900 | −0.044076 |
| 2015-03-26 | 49 | 0.057811 | 0.004449 | 0.057709 | 0.002237 | 0.050220 | −0.038842 |
| 2015-03-31 | 29 | 0.053481 | 0.001879 | 0.056582 | 0.000302 | 0.052640 | −0.035207 |
| **Equal date** | **177** | **0.058223** | **0.003134** | **0.059072** | **0.001041** | **0.054552** | **−0.038647** |

The component contrasts are forward − complement **−0.055089**, history − complement **−0.057182**, and decoys − complement **−0.003671**. Complement has slightly lower equal-date error than reverse (E_C **0.058223** < E_R **0.059072**; lower is better): it is lower on five dates, tied on one and higher only on 2015-03-26. Six of seven dates have negative combined contrast. The only positive date has five exchanges and still favors history and decoys over complement. The two-sided exact sign-flip p-value over the seven date values is **0.03125** (4/128 assignments), against the complement.

Role 1 also called during A in **117 of 177** exchanges, including the exchange whose A is source row 16. Thus B's selected previous coda was often not role 1's latest coda at A's end. In the other **60** exchanges, with no role-1 coda overlapping A, the combined contrast was **−0.038491**, still negative on **six of seven dates**. This is a disclosed sensitivity subset; the original 177-exchange primary contrast and leave-one-date-out analysis are unchanged.

Every leave-one-date-out value is negative: **−0.045259, −0.035727, −0.035591, −0.038375, −0.037742, −0.038615, −0.039220**. Removing the dominant 2015-03-02 group of 73 exchanges leaves −0.038375. Thus no single date creates the failure.

## Eligibility and transfer

S01 supplied 2,491 selected-tag rows and 2,359 valid codas. Scored exchanges by date were **5, 9, 1, 73, 11, 49, 29 = 177**. Exclusions were printed for delay, intervening codas, duplicate B, missing/old history, indistinguishable forward/complement shapes and too few decoys. One date has one exchange; equal-date weighting prevents it from dominating the total but does not make it an independent encounter estimate.

Selecting only synchronized S19A tag `sw103a` on 2016-04-12 supplied 134 parsed rows, 125 valid codas and **one** eligible exchange. Its errors were E_C 0.003934, E_F 0.002667, E_R 0.003934, E_H 0.000055 and E_D 0.000813; combined **−0.002755**. One exchange on one date is **too few to judge** and is not transfer. S19A also reuses annotation decisions and overlapping encounters.

## Interpretation and limits

The selected history predictor has the lowest error, but in 117 exchanges another role-1 call overlaps A, so it is not always the latest role-1 coda by response time. Forward A is second. Rank inversion is slightly better than time reversal on equal-date error and worse than matched decoy inversions. The result rejects this exact longest-to-shortest contrast rule; it does not reject every possible complementary rhythm or prove that whales cannot use contrast.

Roles, callers, reception, echoes and annotation completeness are not independently verified. Repeated exchanges on one recording are correlated. S01 and S19A have been extensively examined, so even a positive result would have required untouched encounters. No hearing, intention, grammar or translation is inferred.

The synthetic self-test verifies exact planted-complement recovery, preservation of sorted gaps, magnitude-based sign flips and separation from forward/reverse/history/decoys. Across both raw files the independent checker verified gap-multiset preservation exactly and span preservation to 4.44×10⁻¹⁶. Strict S01 agreement was **177/177 rows**, with zero score difference at 12-decimal manifest precision; independent combined −0.038647089367. Per-date, equal-date and leave-one-out differences were below 4.9×10⁻¹⁰. The corrected independent check also reproduces sign-flip **4/128 = 0.03125**, the **117/60** overlap split and strict combined −0.038490942, and the one `sw103a` exchange at −0.002755375; every corrected manifest field agrees.
