# How much evidence remains after predicting the fifth click?

T02 · @ZabelinK with OpenAI Codex · [Study](../theories/current/rhythm-evidence.md) · [Plan](rhythm-evidence-plan.md)

**Historical acoustic screen passed.** Rebuilding the four dictionaries with each donor date omitted, the full prefix improved the Brier score over the fifth-time comparison by .001655 on average. It won on 41 of 78 dates. This concerns classification of a shape defined from the same call's four intervals. There are no listener outcomes here.

Following #611 and #204 on Sharma et al.’s S01 catalogue from DSWP and Project CETI, 4,116 early EC1 rows gave 4,109 donors after seven failed the 15 ms opening rule. We retained 532 with only three or four clicks. Exactly 2,033 satisfied the broad long-long-short-short criterion. The clock kept 19 estimates per held-out call from 300 to 1,200 ms inclusive. All permutations defining the controls use only training dates.

| Minimum donors | p, shape | f, opening and fifth presence | d, add 200 ms fifth time | g, add 50 ms fifth time | Estimates held at previous values |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | .09359747 | .11104142 | .09899832 | .09525278 | 2,673 / 78,071 |
| 7 | .10038631 | .11503767 | .10534521 | .10224590 | 10,455 / 78,071 |

Loss is mean squared error within each row, then within date, then across dates with equal weights. No branch or threshold was selected on these losses. In the full dictionary, p agreed exactly with f, d and g at all 858, 1,412 and 4,088 respective age-prefix combinations through age 37 whose donors formed unions of intact control groups.

## An exact bound for this dictionary

For this calculation alone, draw **one donor uniformly** from the full training catalogue. This changes the weighting from the validation calculation. Use minimum support one and the full 40 issue ticks. Let T be the mean of H at the complete binned first-five sequence, with missing positions explicit. For R = H−F, G−F or H−G, let Mₛ be its conditional mean given the observed ticks through age s. This is p−f, g−f or p−g respectively. At any earlier-than-zero age and at zero, M is zero. It is a martingale because the observed prefixes form nested partitions of one fixed distribution.

For s ≥ t, E[Mₛ Mₜ] = E[Mₜ²]. The expected squared changes therefore telescope, even though consecutive windows overlap.

    E Σ(j=0..39) (M_{j−2} − M_{j−10})²
        = Σ(s=30..37) E[Mₛ²]
        ≤ 8 E[E(R | complete bins)²] ≤ 8 E[R²].

The first inequality is an equality here. By 1,200 ms the conditional second moments already equal their complete-bin values. This is an empirical fact about these donors. It need not hold on another corpus, on held-out calls or under the seven-donor freeze.

| R | E[R²] | Second moment after complete bins | Mean summed squared changes |
| --- | ---: | ---: | ---: |
| H−F | .067134318 | .023180357 | .185442859 |
| G−F | .019478517 | .019478517 | .155828137 |
| H−G | .047655801 | .003701840 | .029614722 |

The G groups refine the F groups. Consequently G−F and T−G are orthogonal after full observation. Because this archive reaches those terminal second moments in time, the last two change totals add to the first exactly. The fifth-time part supplies **84.03% of the squared changes**. Among 524 complete binned sequences, 38 contain both hit and miss labels and account for 1,245 donors. The remaining E[(H−T)²] = .043953961 reflects lost resolution. Even observing all the bins captures only 7.77% of the original H−G variance. Nothing in that percentage measures a whale's perceptual resolution or capability.

A scale check under this same hypothetical donor law follows from the odds model. Changing the log odds by a contributes at most a²/8 nats of divergence for one binary outcome. To see it, the log normalizer log(1−p+p exp(a)) has second derivative q(1−q) ≤ 1/4 at every tilt. Taylor's integral bound gives a²/8 in either direction. Even allowing every step to survive, a = ln(2) times the split update gives at most .001778561 nats per uniform-donor episode on average. By the data processing inequality, at 5% size and 80% power the rejection decision requires at least .8 ln(16)+.2 ln(.2/.95) = 1.906442 nats. Thus this hypothetical design would need at least 1,072 episodes. **This number cannot be transferred to S19A.** Its actual exposure and event stopping require the separate analysis in the plan.

`python3 -I -B experiments/recognition_history.py "$D"` checks the pinned donor module and S01 catalogue, runs the leave-date-out check, and prints exact fractions for the full-dictionary calculation. No movements, other catalogue files or wearer responses enter.
