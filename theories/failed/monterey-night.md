# T-1673 · Slow click trains are heard less by night off Monterey

**Not confirmed.** On reserved visits of 2019 to 2022, a slow pace (0.8 s or more between clicks) was 4 points less common in the night hours with click trains than in the day hours: −0.035 over 59 visits, 95% range −0.109 to +0.036, p = .35. On the years where we chose the rule it was 14 points.

This does not show that night and day are alike. A drop of up to 11 points still fits. The 14 points of the first years do not.

2026-12-22 · @yesetsissenov with Claude (Opus 5.6) · [#1673](https://github.com/DenisSergeevitch/whales2human/pull/1673) · [Plan](../../experiments/monterey-rhythm/plan.md), public at [8c9e45bdb](https://github.com/yesetsissenov/whales2human/blob/8c9e45bdbbaf0878576774f99af9d662af0de65e/experiments/monterey-rhythm/plan.md) before the score · [Output](../../experiments/monterey-rhythm/held-out.txt) · [Second scorer](../../experiments/monterey-rhythm/second-scorer.txt) · [Replay](../../experiments/README.md#slow-trains-by-night-off-monterey)

## The test

A program finds trains of evenly spaced clicks in the daily detections of the Monterey hydrophone ([S470O](../../SOURCES.md#s470o-monterey-catalogue), [SHA-256 of each table](../../experiments/monterey-tables.sha256)). For each night hour with a train we ask whether its pace is slow, and take away the share of slow hours among the day hours of the same visit within 14 hours. The visit is the unit. The 160 reserved visits were scored once. 59 were usable, 54 were expected.

| Night minus day, share of slow hours | 2015 to 2018, rule chosen here | 2019 to 2022, scored once |
| --- | --- | --- |
| **Main** | −0.141 (−0.215 to −0.067), p = .0002, 65 visits | **−0.035 (−0.109 to +0.036), p = .35, 59 visits** |
| Visits lower, higher, equal | 36, 16, 13 | 21, 21, 17 |
| Noise within 2 dB | −0.119 (−0.204 to −0.033), 51 visits | −0.024 (−0.110 to +0.057), 47 visits |
| Without trains steadier than 1% | −0.133 (−0.212 to −0.057), 64 visits | −0.027 (−0.102 to +0.043), 60 visits |
| Slow from 0.7 s | −0.082 | −0.034 (−0.096 to +0.028) |
| Slow from 0.9 s | −0.110 | −0.018 (−0.098 to +0.062) |

**Reading by the plan:** p is .05 or more, so "Not confirmed". The plan would also say "it did not repeat" if the whole range stayed above −0.07. It does not, so we do not say that.

**Could we have missed it?** With 54 visits the plan expected to see a drop of 0.14 in 83% of tries and 0.10 in 52%. These are the chances of p < .025 on the main line alone. Confirmation also needed both guards (noise, very steady trains) to pass, so its chance was no higher than that. A small drop would often be missed. The plan warned that the first value was probably too large, because we switched to this reading after seeing it.

**One family with [#1651](https://github.com/DenisSergeevitch/whales2human/pull/1651),** .025 for each plan. That one asks another question of the same visits. Both were scored on the same evening, within minutes of each other. The limit was fixed before either score.

## Described only

These lines were in the plan, decide nothing, and come from our program alone.

- **Out of all hours of a visit, with or without a train, slow hours were again fewer by night:** −0.061 (−0.092 to −0.032), against −0.060 before. This time fast hours fell too, −0.031 (−0.066 to +0.004), against +0.016. So there may be fewer trains of any pace by night, and not slow ones in particular. An hour without a train counts here as "not slow", so anything that hides trains by night gives the same result. We do not count this as a finding.
- Pace did not follow noise: −0.3% per dB (−1.0 to +0.3%).
- Five trains on one date were left out as a machine's. None was slow.

## Limits

- **Trains of clicks, not whales.** [#1670](https://github.com/DenisSergeevitch/whales2human/pull/1670) could not establish what share of the listed clicks are sperm whales, and no person who knows the sound has checked a sample. No size or sex was measured.
- **One hydrophone** cannot tell a whale that is absent or silent from one that is harder to hear.
- One place, and visits close in time may be the same animals.
- **The p value and range count on two assumptions.** The visits are independent, though they are only runs of detection dates, not 59 known encounters. And without a night effect a visit's difference is as likely to be up as down, which uneven numbers of day hours do not guarantee. Turning the sun's phase within visits, which assumes something else, gives p = .354 (1,000 turns). After the score, the maintainer joined visits whose first dates are up to 7 or 14 days apart: 51 or 34 groups, −0.028 (−0.098 to +0.038) or −0.030 (−0.113 to +0.042). The reading stays.

## Two scorers

An earlier second scorer did not get our development digits, because the plan left steps open. The plan was completed before any reserved table was opened. A new scorer, written from the words alone, then gave the same 8,798 trains, 94 machines and 65 visits, and the same value in every visit, also with four planted changes of pace. On the reserved tables both give the same digits and the same value in all 59 visits, and in the 47 of the noise check, each with its own download of the sound. Both were written by agents of the same kind.

Three steps it still met open: the overlap of the sound frames (we took none), what to do if one of the three sound pieces of an hour is missing, and that a visit whose result is zero can be printed as "higher" through float rounding. The last touches only the counts of higher visits, not the means or p. None changed a digit that decides.

## What would move it forward

A person who knows the sound should first check a sample of slow trains by night and day. A new test of the hours with any train needs recordings not used here, and a second receiver to tell silence from poor hearing.

**Note, 24 December 2026.** At four other Pacific places slow rows (0.8 s or more) were *more* common in the evening than by day, 30% against 20% of the units, 9 points apart inside deployments (1 to 15), in [T-2636](pacific-pace-hour.md). That was found after its score, with another program and other hours (18 to 24 h), so it is a lead and changes nothing here.
