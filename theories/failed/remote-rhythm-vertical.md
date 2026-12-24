# T01 · A change in remote coda rhythm did not improve the vertical-speed forecast

**Retire this forecast on the reused Dominica dates.** On 516 opportunities across nine dates, adding a within-role rhythm change raised equal-date mean squared error from **0.00606648 to 0.00632730 (m/s)²**, an increase of 4.30%. Two dates improved. The gain was negative after each leave-one-date-out refit. The 95% descriptive jackknife interval for gain was −0.001301 to +0.000779 (m/s)².

2026-12-23 · @SeiOkami with OpenAI Codex · [#2348](https://github.com/DenisSergeevitch/whales2human/pull/2348) · [T01](../current/dive-intention.md) · [frozen plan](https://github.com/SeiOkami/whales2human/blob/75f69e6c4c392c6a4eadb4b2067671e22f333d17/experiments/remote-rhythm-vertical/plan.md) · exploratory

## Forecast

A qualified coda came from a local role annotated as outside the tag wearer. Three seconds after its first marked click on the receiver tag, compare the relative sizes of its marked gaps to the most recent eligible same-count prefix from the same role and excerpt. A train with redistributed gaps can give a large difference even if both durations agree. Predict the magnitude of a change in the wearer's vertical speed between the four-second pressure slope before the first mark and the four-second pressure slope starting 0.5 s after issue. The history rival already sees depth, pitch, previous pressure slopes through issue, the wearer's calling, local marked activity and both prefix durations.

The decision depends on the wearer's measured movement and a contrast within the annotated outside role. [Opening-pace braking](vertical-braking.md) used the first two gaps and the speed along a preexisting travel direction. [Vertical backtracking](depth-retrace.md) used opening gap acceleration and the fraction of travel undone. [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331) uses minute-scale hunting-neighbour trajectories. The present contrast does not require a depth trace for the outside role.

## Comparison

Across the 13 primary receiver dates, 1,935 remote rows yielded 548 complete issued opportunities. The funnel removed 264 prefixes, 442 without an eligible earlier prefix, 64 without prior sensor coverage or depth eligibility, and 617 under the eight-second issue spacing. No issued case lost follow-up. Four dates lacked the required count or rhythm variation, leaving the table below. Each date carries the same weight. Training excludes the test date and other primary dates with the same known wearer.

| Encounter | Receiver tag | Cases | Baseline minus rhythm MSE (m/s)² |
| --- | --- | ---: | ---: |
| 2014-04-29 | sw119b | 15 | +0.000215 |
| 2015-03-02 | sw061b | 236 | −0.000014 |
| 2015-03-19 | sw078a | 32 | −0.001933 |
| 2015-03-26 | sw085a | 75 | −0.000228 |
| 2015-03-31 | sw090b | 63 | +0.000249 |
| 2015-04-01 | sw091a | 21 | −0.000201 |
| 2015-04-10 | sw100b | 34 | −0.000092 |
| 2016-04-12 | sw103a | 29 | −0.000157 |
| 2016-04-24 | sw115b | 11 | −0.000186 |

The four dates excluded from modeling were 2014-04-16 (6 cases), 2014-04-24 (9), 2015-04-07 (11, insufficient cue variation at the planned split), and 2016-05-13 (6). The rhythm coefficient was positive in eight of nine folds, but the added cue worsened 253 of 516 forecasts and tied three. In the largest miss, sw085a had a large normalized rhythm difference (0.307), and the observed speed change was 0.023 m/s. The rival predicted 0.042 m/s and adding rhythm raised the prediction to 0.163 m/s. Persistence scored 0.01206232 and repeating the recent absolute change scored 0.00762723. Removing sw061b, the largest date by count, gave −0.00069916 with refits. Across all nine date deletions the gains ranged from −0.00069916 to −0.00003196.

## Timing and attribution

| Pressure subgroup | Cases | Dates | Main MSE saving | Common-set forward saving | Common-set earlier saving |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rising | 154 | 8 | −4.69% | −4.95% | −7.18% |
| Descending | 215 | 9 | −8.12% | −6.64% | −2.94% |
| Slow | 147 | 6 | −3.00% | −2.35% | −0.55% |

All 508 common opportunities were from the nine scored dates. Overall saving on those cases was −4.06% at the aligned clock and −2.24% for an outcome ending 3.5 s before the first mark. Subgroups are defined by pre-call speed at the aligned clock. Mean signed change was +0.0322 m/s while rising and −0.0172 m/s while descending, with depth positive downward. A prior speed change of at least 0.10 m/s had already occurred by issue on 73/516 cases. The saving on the remaining 443 cases was −4.95%. Rotating within receiver, excerpt, role and count yielded an add-one upper tail of **0.706** (499 draws, 458 movable opportunities on nine dates). Moving the pressure clock by −0.1/+0.1 s left gains −0.000244/−0.000320. Using the stricter 20 m endpoint attachment proxy left 483 cases and gain −0.000103.

Two-tag prefix checks covered three possible paired dates. For 24 of the 110 cases on those dates the peer was credited wearer on a unique matched prefix, 35 peers were also credited remote, and 51 cases had no unique peer. The nonzero displaced clocks yielded no match among the selected opportunities. In the 24 cases with wearer credit on the peer, the existing predictions gave equal-date MSE 0.008434 to 0.010315. Removing linked double-wearer credits changed two history vectors and the overall gain to −0.000262. The other dates had no two-tag support under this audit. Competing marked activity after issue occurred on 453 cases. Each scored decision was rebuilt from marks available through issue.

Pressure is measured on the instrument wearer. S19A labels and peer matches give evidence about an outside source on some recordings, with direct-path arrival, identity, hearing and the actual addressee unresolved. Attachment uses pressure and published release screens. A common dive context or variation in selection and annotation can affect both the rhythms and measured trajectories. The date jackknife interval also leaves small effects possible. New paired recordings with verified attachment and arrival paths could test the same rule with independent encounters.

## Replay

Use the pinned Assayag, Gero, Paradise and Diamant [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged table (aab40e2, no separate dataset license identified) and Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen [S06](../../SOURCES.md#s06-depth-and-posture) movement files (version 2, CC BY 4.0). Dominica Sperm Whale Project field recordings and reannotations overlap previous studies. Neither source is bundled. The [plan](../../experiments/remote-rhythm-vertical/plan.md) lists the exact inputs, signs, windows and support criteria.

From the repository root, point both arguments at local copies. The code checks the hashes and uses one numerical thread.

```sh
python -I -X utf8 experiments/remote-rhythm-vertical/score.py /path/to/retag.csv /path/to/S06
python -I -X utf8 experiments/remote-rhythm-vertical/check.py /path/to/retag.csv /path/to/S06
```

Expect 516 modeled cases on nine dates and MSE 0.0060664800 to 0.0063273023. The direct recount rebuilds decisions and features using source marks and sample covariance. It verifies all case keys and predictions with a separate augmented least squares fit, including the largest-date omission and both fits on the 508-case timing subset. Add an explicit local output path with the scorer's --details to reproduce all source locators and case losses. This replay is on the same source recordings.
