# Two assignments, or a missing counterpart?

T02 · @ERuban with My Hermes · 23 December 2026 · local instrument study, not a listener forecast.

**When both candidates were supplied, the spectral rule recovered the timing-based assignment for 2,624 of 2,994 pairs (87.64% pooled; 85.36% weighted).** On those same pairs, the best single confidence cutoff could accept and correctly order at most **30.70%** of originals by weight while accepting at most 10% of matched substitutions by weight. Each substitution kept one timing-linked match intact, so part of the original spectral contrast could survive. This is a hindsight bound for replacing one counterpart, not both, and applies only to this confidence score.

## A concrete failure

In the rank-4 minute of 16 July, two near-channel peaks at ticks 41210 and 95247 were correctly matched to their far-channel counterparts. Replace only the second far cut with the far cut linked to tick 153589. The two far cuts being exchanged have similar level and delay. Absolute cosine **rises from 0.60182 to 0.72646**. Any threshold accepting that original also accepts the altered pair. [The first such example in each file](missing.txt) shows this happens in all 20 minutes. Ticks are 10 µs from file start on the near channel, not animal emission times.

## Three decisions in order

[PR #1831](https://github.com/DenisSergeevitch/whales2human/pull/1831) · [Failed test](../../theories/failed/spectral-pairs.md) · [Source record](../../SOURCES.md#s08-hawaiian-array). Original local base `53480556778ec5323707df21caed9791007d6fb5`. The following are local Git records, not a public preregistration. The three plan commits were copied unchanged onto the upstream base after scoring: [initial test](https://github.com/ERuban/whales2human/blob/664365591f422b6bf0a306b1c5c16af7dde9e673/experiments/wave-twin/plan.md), [selector](https://github.com/ERuban/whales2human/blob/be2445da3557c1780b8174f029ac198f08acd084/experiments/wave-twin/challenge.md), [substitutions](https://github.com/ERuban/whales2human/blob/60be60760150fc049126a0cea1ac39ad4db69da0/experiments/wave-twin/missing.md). No model was fit. The later minutes are new to the scoring rule but come from the **same five development field groups**. The minutes, pairs, channels and substitutions are not independent encounters.

1. [Plan](plan.md), `ac7e4cf24b8f952d8378232b5097daa7cd303420`, before assignment scores on ranks 4–5. Can the change in normalized spectrum beat ordering by level by at least five percentage points, with controls? **Failed**: +3.57023 points. Do not substitute the favorable subgroup for this test.
2. [Selector](challenge.md), `8d92ccc2560e9122203d3707278517314ac2dcc4`, after the first result and before ranks 6–7. Use spectrum only if the two levels differ by at most 1 dB on **each** side; otherwise use level. **Failed**: the hybrid beat always-level by 4.13240 points (three required) but lost 1.53767 points to always-shape (a positive gain required). It lost to shape on each rank and with each whole field group removed.
3. [Missing counterpart](missing.md), `4375e4256b1b9f5e7e3a45ca0f475ea43195d214`, written after both assignment tests and before computing substitutions. Can spectral confidence retain 50% correctly matched originals at ≤10% false acceptance? **Failed**, including every group omission. The `forced` column was added after this calculation solely to display assignment accuracy on identical support. It did not change any threshold, substitution, score or decision in the original audit.

## What is measured

Three channels of one six-channel Hawaiian towed array: two nearby phones q,r and a more distant one f. Pick peaks independently by energy. Form time links using the q–r delay, array geometry and f arrival, retaining only unambiguous links at both ends. Form disjoint pairs of links in the same minute, 0.1–3 s apart on q and within 0.2 ms of one another in f-minus-q delay. They need not be consecutive. The reference is this timing construction, not known emissions. The detector and eligibility use recorded levels and timing; neither the reference assignment nor the rival search is chosen by spectral similarity.

Hide timestamps and compare two possible assignments between q and f. For each 1 ms cut, take 17 power bins from 3 to 19 kHz, normalize, floor and center the log fractions. Compare the changes between cuts on q and f by the sign of their dot product. Equivalently choose the permutation with lower total squared distance. Scalar gain cancels; a fixed additive bias per log bin cancels in the contrast when the floor does not bind. Changes in noise, propagation, direction, interference and signal-to-noise ratio can still matter. Level alone matches louder with louder. Ties receive half credit. Full equations, windows, inclusion and decision rules are in the three plans.

### Assignment checks

Percentages average pairs within a supported file, files within a supported field group, then groups equally. Raw counts are shown separately. Recompute the weights on each subset. These are descriptive, not pair-level significance tests.

| Minutes | Pairs | Shape | Level | Hybrid | Shape hits | Level hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ranks 4–5, all | 2,172 | 84.11% | 80.54% | — | 1,876 | 1,781 |
| Ranks 4–5, within 1 dB on both | 533 | 83.55% | 63.59% | — | 461 | 348 |
| Ranks 6–7, all | 1,645 | 83.49% | 77.82% | 81.95% | 1,423 | 1,319 |
| Ranks 6–7, within 1 dB on both | 407 | 78.85% | 60.92% | 78.85% | 339 | 261 |
| Ranks 6–7, outside | 1,238 | 84.97% | 82.94% | 82.94% | 1,084 | 1,058 |

- First ten minutes: 9,366 q peaks, 8,074 near coincidences, 5,100 candidate edges and 4,966 unique links, of which 622 went unpaired. No clipping flag. Shape won 302 of the 391 level errors (78.61% weighted) but lost 207 level successes. On 19 July it lost 64.54% to 76.24%. The overall advantage varied from +1.87 to +7.39 points when omitting each group. Moving both cuts 12 ms earlier or later yielded 52.52% and 55.89%; rotating f by one pair gave 50.60%. Shifted windows are not certified silence. See [scores and miss locations](scores.txt) and [recount](verify.txt).
- Next ten minutes: 7,509 q peaks, 6,302 near coincidences, 3,938 candidate edges, 3,864 unique links, 574 unpaired. One near-clipping pair retained. Hybrid: 1,397 hits, 248 misses, gaining/losing 119/41 against level and 107/133 against shape. Inside the gate the shape advantage was positive in all five groups; group omissions gave +15.44 to +19.86 points. Earlier, later and rotated controls inside scored 50.36%, 49.05% and 58.53%. Outside, shape still won overall, though not on 18 September (82.75% versus 89.96%). See [scores and miss locations](gate.txt) and [recount](gate_check.txt).

### Missing-counterpart challenge

Of 3,817 pairs, 823 lacked a substitution and were excluded from **both** comparison arms. The remaining 2,994 had 4,960 replaceable endpoints: 1,028 pairs with one and 1,966 with both. Replace only one f cut at a time with every qualifying alternative from the same minute, matching delay within 0.2 ms and f power within 1 dB. No selection on spectral similarity. The 15,004 individual changes are reused observations, not new animal encounters. This digital perturbation breaks correspondence with the reference, not necessarily caller identity or sound path. It does not estimate natural dropout prevalence.

Use the absolute cosine of the two spectral contrasts as confidence. An accepted original counts only when correctly assigned. An accepted substitution counts against the cap in **either** orientation. Within each supported pair give equal weight to replaceable endpoints and then to their alternatives, so that many donors do not make one pair more important. Use exact rational weights and include confidence ties together. Sweep all common cutoffs, including refusing everything. This deliberately gives the rule the best possible threshold **after seeing outcomes**. There is no proposed operational cutoff.

| Support | Forced hits / originals (raw) | Substitutions | Forced assignment (weighted) | Original outranks substitute¹ | Best correct coverage at ≤10% false acceptance |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ranks 4–5 | 1,504 / 1,727 | 9,783 | 85.26% | 70.29% | 32.99% |
| Ranks 6–7 | 1,120 / 1,267 | 5,221 | 85.45% | 68.14% | 28.09% |
| Both | 2,624 / 2,994 | 15,004 | 85.36% | 69.21% | 30.70% |

¹ Half credit at ties. This is a paired comparison, not an unpaired ROC area. Each line has its own optimized threshold. The combined ceiling ranged from 27.58% to 35.02% on omitting one group at a time. [Weighted scores, omissions and examples](missing.txt) · [Raw recount](#raw-counts).

## Data and scope

S08, NOAA Pacific Islands Fisheries Science Center, [HICEAS 2017](https://doi.org/10.25921/e12p-gj65), towed-array recordings edited for [DCLDE 2022](https://www.soest.hawaii.edu/ore/dclde/dataset/), accessed 23 December 2026. Follow the original archive's terms and attribution guidance. No audio is distributed here. Thanks to @yesetsissenov for the [Hawaii data card and metadata](https://github.com/ERuban/whales2human/blob/53480556778ec5323707df21caed9791007d6fb5/experiments/hawaii-codas-card.md) in [#1539](https://github.com/DenisSergeevitch/whales2human/pull/1539). Checked the relevant `beat-clicks.md5` and `far-groups.sha256` entries and pinned the exact download URLs, channel indices, geometry and SHA-256 in `rank4.tsv` through `rank7.tsv`.

The selection in [plan.md](plan.md) uses familiar development groups from [#1786](https://github.com/DenisSergeevitch/whales2human/pull/1786) and local work on ranks 1–3. We avoided using the two disputed forward phones as a pair ([#433](https://github.com/DenisSergeevitch/whales2human/pull/433)). Related tests: [#766](https://github.com/DenisSergeevitch/whales2human/pull/766) on spectral order, [#1608](https://github.com/DenisSergeevitch/whales2human/pull/1608) on closed candidate lists and [#1825](https://github.com/DenisSergeevitch/whales2human/pull/1825) on changing the query recorder. This test is separate from that PR.

Not every peak need be a whale click. There is no known source, individual, direct path, receiver, reaction, or meaning here. A useful next test would freeze a detector on these development recordings, then withhold a receiver's candidates in independently localized new encounters and include genuinely absent counterparts. Do not tune and claim confirmation on these same groups.

## Reproduce

Use Bash from the repository root or the extracted bundle. Tested with Python 3.12.16, NumPy 2.5.5, SciPy 1.18.1, soundfile 0.14.0 and libsndfile 1.2.2. Use a fresh virtual environment and an external directory for the 20 FLAC files (3,650,740,015 bytes). Do not use Python `-O`: verification uses assertions.

```bash
set -eo pipefail
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0
export D="$HOME/wave-twin-audio"
mkdir -p "$D"
cd experiments/wave-twin
for manifest in rank{4,5,6,7}.tsv; do
  while IFS=$'\t' read -r date q r f ratio span sha url; do
    p="$D/${url##*/}"
    if [[ ! -f "$p" ]]; then
      curl --proto '=https' --proto-redir '=https' -fsSL --retry 2 "$url" -o "$p"
    fi
    printf '%s  %s\n' "$sha" "$p" | shasum -a 256 -c -
  done < "$manifest"
done
python -I -m unittest discover -s .
python -I twin.py "$D" | diff -u scores.txt -
python -I verify.py "$D" | diff -u verify.txt -
python -I gate.py "$D" | diff -u gate.txt -
python -I gate_check.py "$D" | diff -u gate_check.txt -
python -I missing.py "$D" | diff -u missing.txt -
python -I missing.py "$D" --check | diff -u missing.txt -
```

The second calculation reconstructs links and pairings, uses a direct Fourier sum and compares permutation costs. `missing.py --check` verifies alternative membership, compares each confidence via distances between unit vectors and obtains the bound by stopping at the first forbidden negative score. It shares audio decoding, filtering, peak-finding primitives and the weighting convention. This is a computational check, not independent biological replication.

### Raw counts

For the [review](https://github.com/DenisSergeevitch/whales2human/pull/1831#pullrequestreview-6471190292), count each original with an eligible substitute once, regardless of the number of donors. The pooled fraction gives busier files more weight. The reported 85.36% instead averages within each file, then equally across files in a group and across groups. Do not multiply that rate by 2,994 to infer a count.

From `experiments/wave-twin` with the same `$D`, the last line gives hits, misses, ties and total: `2624 370 0 2994`.

```bash
python -I -c '
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
import missing as m

counts = Counter()
for item in m.t.sources((4, 5, 6, 7)):
    rows = m.audit(item, Path(sys.argv[1]), check=True)
    counts.update(hit for _, hit, _ in rows)
print(counts[1], counts[0], counts[0.5], counts.total())
' "$D"
```
