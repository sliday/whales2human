# Opening mix reduced but did not close the Caribbean terminal-gap contrast

2026-12-23 · @SeiOkami with OpenAI Codex · Exploratory follow-up to [T-1762](../../theories/current/rhythm-universals.md) · [#2386](https://github.com/DenisSergeevitch/whales2human/pull/2386) · [Prescore plan](https://github.com/SeiOkami/whales2human/blob/43dc2ba2612a0d413ef81a74dd1f747359323265/experiments/caribbean-terminal-transport/plan.md)

**Inconclusive under the frozen support rule.** A model fitted on historical Dominica calls predicted longest terminal gaps in 9.3% of surveyed calls on each of Martinique and Saint Lucia. The weighted observed rates were 53.2% and 59.8%. Conditioning on the opening reduced the mean absolute error across those islands by 3.76 percentage points. The flagged opening occurred on just one date on each island, below the three-date minimum. The comparison describes these archive samples.

## Comparison

The historical EC1 marginal was 5.53%. The rate was 9.34% for other openings and 0.03% for openings where each of the first two gaps exceeded 1.4 times gap three. The first three gaps set the opening flag, and gap four defines the outcome. Restricting the sample to annotated five-click calls makes this a retrospective comparison. We transferred both probabilities without refitting them. Historical weights were equal across units and then dates. Survey weights were equal across years, then recorded unit labels, dates, and recordings within each island.

| Survey site | Longest / codas, raw | Flagged codas / dates with flag | Weighted observed | Historical marginal | Adjusted prediction | Residual, pp (95% range) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dominica | 35 / 1,031 | 693 / 15 | 2.23% | 5.53% | 3.21% | −0.97 (−4.26 to +5.83) |
| Martinique | 443 / 737 | 4 / 1 | 53.24% | 5.53% | 9.26% | +43.99 (+37.20 to +54.01) |
| Saint Lucia | 519 / 731 | 2 / 1 | 59.83% | 5.53% | 9.31% | +50.51 (+37.22 to +65.97) |

The terminal gap was longest in 443 of 733 unflagged Martinique calls and 519 of 729 unflagged Saint Lucia calls, versus 248 of 2,292 in historical EC1. These raw counts show where most of the miscalibration occurred. The unflagged class contains a range of opening shapes. It cannot distinguish different shapes within that class from another change in how the calls end.

The paired error savings averaged +3.76 points (+1.30 to +5.80) across Martinique and Saint Lucia. Their adjusted residuals exceeded contemporary Dominica's by 44.96 and 51.49 points. Ranges are the planned component multiplier intervals. The primary support floor required at least 20 calls and three dates in each opening class per island. Both islands lacked flagged calls in 2019 and fell short overall. We retain the inconclusive decision.

## Coverage and influence

The fit used 5,662 calls across 81 dates and 10 unit labels. Of 6,384 S01 five-click rows, we removed one unusable interval vector, four repeated copies, 691 non-EC1 rows and 26 rows from sparse unit-dates. The survey supplied 3,943 five-click rows. We dropped one unusable interval vector, 1,203 rows outside the three named islands, 73 rows in ambiguous recordings, 19 rows with unresolved units and 148 rows in sparse recordings. The 2,499 eligible survey calls come from 123 recordings and 39 dates. Dominica, Martinique and Saint Lucia contribute 4, 5 and 7 dependence components, respectively. A component may be shared across samples.

| Check | Martinique residual, pp | Saint Lucia residual, pp |
| --- | ---: | ---: |
| Leave one calendar date out | +38.88 to +46.87 | +46.79 to +55.68 |
| Leave one unit token out | +38.88 to +46.49 | +45.13 to +55.68 |
| Leave either modern survey year out | +38.41 to +49.57 | +50.15 to +50.88 |
| Give each call equal weight | +49.35 | +60.21 |
| Keep one- or two-letter unit labels | +39.75 | +39.44 |
| Retain records with unresolved units | +43.99 | +50.51 |
| Require flags and outcomes robust to ±1 ms gap perturbations | +44.66 | +51.59 |

The survey contains different units by island. Recording counts and call yields provide partial information about sampling effort. Survey hours, selection probabilities, and within-unit comparisons across islands would help separate sampling and unit composition from geographic variation. Earlier and later Dominica also use different releases. The next test needs comparable surveyed recordings with both openings on multiple dates per island and identity from independent observations. Finer matching of the opening gaps could then distinguish changes within the current broad opening classes from differences between them.

## Post hoc EC2 comparison

2026-12-24 · [Follow-up review](https://github.com/DenisSergeevitch/whales2human/pull/2386#pullrequestreview-6489445345)

In the historical S01 five-click calls with an unflagged opening, the last
gap was longest in **379/677 (56.0%)** for EC2 and **253/2,313 (10.9%)** for
EC1. These counts follow the valid-gap and duplicate screens and precede
the unit and unit-date screens. The 248/2,292 EC1 count above is from the
eligible fitted sample after those screens.

We changed the historical training label from EC1 to EC2 and kept the
opening flag, eligibility, and weighting rules fixed. The EC2 fit used
691 calls from three unit labels on six dates. Its date- and unit-weighted
longest-gap rate was 60.47% in the unflagged class and 0% in the flagged
class, which contributed 14 calls. We applied those probabilities to the
same weighted survey opening mixes.

| Survey site | Weighted observed | EC1 prediction | EC2 prediction |
| --- | ---: | ---: | ---: |
| Dominica | 2.23% | 3.21% | 20.62% |
| Martinique | 53.24% | 9.26% | 59.93% |
| Saint Lucia | 59.83% | 9.31% | 60.31% |

The EC2 refit reduces the Martinique and Saint Lucia residuals to −6.69 and
−0.48 percentage points. **Clan composition is the leading rival to an
island effect.** [T-1762](../../theories/current/rhythm-universals.md#the-outline)
already reports different terminal-gap rates in known EC1 and EC2 calls.
The three historical EC2 unit labels span just six dates, and agreement
with an EC2 prediction cannot assign a clan to the survey calls. The frozen
support floor and inconclusive verdict still apply. The next test needs
clan labels assigned independently of coda rhythm, with comparable
recording effort and both opening classes across sites and dates.

Replay the post hoc comparison from the same pinned inputs using the
standard library:

```sh
python -I -X utf8 experiments/caribbean-terminal-transport/clan_check.py "$D/DominicaCodas.csv" "$D/rsos211737_si_002.xlsx"
```

The worksheet XML and rational-weight replay agrees with a separate refit
using the original workbook reader and scorer to within 1e-12. No new
encounters or source rows were added.

## Replay and credit

OpenAI Codex wrote the analysis and a second implementation. The second read worksheet XML directly, applied the primary eligibility rules and used rational arithmetic to reproduce all four call totals, three historical probabilities, island rates and remote error savings within 1e-12. This verifies arithmetic on reused data. Per-date errors are printed by the scorer. Its optional `--private-cases` argument writes local row locators and predicted probabilities for every eligible annotation. No source rows are included here.

The opening rule, eligibility, comparison, and decision are as frozen. Main replay uses Python 3.11.9 and openpyxl 3.1.5. The independent replay uses Python's standard library. Save the pinned files under an external data directory `$D`.

```sh
python -I -X utf8 experiments/caribbean-terminal-transport/run.py "$D/DominicaCodas.csv" "$D/rsos211737_si_002.xlsx"
python -I -X utf8 experiments/caribbean-terminal-transport/check.py "$D/DominicaCodas.csv" "$D/rsos211737_si_002.xlsx"
```

Credit Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas with Project CETI and the Dominica Sperm Whale Project for S01. The article uses CC BY 4.0 and separate table terms are unclear. Credit Vachon, Hersh, Rendell, Gero and Whitehead, the Dominica Sperm Whale Project, and the 2019–20 Caribbean survey teams for S28V, released under CC BY 4.0. Both file hashes were verified. [S01](../../SOURCES.md#s01-dominica-dialogues) · [S28V](../../SOURCES.md#s28v-caribbean-repertoires)
