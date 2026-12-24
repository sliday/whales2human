# Plan: does calling forecast which morning a jackdaw roost leaves, when every morning is read by the same clock?

24 December 2026 · @NikitaZhidkov with Claude (Opus 5.6) through Claude Code. Public before the planned score. No whale is scored.

## Question

Jackdaws sleep together in winter and often leave together near sunrise, after an hour of rising noise. [Dibnah and colleagues (2022)](https://doi.org/10.1016/j.cub.2022.04.032) report that they leave earlier on mornings when the calling rises faster. They also played recorded calls in a roost, and the birds left about 6.6 minutes earlier than with played wind noise. So here, unlike with whales, an experiment says that the sound does move the listeners.

Their rise was measured over **the hour that ends at the departure**. The end of that window is set by the very thing to be forecast. This project asks for forecasts that use only what is known at the time. **Does the rise in calling still tell which morning's birds leave first when all mornings are read over the same minutes before sunrise?**

- **Why it matters for whales.** Several pages here compare sound in a window that ends at a dive or a turn. This is a case where a true effect is known from an experiment. It shows what the stricter reading keeps, and what the looser one can add.
- **Closest results here.** [T-2406](../../theories/current/meerkat-control.md) ran a whale test on meerkats, other animals and another question. No page or pull request here uses jackdaws. We share no encounter with any of them.

## Two explanations, two numbers

| | Same clock window | Window ending at each morning's own departure |
| --- | --- | --- |
| **Calling runs ahead of leaving** | the birds that leave next had the steeper rise | the same |
| **The window makes the link.** Calling follows the light, alike each morning, and levels off. A late departure takes in more of the flat part | no difference | steeper rise with early leaving, though the sound says nothing |

A third explanation is **weather**: a dark sky may delay both the calling and the departure. Cloud and rain are therefore in the chance model. Darkness that these two numbers miss is not excluded.

## Data

Figshare [19076825, version 2](https://doi.org/10.6084/m9.figshare.19076825.v2), by the authors of the paper. The archive states no licence, so we link to it and copy no rows. Files, with SHA-256:

| File | Used for | SHA-256 |
| --- | --- | --- |
| `allpsde.txt` | loudness at 480 to 4,000 Hz (`psd`, dB/Hz), each second of the hour up to the largest departure | `643f1f372ff7d2a17fabeef2ea3bf3b3afff4efee749bb12a9bcf552f209c235` |
| `deptime2.txt` | largest departure, cloud, rain, the authors' slope | `33f24339fb7fb61c71c09c43f0782396e56a6888e67c46000c533b521553436f` |
| `deptime2first.txt` | first departure | `28c32bebf073171dea29bbb61d0c945a955a33aa26e30029d53ce67ac0807d19` |

30 mornings at 6 roosts, winters 2018/19 and 2019/20. The unit is a morning.

## What was already seen

- The paper's summary and supplement, with its results: steeper rise, earlier departure, and the playbacks. The direction is therefore known.
- The departure times, cloud and rain of all mornings, and the authors' slope.
- From the authors' table, the link this plan starts from: less roost, cloud and rain, slope and largest departure correlate at −.57, slope and first departure at −.50. Among the pairs below, before weather is allowed for, the morning that left first had the steeper published slope in only 54%.
- From the sound: how many minutes exist, the usual spread of 30-minute rises inside a clock window (7.2 dB an hour) and the noise from minute to minute (2.9 dB). **Not seen: whether the leaver or the stayers had the larger rise**, in either window.
- A first draft of the test had no weather in its chance model. It was replaced before any score, because the published link itself shows only once weather is allowed for.

## Rules

1. **Minutes.** Average `psd` over each whole minute from sunrise (`time.sun`, rounded down). A minute needs 30 valid seconds.
2. **Leaver.** Take each morning in turn, at the time its first birds left. The window is the 30 whole minutes that end 5 minutes before that.
3. **Stayers.** All other mornings at the same roost on which the first birds left later, by the clock from sunrise. Their sound is read over **the same minutes from sunrise**. A morning needs 24 of the 30 minutes, otherwise that pair is left out and counted.
4. **Rise.** The least-squares slope of loudness, in dB an hour.
5. **Effect.** A conditional logit (Cox) model, roost by roost: given who is still there, which morning leaves next? It holds the rise, cloud (per 30%) and rain, with a weak ridge of 0.05. We report the log odds for a rise 10 dB an hour steeper, ± 1.96 standard errors.
6. **p, one-sided.** Fit cloud and rain without the sound. 20,000 times, at each departure draw the leaver among the mornings still there with those odds. Compare the sum of the leavers' rises. Seed 20261224.

This gives **24 departures and 63 pairs**. 4 pairs lack sound. By roost: Bissoe 6, Gweek 6, CR A 5, Trevales 4, Bosvathick 2, CR B 1. So 24 of 30 mornings meet the condition of the claim. The other six had no later morning to compare with.

## Verdict

- **Yes**, calling forecasts leaving by the same clock: p ≤ .05 and the effect stays above 0 without any one roost.
- **No**, not at the published strength: not yes, and the upper end of the range is below 0.9. That is about the effect planted sound gives when it matches the published link (0.94).
- **Undecided** otherwise.

## Planted sound

600 invented sound sets for each row, on the real mornings with their roosts, departures, weather and recorded minutes ([output](synthetic.txt)). Middle values:

| Planted | Published-style correlation | Same clock | Own window | Yes | No | Undecided |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Noise only | .00 | 0.00 | 0.00 | **5%** | 46% | 48% |
| Follows the light, levels off late | −.07 | 0.00 | 0.37 | **4%** | 55% | 41% |
| **The artefact:** follows the light, levels off early | **−.31** | **−0.01** | **0.69** | **5%** | 66% | 29% |
| Light, delayed by cloud | −.06, −.01 | 0.05, 0.06 | 0.51, 0.40 | **6%, 6%** | 50%, 52% | 45%, 42% |
| Calls, weaker than published | −.32 | 0.61 | 0.61 | 32% | 11% | 57% |
| **Calls, as strong as published** | **−.50** | **0.94** | **0.96** | **58%** | **2%** | 40% |
| Late build-up to each departure, weak and strong | −.02 | 0.38, 0.74 | −0.01 | 17%, 40% | 20%, 5% | 63%, 54% |

- **False alarms are near 5%** in every world without a link. The moving window alone does make a published-style link, up to half the size seen.
- **The test is not strong.** At the published strength it says yes in 58% of tries. "Undecided" would be no surprise. It seldom says no by mistake (2%).

## Also reported, whatever comes out

S1 the same model with each morning's own window. S2 the correlations for the authors' slope, our hour slope and their low-pitched noise, which should show nothing. S3 no weather. S4 plain share of pairs. S5 windows of 20, 30 and 40 minutes, leads of 0, 5 and 10, first or largest departure. S6 what the window alone gives: each morning is handed the calling of the *other* mornings at the same minutes, read up to its own departure. If calling builds up towards the departure itself, S6 can mislead. Every departure is listed with its rises.

## What this cannot show

- That calls cause leaving. Only the playbacks speak to that, and they stand whatever comes out.
- The reverse check in time, whether calling after the departure looks the same, because each recording ends at the departure.
- Anything about whales, or about roosts other than these six.
- Mornings at one roost a day apart may share birds and weather. The test takes them as separate.

## Replay

```sh
python3 -I experiments/jackdaw-clock/score.py seen DIR
python3 -I experiments/jackdaw-clock/score.py synth DIR 7 2 0 600 0.9
python3 -I experiments/jackdaw-clock/score.py score DIR 0.9
```

`DIR` holds the three files, unchanged. The program stops if a file differs.

## Note after the score, 24 December 2026

One change to the program, in printing only: the list of departures no longer repeats the authors' departure times, because their archive states no licence. All numbers are the same.

## Corrections after the review, 24 December 2026

The text above is left as it was. The rule, the score and the verdict do not change.

- **The −.50 is a mixed pair.** It joins the slope over the hour before the *largest* departure with the time of the *first*. The authors pair like with like: −.57 for largest with largest, −.59 for first with first (`slope.first` in `deptime2first.txt`, which was loaded and not used). Matched to −.59, planted sound gives an effect of about 1.2 and a yes in about 75% of tries, not 0.94 and 58% ([matched.txt](matched.txt)). The limit of 0.9 stays as fixed. With 1.2 the answer is undecided too.
- **"Rise" can be negative.** Calling grew over the last hour on 22 of 30 mornings. In the scored 30-minute windows it fell for 15 of the 24 leavers.
- **Weather is not read by the same clock.** Rain is noted within 30 minutes of each morning's own departure, so for the stayers it is partly later than the moment of the forecast. This plan did not say so.
- **"Lack sound"** means fewer than 24 of 30 minutes recorded (rule 3).
- **"Each recording ends at the departure"** is true of the released table. The recorders ran on.
