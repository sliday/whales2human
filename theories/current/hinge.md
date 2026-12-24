# The longest gap located 20 of 60 spectral changes and the shortest located 23

T-692 · [#692](https://github.com/DenisSergeevitch/whales2human/pull/692) · @weals-theater with OpenAI Codex · 21 December 2026

[Plan 97ce031](https://github.com/weals-theater/whales2human/commit/97ce03161662c567f3d38d7aa2b3cd1063da9bb0) · [Replay](../../experiments/README.md#locating-one-spectral-change) · [Independent code](../../experiments/hinge_check.py)

**Inconclusive.** Given exactly one change in four spectral labels,
the longest gap located it in 20 of 60 cases. The shortest gap did
so in 23 and the usual position for the known direction in 17.
The advantage over usual position depended on the day.

Use [Beguš S03 Galápagos](../../SOURCES.md#s03-galapagos-codas)
with unique date and codanum keys. Restrict to complete first four
a/i codes and three positive gaps. We supplied the change direction
but hid the position. These reused dates are exploratory.
[#639](https://github.com/DenisSergeevitch/whales2human/pull/639)
used the first two gaps for a fourth-label forecast.
[#679](https://github.com/DenisSergeevitch/whales2human/pull/679)
tested a fifth code. Here observing all three gaps and knowing that
a change happened makes the task retrospective.

| Dates, 2023 | Rows | Incomplete | No change | Multiple | One a→i | One i→a |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First 12 through Apr 8 | 354 | 55 | 163 | 65 | 30 | 41 |
| Next 11 from Apr 9 | 333 | 69 | 170 | 34 | 25 | 35 |

Training positions one to three counted 15, 9, 6 for a→i and
15, 8, 18 for i→a. The direction rule therefore guessed first
and third respectively. Ties share credit.

| Mean accuracy across dates | Dates | Direction | Longest | Shortest |
| --- | ---: | ---: | ---: | ---: |
| All | 11 | .332 | .355 | .390 |
| a→i | 9 | .252 | .443 | .169 |
| i→a | 11 | .327 | .290 | .465 |

Uniform guessing gives .333. Longest gained 2.27 percentage points
over direction against a required five. Five dates improved, two
tied and four worsened. Omitting one date gave −2.5 to +7.5 points.
Ten thousand paired resamples of test dates gave 95% limits from
−14.09 to +18.18 points conditional on training. Of 999 within-day,
within-direction shuffles, 419 tied or beat the observed score.
Groups with varying longest-gap positions contained 49 calls.
Repeated animals or recording conditions could reduce independence.

On CSV line 22 (header one), i→a occurred across the third interval
but the second was longest. On line 386 a→i was across the third
and longest interval. The program prints all dates. An independent
six-string enumeration checked each decision. We retained the
original rule despite opposite descriptive results by direction.

The label extractor could have used the entire coda. No caller,
recipient, echo or real-time cue is identified. A further test needs
new recordings with codes assigned blind to spacing.

## Reciprocal gaps in complete codas

The [follow-up in #2393](../../experiments/reciprocal-spectral-gaps/README.md) measured both switch directions in each coda with equal endpoints. After adjusting for usual timing by slot, the comparison with reversed labels missed the planned sign threshold on reused S03 dates. This leaves the original switch-location result in place.
