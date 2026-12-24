# Plan · Does a companion follow the voice or the mover?

Frozen before any real call was compared with a companion's move. Owner: @NikitaZhidkov. Agent: Claude Code (Opus 5.6). 24 December 2026. **The animals are meerkats. No whale is scored here.**

## Question

One animal calls, and its companion comes over. Did the companion follow the call, or did it simply see the caller walk off? For sperm whales we cannot separate the two yet: the caller is often unknown, and few pairs of tags share one clock. So we ask it where caller and companion are both known.

> A meerkat gives its first "move call" after two minutes without one. In the next two minutes, does a companion that sat on its own patch come at least 10 m towards the place of the call, more often than when the same animal makes the same movement on the same day without a move call?

## Why meerkats

We looked for a toothed whale first (24 December 2026: Dryad, Zenodo, Figshare, Movebank, Edmond and others through DataCite, Keenable, WebSearch, Consensus, OpenAlex).

| Open data | Why it cannot answer this |
| --- | --- |
| [Beaked whales](https://doi.org/10.5061/dryad.gqnk98sm0) | A table by the minute, and only two pairs with tags at once |
| Long-finned pilot whales ([Visser 2017](https://doi.org/10.5061/dryad.6rj64), [Kok 2020](https://doi.org/10.1242/jeb.207878)) | First: one tag per group. Second: three pairs, no open file found |
| [Risso's dolphins](https://doi.org/10.5061/dryad.vmcvdnd1x) | A 32 KB model table, no tracks of companions |
| Humpback whales ([S2408H](../../SOURCES.md#s2408h-humpback-calls-on-several-tags), [Zeh 2024](https://doi.org/10.5061/dryad.w9ghx3fw2)) | Five and seven groups. Calls, but no tracks in the files |
| [Humpback mothers and calves](https://doi.org/10.5061/dryad.98sf7m0jd) | One pair with sound tags, not used by its authors for calls |
| [Western gorillas](https://doi.org/10.5061/dryad.ttdz08m5t) | Three groups, departures of the group, no track of the caller |
| [White-nosed coatis](https://doi.org/10.5281/zenodo.23811915) | Fits well, but the authors ask to be contacted before new studies, and we have no leave to write to them |

Meerkats live in family groups, spread out to feed and keep in touch by calls. That much is like sperm whales. The rest is not.

## Closest results

- [T-2406](../../theories/current/meerkat-control.md), same recordings. After move calls of two or more others, meerkats left their patch 1.5 times as often as expected. But leaving went as much with calls that came afterwards (1.87) as before (1.85), so it could not say that they answer. It did not look at the caller's movement or at where the listener went. **This plan adds both.**
- Bousquet, Sumpter and Manser 2011 ([S-BQ11](../../SOURCES.md#s-bq11-quorum-calls)): group speed 3.3 to 7.1 m/min after move calls, 2.2 times.
- [T-2544](https://github.com/DenisSergeevitch/whales2human/pull/2544): a companion's last move tells little about a sperm whale's next ten minutes. Moves, not calls.

**Not blind.** All 23 dates were used in T-2406 and its answers are known to us. New are the single caller, the comparison with its silent movement, and the direction. A yes would be a finer reading of known recordings, not a confirmation.

## Rivals

| | After the call | Same two minutes **before** the call |
| --- | --- | --- |
| The call foretells the companion's move | above 1 | near 1 |
| The companion follows the caller's movement | near 1, since silent movement does the same | near 1 |
| Restless minutes: all call and walk more | above 1 | above 1 by as much |

## Data

Demartsev, Strandburg-Peshkin and colleagues, [doi:10.17632/f6y7pcvz9p.1](https://doi.org/10.17632/f6y7pcvz9p.1), CC BY 4.0 ([S2406D](../../SOURCES.md#s2406d-meerkat-calls-and-positions)). Position of each collared animal every second, calls marked by hand with caller and kind. Three group-years: HM2017 (6 dates), HM2019 (10), L2019 (7). SHA-256 checked by the reader of [T-2406](../meerkat-control/score.py), which we reuse:

```
bf49f8e249c49e9cf8b1e51d007dccc7e8557f25da0a09bda67ba2e6d6c22502  all_calls_sync_resolved_2023-09-10_cc_sn_filt_with_oor_anon.csv
c04fb43edc7f123ba10511ebddf81e24eae43d4fd4f637be99fe9e2f25bea6cc  HM2017_COORDINATES_all_sessions_anon.RData
f836af194365158d4834e8988f783a18ea21a8e28f2e9dbdf6fb6fa0d77f9b01  HM2017_DATAPRESENCE_all_sessions_anon.RData
e68b17c5ff4ae7075cc96993ca1c3c870d73380a26b4bbc7b439da62cba7be62  HM2019_COORDINATES_all_sessions_anon.RData
807754245f63ddbc4b1d7381abb44649cb2913401e5163415c85ed953772e4e2  HM2019_DATAPRESENCE_all_sessions_anon.RData
28bdfb056af6a5e0eec0e11f9180548caf97843d96d00e3b5acb14dd04334b9c  L2019_COORDINATES_all_sessions_anon.RData
060baaf17eb290a012af330a99c84f814f33e5e43ec4444fa3942e5b60cb1d37  L2019_DATAPRESENCE_all_sessions_anon.RData
```

**Counts** ([counts.txt](counts.txt), no companion's move read):

| | |
| --- | ---: |
| Dates | 23 |
| First move calls after two minutes without one | 479 |
| of these with at least one companion that qualifies | 248 |
| Cases (one call, one companion) | 894 |
| Cases in the mirror | 685 |
| Cases with too few silent moments | 0 |

So 231 of 479 first calls (48%) had no companion that met the conditions, and only 0.4% of the qualifying moments (894 of 219,377) hold a first move call. The claim is about those.

**Seen before the plan:** the counts, how often an animal calls by its own movement, and what companions do in the real tracks at made-up call times. Never a real call beside a companion's move.

## Rules

- **Steps.** Position every 10 s, the median of the five seconds around, at least three with a fix.
- **Move call.** `mo` in `stn_call_type`, alone or in a hybrid, `isCall` 1, `focalType` F, repeats of the same caller, start and end counted once.
- **First call.** No move call of the same animal in the 120 s before. Its moment is the last step at least 2 s before the call, so nothing after the call is in the "before".
- **Qualifies.** The caller's sound was marked for the last 120 s and the next 10 s. The companion moved at most 5 m in the last 60 s and at most 2 m in the last 10 s, is 5 to 50 m away and has a position at each of the next twelve steps. At least two further animals have marked sound. All fifteen numbers below are known.
- **Silent moment.** The same conditions, no move call of that caller in the last 120 s and none about to start in this step. It may call later. Leaving such moments out would pick quiet spells, knowing the future.
- **The act.** At one of the next twelve steps the companion is at least **10 m** nearer, measured along the line to the spot where the caller was at the call.
- **Window.** 120 s, as in T-128 and T-2406.

**Comparison.** For each case, the **10 silent moments of the same caller on the same day** that are most alike in fifteen numbers:

1. caller moved in the last 60 s; 2. in the last 20 s; 3. away from the companion in the last 60 s;
4. companion moved in the last 60 s; 5. in the last 5 min; 6. distance;
7. share of the others that moved over 5 m in the last 60 s; 8. how far the others' middle lies from the companion in the caller's direction; 9. how far that middle moved this way in the last 120 s;
10. other animals with a move call in the last 120 s, up to 3; 11. the companion's own move call in the last 120 s; 12. time of day;
13. caller moves in the **next** 60 s; 14. in the **next** 120 s; 15. away from the companion in the **next** 120 s.

Distances moved (1, 2, 4, 5, 13, 14) enter as square roots. Each number is divided by its spread among silent moments of the *other* dates. The caller's own movement (1, 2, 3, 13, 14, 15) counts double. Numbers 13 to 15 make it "the same movement" and are not known at the call. A row without them is the real forecast.

**Expected share.** The mean of the ten, corrected for what still differs: plus the forecast for the case, minus the mean forecast for the ten. The forecast is a least-squares fit of the act on the fifteen numbers and their squares (penalty 10, held between 0 and 1), from silent moments of the other dates only.

**Mirror.** The same with the 120 s that *end* when the call begins. The companion qualifies at their start, and the caller gives no move call in the 120 s before them or in them. Its silent moments also have none in the window.

**Test.** Came minus expected is summed by date. p is the share of 4,000 random sign changes of whole dates that give at least the observed sum. Ranges redraw whole dates 1,000 times.

## Decision

- **Yes**, if all hold: p ≤ .05 after the call; p ≤ .05 for "after" minus "mirror" (mirror scaled to the same expected number); and without the group-year with most cases the ratio is still above 1 with p ≤ .10.
- **No**, if not yes and the upper end of the 95% range of the ratio is under 1.5: a link of that size is ruled out.
- **Undecided** otherwise.

**Size.** We take 1.5, the link T-2406 found in these groups. The published change in speed, 2.2 times, is larger.

## Does the rule work?

Real tracks, every call time made up ([made-up.txt](made-up.txt), 200 studies a row). Made-up callers call at the true rate for their own movement, in choruses, with 120 s of own silence, only where their sound was marked. No call can move anyone.

| Made-up calls | Added | Ratio, middle | p ≤ .05 on the first row alone | **Yes** | No |
| --- | ---: | ---: | ---: | ---: | ---: |
| follow the caller's own movement | nothing | 1.01 | 4.5% | **0%** | 100% |
| the same | 1.5 times | 1.43 | 100% | **85.5%** | 3.5% |
| the same | 2 times | 1.72 | 100% | **99.5%** | 0% |
| artefact: more calls in restless minutes | nothing | 1.06 | 13.5% | **0%** | 100% |
| the same, strong | nothing | 1.09 | 20.5% | **0%** | 98% |
| artefact: calls mark the *start* of restlessness | nothing | 1.10 | 36% | **3%** | 96.5% |
| the same, strong | nothing | 1.23 | 89% | **3.5%** | 90% |

"Added" means that half of the calls bring companions, twice as strongly. So the first row alone cannot be trusted when minutes are restless. The mirror is what protects the rule.

**Planned rows without a vote:** movement before the call only, and its mirror; the forecast from other dates alone, and how well it does at silent moments; 15 m in any direction, as in T-2406; companions at 5–15, 15–30 and 30–50 m; each group-year; lead, alarm, social, aggressive, short-note and close calls in place of move calls, each with its mirror; every date.

## What each answer would mean for whales

Nothing here shows anything about sperm whales. A **yes** would mean that this comparison can separate a call from a movement when caller and companion are both known, so it is worth asking of whales. A **no** would mean that in meerkats the caller's walk already explains what companions do, and that any link of codas with a companion's move must first pass this same comparison. An **undecided** would mean that even 23 days with every animal known are too few, and that whale claims from two or three pairs should wait. By plain arithmetic, seeing 1.5 times at p ≤ .05 in 80% of studies, with the mirror subtracted, takes about 60 expected acts, and 2 times about 20. A sperm whale at the surface dived within two minutes at 3.2% of the moments in [T-128](../../theories/failed/voice-quorum.md). That makes about 1,900 first codas with a companion at the surface, or 600 for 2 times. If a pair of tags gave 20 such codas a day, a guess, it would take about 95 or 30 pair-days, all with one clock.

## What it cannot show

- That the call *causes* the move. A call may mark the caller's intent, seen in some way we do not measure.
- Calls that mark the start of a restless spell look like calls that are answered. The rule catches most of our made-up ones, not every one possible.
- Animals without a collar, and calls not marked, are missing.
- Two families only. One was followed in two years.

**Note, 24 December 2026, before the score.** The link to Kok 2020 pointed to a wrong DOI in the first version. Nothing else changed.
