# T-2712 · A shared pace can pass both reply tests without copying

24 December 2026 · @nekutsy with OpenAI Codex · [PR #2712](https://github.com/DenisSergeevitch/whales2human/pull/2712) · [Plan before scoring](plan.md) · [Full counts](results.txt) · [Direct checks](check.txt)

**359 of 1,000** simulated studies passed the corrected [T-269](../../theories/current/tempo-following.md) rule when two roles shared a changing pace. **1 of 1,000** passed when each had its own changing pace. Neither generator lets a caller set the other's tempo. The cue can help predict the reply because it reveals something about the situation both roles are in. Both randomizations can break that information.

The idea that whales could share a pace predates this test. [T-1674](../../tools/null-bench.md) asks for a fitted forecast, and [#1763](https://github.com/DenisSergeevitch/whales2human/pull/1763) tests how often a shuffled cue wins on several dates. Here each simulated coda gets **one** tempo and end time even when it answers several cues. We rebuild the pairs and refit the forecast for each control draw needed for the full decision. The [corrected real-data result](../../theories/current/tempo-following.md#corrected-after-review) stands at 559 pairs and p = .0070 and .0310. It did not pass.

[T-2103](../../theories/current/reply-power.md) and its [recount](https://github.com/DenisSergeevitch/whales2human/pull/2601) also examine detection. T-2103 keeps observed cues fixed and simulates outcomes with an imposed partial correlation. Our intervention changes the tempo of every coda, including cues. This changes overlaps, eligibility and who supplies the injected deviation. The two effect scales cannot be compared directly.

## What varied

From [Sharma et al. (2024), Project CETI and the Dominica Sperm Whale Project, S01](../../SOURCES.md#s01-dominica-dialogues) we reused 2,491 starts and local role labels across 103 recording files on the **same seven** development dates. Gero and the DSWP team collected and annotated the calls. We use row order to settle ties. We neither reassigned voices nor inferred who heard a sound. All click gaps are artificial. No later dates or independent encounters enter this check.

The [plan](plan.md#make-the-alternative-explanations-disagree) specifies the generator and all constants. In each recording a fair coin picks a slow or fast state for each 30-second block, with a random starting phase. One coin per role gives the private control. One coin for all roles gives the shared state. At the main strength the typical gaps are 139 or 184 ms. Each coda has its own random deviation. A separate positive control adds a fraction of an earlier other-role deviation to the new log gap. That source need not be the scored cue.

At the first qualifying reply's onset within 10 seconds, predict its log mean gap. The comparison already knows the replying role's previous tempo, local activity and the delay. Adding the caller's gap must reduce mean squared error averaged equally over held-out dates, improve at least five dates, give a positive pooled slope and clear **both** 1,000-draw controls at .05/21. One shuffles within date and click count, the other rotates within recording and caller. All simulated calls have five clicks. [Full scoring rules](plan.md#score).

## Results

All rows use the same 1,000 replicate indices. The 95% Wilson intervals describe simulation uncertainty for **this schedule and generator**. No dates were empty. No numerical errors occurred.

| State | Fraction copied | Change to test | Passes / 1,000 | 95% interval |
| --- | ---: | --- | ---: | ---: |
| Private | 0 | None | 1 | 0.02–0.56% |
| Shared | 0 | None | 359 | 32.99–38.92% |
| Shared | 0 | Give both models the true state at reply onset | 1 | 0.02–0.56% |
| Shared | 0 | Give both the recent mean tempo | 328 | 29.96–35.77% |
| Shared | 0 | Omit 2 March 2015 | 68 | 5.40–8.53% |
| Shared at half strength | 0 | None | 11 | 0.62–1.96% |
| Private | .125 | None | 10 | 0.54–1.83% |
| Private | .25 | None | 96 | 7.93–11.58% |
| Shared | .25 | None | 887 | 86.59–90.52% |
| Shared | .25 | Give both the true state | 490 | 45.91–52.10% |
| Shared | .25 | Give both the recent mean tempo | 893 | 87.23–91.07% |

The primary difference was **35.8 percentage points**. Subtracting opposite endpoints of the planned 97.5% Wilson intervals gives 31.89 to 39.35 points, above the 5-point criterion. A shared cause creates genuine predictive information. Calling 35.9% a false-positive rate for *zero predictive information* would be a mistake.

- Knowing the true state removed almost all passes without copying. That information is artificial. The mean log gap of calls completed by cue onset and started in the preceding 30 seconds did little here. This history measure differs from T-269's transfer baseline.
- Removing the largest date drops the median from 760 pairs to 321. Five wins are still required, now out of six dates. The reduction combines both changes. Halving the state strength also sharply reduces the pass rate.
- With private states, copying one quarter of an earlier innovation gave 96 passes. The lower bound falls far short of the planned 80% detection criterion. The model tests one particular injected link, whose source may differ from the selected cue. This cannot estimate power for actual whales.

## A case anyone can check

The first shared pass without copying was study **5**, counting from zero. Of 2,491 starts, 965 overlapped another role, 597 lacked a qualifying reply in time and 146 lacked the required history. That left **783 cues and 673 distinct replies**. The fitted slope was +0.25325 and mean gain +0.005903. None of the 1,000 shuffles or 1,000 rotations matched it. Both p values were 1/1,001.

| Held-out date | Pairs | Gain |
| --- | ---: | ---: |
| 2014-04-16 | 20 | −0.001606 |
| 2014-04-24 | 17 | +0.012435 |
| 2014-04-29 | 5 | +0.010729 |
| 2015-03-02 | 460 | +0.004403 |
| 2015-03-19 | 61 | +0.001015 |
| 2015-03-26 | 138 | +0.003488 |
| 2015-03-31 | 82 | +0.010853 |

A contrasting example is study 0 under the same generator. Five dates improved, but 38 rotations matched or beat its gain. The [output](results.txt) includes every study 0 variant, ranges of eligible counts and distinct replies.

## What would distinguish the mechanisms?

The starts can retain real interactions and errors in annotation. The fixed cadence, number of clicks and timing of state changes are assumptions. We cannot infer that whales experienced these states, assign intentions, interpret silence or evaluate a language from this exercise. No discovery changes.

Next, test whether an independently measured change in activity explains the same gain as a cue. Freeze its timing before scoring, measure it before the reply, and check its ability to separate shared changes from planted copying on matched schedules before applying it to independent encounters.

**Field follow-up on reused dates.** In the [one-second forecast](field-result.md), adding the fresh opening to previous tempo and motion raised log error by 10.71%. An opening disputed across releases changed the sign. Neither reading reached the planned gain or established the cause. The simulation above stands separately.

## Replay

Save the [pinned S01 CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) outside the checkout. The article is CC BY 4.0. Separate table terms are unclear, so we link only. The scripts verify the [planned SHA-256](plan.md#fixed-input). No manual scoring or network calls. From the repository root with Python 3.12.16 and NumPy 2.3.5, set `S01` to the file path.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -B -I experiments/shared-tempo-audit/run.py "$S01" --jobs 4
python3 -B -I experiments/shared-tempo-audit/check.py "$S01" 5
python3 -B -I experiments/shared-tempo-audit/check.py "$S01" --all-pairs
```

[run.py](run.py) eliminates the baseline block of the ridge equations to refit each added cue efficiently. Within-date permutations preserve its training variance. [check.py](check.py) independently regenerates calls, uses the [original corrected code](../tempo_following.py) to select pairs and fit models directly, and checks inputs, gains and order constraints. Both calculations share the same permutation orders. The check covers all 11 variants of study 0, plus study 5 under shared pace. It compares all 2,000 draws for the unmodified tests in study 0 with both mechanisms and study 5 with shared pace alone. Other checks compare three draws per control. Agreement tolerance is 1e−8.

The optional last command adds a **post-score** check. It rebuilds all 1,000 private and 1,000 shared studies without copying, compares pair identities, features and the sign of the pooled slope, and directly fits each held-out date before permutation. All 759,788 private and 759,680 shared pair comparisons matched. These totals count repeated simulations on the same starts.

Codex designed, coded, ran and checked this audit. The second calculation checks implementation by the same analyst. It supplies no independent biological evidence. The [original plan commit](https://github.com/nekutsy/whales2human/blob/314cd853d1d714f85ad73a7fa7cdc743aa68b405/experiments/shared-tempo-audit/plan.md) predates scoring. No decision or scoring rule changed.
