# A first-day coda does not reliably identify a new label's unit

The recorded unit and at least one rival were available at the same click count for only **10 of 30 IDs**. On these 503 calls, normalized interval shape matches the unit 38.2% by equal ID versus 47.0% for duration. Each supported ID comes from a different date, so equal-date scores coincide. Shape trails duration by 0.68–20.88 percentage points after every single test-date omission. The planned comparison fails.

## Natural coverage

Of 904 calls on the earliest raw date per positive four-digit S01 ID excluding 9999, 859 pass timing, single-unit and duplicate checks on 20 dates. Training uses only earlier named, non-noise examples. No target ID enters prior named templates. Test inputs use one coda's timing and click count, without its unit, ID, type, tag or peers.

* At least two units compete on 674 calls across 20 IDs and 15 dates. The true unit is missing on 171 of these calls (13 IDs, nine dates). Shape and duration each issue 171 wrong units there. IDs can have different support by click count.
* On 118 calls no units are available, and 67 have only one. Withholding on both leaves 67 correct, 607 wrong and 185 withheld by shape overall. The true unit is absent on 338 of 859 calls.
* Three dates have multiple units among all raw named calls. Only 33 competitive calls with the true unit present fall on them, across three IDs. Shape gets 10 and duration 19. Only March 19, 2015 has two units among eligible first-day queries themselves. Of 29 calls, 21 have the correct unit with competition, all 6070. Post hoc, 14 earlier pooled 6070/6068 mentions make its novelty uncertain. Excluding 6070 gives 39.8% shape and 46.4% duration. Pooled rows never entered training.

## What supplies the discrimination?

For the 503 supported calls, accuracy counts abstentions as misses. Frequency controls use the same click count. Uniform is the exact expectation across available units. All remaining rules use the nearest historical mean or a frequency maximum as specified in the [plan](id-unitfirst-plan.md).

| Rule | Correct | Withheld | Equal ID |
|---|---:|---:|---:|
| Unit shape |67|0|38.2%|
| Unit duration |92|0|47.0%|
| Most calls |27|0|14.6%|
| Most dates |34|0|20.0%|
| Uniform |84.12|0|23.4%|
| Individual shape |47|0|31.6%|
| Inferred type repertoire |28|115|17.2%|
| Unit shape within inferred type |35|24|23.0%|
| Individual shape within inferred type |121|24|18.3%|

On the 430 calls with the true unit and rivals also available within inferred type (nine IDs), equal-ID scores are 25.6% for repertoire, 30.8% for within-type unit shape and 27.2% for within-type individual shape. Duration on the original count-only gallery reaches 47.4% there. These are descriptive rule comparisons. The routed subset changes the competitors. The 121 individual-template hits include 100 for 5586 alone. This ID supplies 370 of 503 calls. Pooled shape hits fall below uniform expectation despite beating it by equal ID under every date omission.

With non-noise query labels only, 460 calls on nine supported dates remain. Shape gives 33.1% and duration 52.5% by ID. On all late supported calls (435 across three IDs in 2014–16), scores fall to 14.9% and 23.6%. Earlier calls give 48.2% and 57.0% across seven IDs.

## Limits and replay

Sourceunitcue used deployment starts, unit-pairs used held samples and contextheld used S24G day peers. This replay targets exact catalogue first labels on familiar S01 encounters. S01 lacks a validated first call clock for this panel. The duplicate screen uses the complete day. First label occurrence cannot establish physical arrival or acoustic source. Dependence within date and large differences in support preclude treating calls as independent tests.

[Script](id_unitfirst.py) · [First dates](id-unitfirst-first.csv) · [Decisions](id-unitfirst-queries.csv) · [IDs, days and support](id-unitfirst-summary.csv) · [Omission and ambiguity checks](id-unitfirst.txt)

[Earlier calls with no individual ID](id-unitunlabeled.md) expand competitive coverage from 503 to 602 calls. Shape hits on the original 503 drop from 67 to 27. The added records lack independent per-call localization.

[Separating new candidates from changed averages](id-unitcost.md) shows that adding only previously missing groups recovers 32 correct answers and loses 20 elsewhere. In total this exchanges 70 abstentions for 12 additional hits and 58 additional errors.

[Grouping an anonymous caller’s first-day codas](id-unitbag.md) supplies extra information. The joint count and duration rule identifies the unit correctly for 2 of 11 supported IDs, tying the rhythm vote and historical frequency. Seventeen IDs have no represented unit and two have no competing unit.

## Replay

From the repository root use Python 3.11 and `../inputs/S01/DominicaCodas.csv` from Sharma et al. and the Dominica Sperm Whale Project ([S01](../SOURCES.md#s01-dominica-dialogues)). The script verifies the input checksum.

```sh
python3 -IB experiments/id_unitfirst.py ../inputs | diff - experiments/id-unitfirst.txt
git diff --exit-code -- 'experiments/id-unitfirst-*.csv'
```
