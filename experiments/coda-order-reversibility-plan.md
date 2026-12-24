# Pre-registered Plan · Deterministic call order, A-B-A return, and time reversibility across three non-Pacific catalogues and single callers

Owner: `@Against61` · Branch: `research/coda-order-reversibility` · Parent: [T-1805 Order of calls beyond repeats, no direction in the Pacific](https://github.com/DenisSergeevitch/whales2human/pull/1805) (`@boris-timofeenko`, `theories/current/call-entropy.md`) · Chronological audit reference: [T-1459](https://github.com/DenisSergeevitch/whales2human/pull/1459) (`theories/failed/session-trend.md`) · Frozen **before** downloading or inspecting `S782M`, `S28V`, or `S03`, and before scoring any sequence order or reversibility metric.

## 1. Scientific question and scope

[T-1805](https://github.com/DenisSergeevitch/whales2human/pull/1805) reported on seven Pacific clans (`S02`, 23,348 codas) and 14 Dominica days (`S19A`, 2,930 codas) that sperm whale coda sequences retain order beyond exact repeats (`+0.056` to `+0.222` bits/coda), partly through `A-B-A` return, while showing no forward-vs-backward direction in the Pacific (`p = 0.52`). Two decisive gaps remained open:

1. **Independent non-Pacific collections without random `k-means` letters:** `T-1805` explicitly proposed as its *Next decisive test* freezing **click counts as the only letters** (removing `k-means` seed dependence), cutting out **both exact repeats and `±1`-click neighbors** (removing missed/extra-click miscounts), and testing whether `A-B-A` return and residual order persist — and whether sequences remain time-reversible (`p >= 0.025`) — on unseen clans/regions. Three independent non-Pacific catalogues have never been scored for sequence entropy, `A-B-A` return, or time reversibility:
   - **Mediterranean (`S782M`)** — Balearic and Hellenic dialects (Hersh et al. 2026, CC BY-SA 4.0)
   - **Eastern Caribbean 2018–2020 (`S28V`)** — multi-island survey including clan `EC2` absent from `S19A` (Vachon et al. 2022, CC BY 4.0; excluding the 2005–2010 click-sorted years identified by `T-1459` and excluding 2014–2016 Dominica years overlapping `S19A`)
   - **Galápagos (`S03`)** — separate 2026 archive (Beguš 2026, OSF)
2. **Deterministic resolution of Dominica single-caller direction & single-whale vs. two-whale decomposition:** In `T-1805`, Dominica single-caller forward-vs-backward direction was left *undecided* because `k-means` random starts moved `p` between `0.002` and `0.185` (median `0.058`, whole days reversed). Replacing `k-means` with deterministic click-count (`COUNT`) and deterministic rhythm-shape (`RHYTHM_DET`) alphabets on `S19A` (14 parsed dates, one tag per day) and `S04` (May 2018 tags, 2 dates) eliminates seed instability completely, and comparing **single focal callers** against **all voices pooled chronologically** in the exact same recordings directly measures how much `A-B-A` return and order comes from one whale switching versus two whales alternating.

**Explicit progress-bar scope:** This study tests statistical sequence structure (within-sequence order, `A-B-A` return, and time-reversibility) across coda catalogues and single-caller series, without forecasting another whale's behavioral response or establishing a new call-ending rule. Regardless of outcome, **no published discovery changes and no translation progress-bar check moves.**

## 2. Prediction vs. competing explanations

| Axis | `H_return` (Reversible local motif / `A-B-A` switching) | `H_grammar` (Directed asymmetric transition rules) | Rival 1 (`H_miscount`: `±1`-click detection error) | Rival 2 (`H_two_whales`: two callers taking turns with fixed types) | Rival 3 (`H_sort` / `H_drift`: catalogue sorting or slow day drift) |
| --- | --- | --- | --- | --- | --- |
| **Mechanism** | Callers move back and forth among a small active set (`A-B-A` return), symmetric in time. | Asymmetric rule ("after A comes B" more than "after B comes A"). | Missed/added single click turns `5-5-5` into `5-4-5`, creating fake `A-B-A` return. | Whale 1 repeats type `A`, Whale 2 repeats type `B` → interleaved `A-B-A-B`. | Catalogue rows sorted by `nClicks` (as in `S28V` 2005–2010) or slow repertoire drift over hours. |
| **Order (`ABA` & `LZ_gain`) after `no-repeat + no-±1` within blocks of 10** | **Positive** (`ABA` excess and `LZ_gain > 0`, `p <= 0.01`). | **Positive** (`LZ_gain > 0`, `p <= 0.01`). | **Collapses to null** (`p > 0.05`) once `|c_i - c_{i-1}| <= 1` neighbors are collapsed and forbidden in shuffles. | Positive in **pooled-voice** records, **absent** in **single-focal-caller** series (`S19A`/`S04`). | **Collapses** once sorted days (`down/shuffled < 0.50`) are removed and swaps are restricted to blocks of 10 (and 4). |
| **Time direction (`forward vs backward`, whole-day flip)** | **Null / reversible** (`p >= 0.025`). | **Asymmetric** (`p < 0.025`, consistent across days). | Null. | Null (`A-B-A-B` reads the same backward). | Artificial asymmetry if sorted by `nClicks`; null once sorted days excluded. |
| **Disagreement test** | Primary Test 1 (`S782M`, `S28V 2018–2020`, `S03`) + Primary Test 2 (whole-day reversal) + `S19A`/`S04` single-caller vs. pooled-voice contrast. | Whole-day reversal `T_asym` (`10,000` draws) on deterministic `COUNT` and `RHYTHM_DET`. | Compare `no-repeat` vs. strict `no-repeat + no-±1` (`|a - b| <= 1` collapsed & forbidden). | Direct paired comparison of `Focal == 1` vs. `by-Whale` vs. `all-voices-pooled` on identical `S19A` & `S04` recordings. | Pre-scoring chronological sort audit (`down / shuffled >= 0.50`) + block-10 and block-4 constrained shuffles. |

## 3. Data provenance, overlap audit, and prior exposure

All 31 external inputs are pinned by SHA-256 in `experiments/coda-order-reversibility.sha256` and kept strictly outside the repository. **Zero bytes of `S782M`, `S28V`, or `S03` were downloaded or read before this commit.**

| Source ID | Collection & Region | File(s) | Chronological Key & Overlap Rules | Prior Exposure |
| --- | --- | --- | --- | --- |
| [S782M](../SOURCES.md#s782m-mediterranean-dialects) | Mediterranean (`Balearic` & `Hellenic`, Hersh et al. 2026, CC BY-SA 4.0) | `S782M/mediterranean_codas.csv` (`hvj6k`) | `codacontam == "clean"`, sorted by integer `codanum` within `(loc, date)` (and sensitivity within `file`). Completely independent sea from Pacific (`S02`) and Dominica (`S19A`). | Used in `T-782`, `T-805`, `T-840`, `T-1459` (chronology audited: 64 days, ratio `0.76`, 6 days `< 0.50`), `T-1762`. **Never scored for sequence entropy, `A-B-A`, or reversibility.** |
| [S28V](../SOURCES.md#s28v-caribbean-repertoires) | Eastern Caribbean (`EC1` & `EC2`, Vachon et al. 2022, CC BY 4.0) | `S28V/rsos211737_si_002.xlsx` (sheet `FULL`) | **Primary window:** `Year in {2018, 2019, 2020}` (post-2016 multi-island survey, zero overlap with `S19A` 2014–2016 and excluding click-sorted 2005–2010 from `T-1459`). Sorted by sheet row order within `(LocName, Year, Month, Day)`. **Sensitivity S-early:** `1981–1995` and `2011–2012` reported separately. | Used in `T-358`, `T-1459` (2005–2010 sorted artifact documented), `T-1489`, `T-1762`. **Never scored for sequence entropy, `A-B-A`, or reversibility.** |
| [S03](../SOURCES.md#s03-galapagos-codas) | Galápagos (Beguš 2026, OSF) | `S03/codasp.galapagos.20260423.csv` (`tgn2u`) | Sorted by numeric suffix of `codanum` within `date`. Note: separate release from `S02` (though `SOURCES.md` notes `S02` also contains some Galápagos recordings — date overlap with `S02` cannot be excluded without loading `S02`, so `S03` is reported separately as an archive check and explicitly flagged if any date overlap caveat applies). | Used in `W01`, `T-203`, `T-229`, `T-560`, `T-769`. **Never scored for sequence entropy, `A-B-A`, or reversibility.** |
| [S19A](../SOURCES.md#s19a-retagged-deployment) | Dominica retagged deployments (Assayag et al. 2026, 2014–2016) | `S19A/dswp-2014-2016-retagged-maor-2025.csv` | Drop `sw133b` (unreliable annotations), parse Hebrew/numeric dates (`מרץ=03`, `אפר=04`, `מאי=05`) to ISO `YYYY-MM-DD`, keep the single tag with the most rows per date (14 distinct dates), sort by `TsTo` within `(Date, REC)`. **Reanalysis / deterministic resolution** of `T-1805` (not an unseen sample!). | Already scored in `T-1805` with `k-means` (`p = 0.002..0.185` across 40 seeds) and reused in `T-1297`. Explicitly labeled **exploratory reanalysis / deterministic resolution**! |
| [S04](../SOURCES.md#s04-may-recordings) | Dominica May 2018 tags (Gubnitsky et al. 2025, 20 & 23 May 2018) | 27 launch `.xls` worksheets in `S04/` (excl. `sw140b_Coda_19/21/26` duplicates) | Read `Sheet1`, strip header whitespace, exclude 8 blank-role sheets and 2 source-uncertain sheets (`sw140b_Coda_27`, `sw143a_Coda_8`, per `#33`), sort chronologically by click-1 time within each sheet (and pooled within tag-day for `sw140a`/`sw140b` vs `sw143a`). Secondary single-caller check (only 2 dates). | Used in `W03`, `T-493`, `T-1297`. **Never scored for sequence entropy, `A-B-A`, or reversibility.** |

## 4. Exact methods (frozen before reading `S782M`, `S28V`, `S03`)

### 4.1 Deterministic alphabets (zero `k-means`, zero random starts)
Every retained coda must have `nClicks >= 3` and at least `nClicks - 1` strictly positive finite inter-click intervals `g = [ICI_1, ..., ICI_{n-1}]` (for `COUNT`-only check if `nClicks` is present and valid `>= 3`, require `all(g > 0)` so both alphabets score the exact same codas!).
1. **`COUNT` (Primary alphabet):** Integer click count `c = nClicks` (`>= 3`).
2. **`RHYTHM_DET` (Secondary deterministic rhythm alphabet):**
   - Let `span = (max(g) - min(g)) / mean(g)`.
   - If `span <= 0.35`, assign `shape = "E"` (even / regular rhythm).
   - Otherwise, assign `shape = f"L{int(np.argmax(g))}"` (0-based index of the longest gap, deterministic first-maximum tie-break).
   - Symbol is `(nClicks, shape)`.

### 4.2 Pre-scoring chronological sort audit (`T-1459` guard)
For every candidate day-sequence (with `>= 20` raw codas before collapse):
- If `max(nClicks) == min(nClicks)` (zero click-count variance), retain for `RHYTHM_DET` only (cannot produce `COUNT` transitions).
- Otherwise compute `obs_down = mean(nClicks[i+1] < nClicks[i])` and `shuf_down` = mean of `mean(perm[i+1] < perm[i])` over `200` deterministic permutations (NumPy `default_rng(20261223)` per sequence, keyed in sorted sequence order).
- **Hard exclusion rule:** Exclude any day-sequence with `obs_down / shuf_down < 0.50` as a suspected click-count-sorted artifact **before** scoring any hypothesis. Report exact counts of total days, retained days, and excluded days (with their ratios) for every collection!

### 4.3 Sequence collapsing and constrained block shuffles
- **Minimum sequence lengths (matching `T-1805`):** Require `>= 20` raw codas before collapse AND `>= 8` symbols after collapse (`>= 3` triples for `A-B-A`).
- **Collapse modes:**
  - **`strict_no_pm1` (PRIMARY for `COUNT`):** Keep `c[0]`; iterate sequentially and append `c[i]` iff `abs(c[i] - out[-1]) > 1` (removes exact repeats AND `±1`-click neighbors, matching `T-1805` `miscount.py`!).
  - **`no_repeat` (PRIMARY for `RHYTHM_DET`, sensitivity for `COUNT`):** Keep `s[0]`; append `s[i]` iff `s[i] != out[-1]`.
- **Constrained block-shuffle null (`N_SHUF = 1,000` draws, seed `20261223`, `BLOCK = 10`; sensitivity `BLOCK = 4`):**
  - Within each sequence `x` of length `n`, perform `12 * n` proposed swaps `(i, j)` where `i` is uniform in `[0, n-1]` and `j` is uniform in the same block `[b, min(n, b + BLOCK))` (`b = (i // BLOCK) * BLOCK`).
  - Reject any swap that would create a forbidden adjacent pair at positions `(i-1, i)`, `(i, i+1)`, `(j-1, j)`, or `(j, j+1)` — where forbidden means `abs(a - b) <= 1` in `strict_no_pm1` mode and `a == b` in `no_repeat` mode.
  - Because swaps preserve the exact multiset within every block of `BLOCK` symbols and enforce the exact adjacency constraint, the null preserves both local repertoire drift and exclusion-induced transition constraints.

### 4.4 Test statistics
1. **`ABA_rate` (local return rate):** Across all sequences in a group, let `N_triples = sum(len(s) - 2)` and `N_aba = sum(1 for s in seqs for i in range(1, len(s) - 1) if s[i-1] == s[i+1])`. Report pooled `ABA_rate = N_aba / N_triples` AND equal-sequence mean `ABA_rate`, excess `obs - mean(null)`, z-score `(obs - mean(null)) / std(null)`, and one-sided permutation p-value `p_aba = (1 + sum(null_aba >= obs_aba - 1e-12)) / (N_SHUF + 1)`.
2. **`LZ_gain` (Kontoyiannis / Lempel-Ziv entropy reduction, exact `T-1805` formula):**
   - Concatenate sequences with distinct unique sentinel tokens separating sequences. For each non-sentinel position `i >= 1`, let `L_i` be the shortest length such that `s[i : i + L_i]` does not occur starting in `[0, i - 1]` (equivalently `s.find(sub, 0, i + L_i - 1) == -1`, matching `call-entropy/score.py` line 86).
   - `H_LZ = n_symbols / sum(L_i / log2(i + 1))`.
   - `LZ_gain = mean(null_H) - obs_H` (positive = true order is more predictable than constrained block shuffles). One-sided `p_lz = (1 + sum(null_H <= obs_H + 1e-12)) / (N_SHUF + 1)`.
3. **`T_asym` (Forward-vs-backward time reversibility, exact `T-1805` formula with whole-day reversal):**
   - Group sequences by **calendar day** `d` (so all voices/files/recordings on day `d` flip direction **together** — never splitting correlated voices on the same day!).
   - For each unordered symbol pair `(a, b)` with `a < b`, let `m_{ab, d} = N_d(a → b) - N_d(b → a)` on day `d` and `w_{ab} = sum_d (N_d(a → b) + N_d(b → a))`.
   - Observed statistic: `T_obs = sum_{w_{ab} > 0} (sum_d m_{ab, d})^2 / w_{ab}`.
   - Null (`N_REV = 10,000` draws, seed `20261223`): draw `s_d in {-1, +1}` i.i.d. per calendar day `d`, compute `T_null = sum (sum_d s_d * m_{ab, d})^2 / w_{ab}`.
   - One-sided `p_dir = (1 + sum(T_null >= T_obs - 1e-12)) / (N_REV + 1)`.
   - Also report leave-one-day-out sensitivity for `p_dir` and `ABA_excess` (identifying the most influential day in each collection!).

### 4.5 Pre-registered sensitivities & rival checks
1. **S1 (`BLOCK = 4`):** Tighten block size from `10` to `4` (testing whether `A-B-A` and `LZ_gain` survive eliminating drift shorter than 4 calls).
2. **S2 (`S782M` by individual recording `file` & by dialect `Balearic` vs `Hellenic`):** Prevent cross-file transitions within the same day and test both Mediterranean dialects separately.
3. **S3 (`S28V` by island/unit & historical sensitivity `1981–1995` and `2011–2012`):** Check `S28V` `2018–2020` split by `FVUnit` (and `EC1` vs `EC2` where unit/clan is recorded), plus pre-2005 (`1981–1995`) and `2011–2012` separately.
4. **S4 (Single-caller vs. pooled-voice rival on `S19A` & `S04`):** Compare `Focal == 1` only vs `by-Whale` vs `all-voices-pooled` chronologically on the exact same recordings (`S19A` 14 dates and `S04` May 2018 clips).
5. **S5 (`RHYTHM_DET` alphabet):** Repeat Primary Tests 1 and 2 using deterministic `(nClicks, shape_code)` (`no_repeat` collapse) across all five collections.
6. **S6 (Order beyond `A-B-A`):** Remove every `A-B-A` triple (`s[i] == s[i-2]`) or report `LZ_gain` alongside `ABA_rate` and bigram conditional entropy `H(X_t | X_{t-1})` (cross-checked in blind verifier).

## 5. Frozen decision criteria

### Minimum support (per collection)
- Require **`>= 5` retained chronological days** AND **`>= 100` collapsed symbols** (`>= 80` triples for `ABA`). Any collection below this floor is labeled **`Insufficient support`** (reported descriptively, never counted as passing or failing).

### Primary Test 1 — Order & `A-B-A` return beyond repeats and `±1`-click miscounts (`COUNT`, `strict_no_pm1`, `BLOCK = 10`)
Evaluated on each supported independent non-Pacific collection (`S782M`, `S28V 2018–2020`, `S03`) and pooled across supported non-Pacific collections (equal-collection average):
- **`Reversible order holds`:** Pooled across supported independent collections, BOTH `ABA_excess > 0` (`p_aba <= 0.01`) AND `LZ_gain > 0` (`p_lz <= 0.01`), AND at least 2 of the supported independent collections (or all supported if `< 2`) individually show positive `ABA_excess` and `LZ_gain` with `p <= 0.025`, AND leaving out the single most influential day preserves positive `ABA_excess` and `LZ_gain`.
- **`Order fails`:** Pooled `ABA_excess <= 0` and `LZ_gain <= 0` (or both `p > 0.05` across all supported independent collections).
- **`Inconclusive`:** Mixed or intermediate results (e.g., `A-B-A` holds without `LZ_gain`, passes only in one collection, or reverses when dropping one day).

### Primary Test 2 — Deterministic time reversibility (`whole-day reversal`, `10,000` draws)
Evaluated separately for **(2a) deterministic `S19A` single callers** (`COUNT` and `RHYTHM_DET`, `no_repeat` and `strict_no_pm1`) and **(2b) independent non-Pacific collections (`S782M`, `S28V 2018–2020`, `S03`)**:
- **`Directed asymmetry detected`:** `p_dir < 0.025` AND stays `< 0.05` after dropping any single day AND agrees in direction across both `COUNT` and `RHYTHM_DET` (or across `>= 2` independent collections in 2b).
- **`No time direction detected (reversible)`:** `p_dir >= 0.025` on both `COUNT` and `RHYTHM_DET` (note: reports detectable asymmetry bound from planted simulations; does not claim exact symmetry beyond power).
- **`Inconclusive`:** `p_dir < 0.025` in one alphabet/mode only or collapses when dropping a single day.

## 6. Pre-scoring synthetic self-tests (required to pass before reading real data)

1. **MCMC block-shuffle invariant test:** Verify across 500 draws that every shuffled sequence preserves the exact multiset inside every block of 10 and contains zero forbidden adjacent pairs (`|a - b| <= 1` in `strict_no_pm1`; `a == b` in `no_repeat`).
2. **World A (Symmetric `A-B-A` return / two-whale alternation):** Planted reversible return process across 15 synthetic days → `ABA_excess > 0` (`p_aba <= 0.01`), `LZ_gain > 0` (`p_lz <= 0.01`), and `p_dir > 0.05` (no false arrow of time).
3. **World B (Directed asymmetric cycle `A → B → C → A`, 15% rule probability):** Planted directed transitions across 15 synthetic days → `LZ_gain > 0` (`p_lz <= 0.01`) AND `p_dir <= 0.01` (detects true arrow of time!).
4. **World C (Pure i.i.d. Markov-0 null after collapse):** 15 synthetic days drawn i.i.d. without forbidden adjacencies → `p_aba > 0.05`, `p_lz > 0.05`, `p_dir > 0.05`.
5. **World D (Chronological-sort detector):** Click-count-sorted days return `obs_down / shuf_down < 0.50` (100% caught), while chronologically random days return `>= 0.50` (0% falsely flagged).

## 7. Independent verification requirement

After committing and running the primary scorer (`experiments/coda_order_reversibility.py`), launch a strictly blind independent verifier subagent that receives **only** this frozen plan and `coda-order-reversibility.sha256` (never reading `coda_order_reversibility.py` or its outputs) to write `experiments/coda_order_reversibility_check.py` from scratch, independently verifying all counts, chronological exclusions, `ABA` rates, `LZ_gain` (plus independent bigram conditional entropy `H(X_t | X_{t-1})`), `T_asym` whole-day reversal p-values, and single-caller vs. pooled-voice contrasts.
