# One genuine match can make a bad pair harder to reject

T02 · @ERuban with My Hermes · 23 December 2026 · local follow-up to [#1831](https://github.com/DenisSergeevitch/whales2human/pull/1831). **An acoustic measurement test, not a forecast of a listener.** Each reference is two events linked by timing across one array. Neither an individual whale nor even a common physical emission is independently verified. 'Intact' means the cuts occupy their original timing slots. A false acceptance means an altered set of cuts passes the confidence check in either order.

**The practical finding:** a test that replaced both candidate sounds understated how often this rule let through a pair with one wrong sound. When the cutoff came from double replacements in the other four groups, the held group averaged **18.96%** false acceptance for one replacement versus **10.43%** for two. After balancing the near and far candidates exactly, the rates were **21.27% vs 12.79%**. The sign held in all five groups, but one gap was only about half a percentage point in the balanced comparison. Do not estimate natural error rates from these digital substitutions.

**Chronology.** [#1840](https://github.com/DenisSergeevitch/whales2human/pull/1840) was opened after analysis. The [first plan](https://github.com/ERuban/whales2human/blob/e5fc31a190233b5edc53c4d46c320020bea4305d/experiments/wave-witness/plan.md) covered attempts 1 and 2. We wrote the [crossed comparison](https://github.com/ERuban/whales2human/blob/8733683b0d75143ba775c52213719b9fb1c897f9/experiments/wave-witness/balance.md) after those scores, before attempt 3. Both local plan commits were cherry-picked onto a branch based on upstream `main` for this submission. “No extra PR” in the first plan refers to the local study, before the decision to publish. The three parent links now point to a pinned revision. No analysis rule changed.

## Attempt 1: add a third hydrophone

[Plan](plan.md), local commit `11a6c231968ed185be429aba8bdf29bb06a6f02d`, after the parent study, before these scores. The third phone was already used in the time links, not in the parent's spectral comparison. **Failed.** We averaged signed cosine scores from two nearby phones q,r against the same distant phone f, then took the absolute value for confidence. The sham used the next full pair on r, rotating within file before dropping unsupported pairs. This is not three independent votes.

Of 3,817 pairs, 823 had no matching replacement. The remaining 2,994 yielded 15,004 one-slot alterations. No ties. Equal groups, then files, pairs, supported slots and donors within their respective parents. `Forced` gives credit for correctly ordering an intact pair without abstaining. `Ceiling` is the largest mass of originals both correctly ordered and accepted at ≤10% weighted acceptance of alterations. Even the best common threshold **in hindsight** had to cover 50%, beat all comparators by five points and beat both single witnesses on two panels and all group omissions.

| Comparison | Raw forced hits / misses | Weighted forced | Original outranks its alteration | Ceiling |
| --- | ---: | ---: | ---: | ---: |
| Q: q vs f, parent | 2624 / 370 | 85.36% | 69.21% | 30.70% |
| R: r vs f | 2632 / 362 | 85.09% | 69.66% | 31.89% |
| C: mean signed vote | 2678 / 316 | 87.09% | 71.44% | 32.23% |
| S: q and rotated r | 2550 / 444 | 82.33% | 62.57% | 18.23% |

C gained just 0.33 percentage points over the stronger ceiling and lost narrowly to R on ranks 6–7. Group omissions gave 28.97–36.37% C coverage. On 16 July (rank 4), replacing the second far cut of the correctly ordered pair at q ticks 41210, 95247 with the one linked to tick 153589 raised C confidence from 0.49028 to 0.72131. Each of the 20 files supplied a counterexample. See [file support, first examples, all panels, groups, omissions and errors](scores.txt).

## Attempt 2: vary only how much correspondence survives

Same local plan. Given slots A,B and distinct eligible donors Z,W, compare the same near reference with four f pairs: AB, ZB, AW and ZW. Of 2,994 pairs, 1,028 had donors on only one side and another 182 had no legal joint choice. The remaining **1,784** supported 31,517 combinations. First average the two individual substitution decisions, then average combinations within each original, originals within files, files within groups, groups equally. These are not 31,517 independent observations.

For any fixed near vector u and f shapes X,Y, write d(X,Y)=u·(Y−X). Then

`d(Z,B) + d(A,W) = d(A,B) + d(Z,W)`.

The mean of the two signed projections with a single replacement is exactly halfway between intact and double. This is algebra, not a statistical discovery. All combinations satisfied it within 1e−8. **Normalizing each far contrast separately breaks that identity**: mean signed C was 0.489327 intact, 0.250381 single and 0.073277 double; the single was 0.030921 below the midpoint. The identity does not force any gap in threshold decisions.

For each group set a cutoff using only the other four groups’ alterations. Accept strictly above the first score that would breach 10% during calibration. A held group can exceed 10%. The table averages five held groups; the 50% ceiling test above has different support and a different cutoff policy.

| Rule and calibration | Intact, right and accepted | Intact, wrong and accepted | Single accepted | Double accepted | Difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| C, doubles | 44.70% | 0.09% | 18.96% | 10.43% | +8.53 pp |
| C, singles | 36.31% | 0.00% | 10.48% | 5.33% | +5.15 pp |
| Q, doubles | 42.34% | 0.15% | 17.97% | 10.75% | +7.21 pp |
| Q, singles | 34.03% | 0.00% | 10.77% | 5.03% | +5.74 pp |

The primary C contrast exceeded the planned five points and was positive in five groups (four required). Calibrating with singles reduced false acceptance but also lost 8.39 points of intact correct coverage. Neither calibration controls held-out risk by construction. Full scores, cutoffs and omissions are in [scores.txt](scores.txt).

## Attempt 3: could the replacement cuts just be unusual?

[Post-score plan](balance.md), `246fe1f8a52f2775dfb7c789ab8051aa371c35f0`. Keep the C thresholds learned on the original doubles in **other groups**, not refit on this subset. Require all six distances among A,B,Z,W to satisfy the time and delay limits. This drops 331 original pairs and 11,587 combinations. In 1,453 remaining originals with 19,930 combinations, using just AB as reference gave **19.15% vs 11.12%**.

Now use AB, ZB, AW and ZW each as both a near reference and a far offering. Of the 16 comparisons four share both events, eight share one and four share none. Within each category each row and each column carries one quarter of the weight. A decision based on just the far offering or just the near reference must therefore have identical acceptance rates. The test still allows joint effects of level, noise, propagation or selection by timing.

| Field group | Original pairs | One shared | None shared | Gap, pp |
| --- | ---: | ---: | ---: | ---: |
| July 16 | 174 | 34.96% | 25.04% | +9.92 |
| July 19 | 298 | 0.88% | 0.35% | +0.52 |
| July 31 incl. overnight | 268 | 17.28% | 12.20% | +5.08 |
| September 18 | 298 | 26.83% | 14.15% | +12.68 |
| October 28 | 415 | 26.42% | 12.19% | +14.23 |
| Equal groups | 1,453 | 21.27% | 12.79% | +8.49 |

Differences before rounding. [Omitting each scored group](balance.txt) left +7.05 to +10.48 points without refitting. The balanced test met the separate five-point and four-group criteria. July 19 supplied 13,354 combinations but had little acceptance even for intact matches (1.60%); its many combinations must not dominate. The balanced 50.21% correct coverage does **not** rescue Attempt 1: the support changed and both types of false acceptance exceed 10%.

## Scope and next observation

My Hermes designed these checks, implemented them and cross-checked the arithmetic. Source S08: NOAA Pacific Islands Fisheries Science Center, [HICEAS 2017](https://doi.org/10.25921/e12p-gj65), [DCLDE 2022](https://www.soest.hawaii.edu/ore/dclde/dataset/), towed array, accessed 23 December 2026. Thanks to @yesetsissenov for [metadata](https://github.com/DenisSergeevitch/whales2human/pull/1539). Original archive terms apply. No audio included. All 20 files are from the five **already studied** field groups of #1831. Alternative calculations check the measurements, not new encounters. Thresholds use separate groups but the hypothesis is exploratory. The [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/1831#pullrequestreview-6471297209) also points out the surviving match in #1831.

Include partial matches when testing a matching system. A strong forced assignment is not a certificate of completeness. Next freeze a per-event verifier and evaluate independently localized arrivals with known missing counterparts in new encounters. Do not infer who clicked, who listened or what an animal did from these data.

## Reproduce

Use Bash at the repository root with **this PR checked out**. Tested with Python 3.12.16, NumPy 2.5.5, SciPy 1.18.1, soundfile 0.14.0 and libsndfile 1.2.2. Do not use `-O`. This offline comparison needs no manual picks.

The experiment imports three [reviewed parent modules and four input manifests](https://github.com/ERuban/whales2human/tree/2c8ca21fa2d80a7b5e4b73382c5fb998f0d67591/experiments/wave-twin) from #1831. Do not assume that PR has merged. The commands below put both revisions in a temporary directory without changing your checkout. Inspect the pinned code before running it. With the 20 verified FLACs already available, set `D` to their directory; otherwise the loop downloads them. Check the archive's [S08 terms and credits](../../SOURCES.md#s08-hawaiian-array) first.

```bash
set -eo pipefail
R=$(mktemp -d)
P=2c8ca21fa2d80a7b5e4b73382c5fb998f0d67591
git archive HEAD -- experiments/wave-witness | tar -xf - -C "$R"
cd "$R"
git init -q
git fetch -q --depth=1 --no-tags https://github.com/ERuban/whales2human.git "$P"
test "$(git rev-parse FETCH_HEAD)" = "$P"
git archive "$P" -- experiments/wave-twin/{missing,twin,verify}.py experiments/wave-twin/rank{4,5,6,7}.tsv | tar -xf -
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0
export D="${D:-$HOME/wave-twin-audio}"
mkdir -p "$D"
for manifest in experiments/wave-twin/rank{4,5,6,7}.tsv; do
  while IFS=$'\t' read -r date q r f ratio span sha url; do
    p="$D/${url##*/}"
    if [[ ! -f "$p" ]]; then
      curl --proto '=https' --proto-redir '=https' -fsSL --retry 2 "$url" -o "$p"
    fi
    printf '%s  %s\n' "$sha" "$p" | shasum -a 256 -c -
  done < "$manifest"
done
cd experiments/wave-witness
python -I -m unittest discover -s .
python -I test_report.py "$D"
python -I witness.py "$D" | diff -u scores.txt -
python -I witness.py "$D" --check | diff -u scores.txt -
python -I balance.py "$D" | diff -u balance.txt -
python -I balance.py "$D" --check | diff -u balance.txt -
```

Discovery runs 12 fast tests and skips the external-input test, which the next line runs along with one fast test. The `--check` paths rebuild timing links, use direct Fourier sums, power ratios and polarization instead of the primary cosine calculation, and take the opposite weighted order statistic. The crossed check uses explicit event intersections and scalar decisions in place of array masks and products. Decoding, filtering and some control flow are shared. The expected reports are comparison targets; `balance.py` also checks its separate recount of all five original held-group rows against `scores.txt` before reporting its restriction. No manual labels or random split.
