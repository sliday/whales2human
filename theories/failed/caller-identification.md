# T01 · Five clicks and the identity of the caller

**We could distinguish two known candidates on older dates. We could not reliably name the caller on later recordings.**
With a full list of candidates, we scored 71 correct on 368 calls from known labels.
A uniform guess within each social unit gives 81.93 expected.

We tested whether a person can recover a caller label from timing.
We have no evidence here that whales use these calls to announce their names.
See the [paired departures](../current/paired-voices.md) for what the other tag recorded.

## The later recordings

We gave the analyst the social unit and withheld the list of whales present.
We built one reference profile per member with calls on at least two older dates.
We used 988 labelled five-click calls. We had seven candidates in unit F and four each in J and U.
We kept these profiles fixed.

We classified [S22](../../SOURCES.md#s22-retagged-dominica-codas) calls from 2014–2016.
We used labels that credited the tag wearer. The reference label can be wrong.
We did not use the tag name to predict the caller.

| Selection | Calls |
| --- | ---: |
| All marks | 3,933 |
| Exclude other or unspecified roles | 2,510 |
| Exclude other lengths | 271 |
| Exclude unknown identity | 33 |
| Exclude a competing start during the call | 264 |
| Exclude possible double credits on other tags | 96 |
| Eligible before checking the unit | 759 |
| Units A, N or S without two reference profiles | 376 |
| Supported units F, J and U | 383 |
| Of those, calls from a label outside the reference list | 15 |

### All candidates in the unit

We chose the nearest reference by the sum of absolute differences across four gaps.
We also tried total duration and each gap as a fraction of duration.
The tag labels in the last column were absent from the older reference list.

| Date | Known calls | Four gaps correct | Duration correct | Fractions correct | Calls from unfamiliar labels |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-24 | 17 | 7 | 7 | 5 | 0 |
| 2015-03-19 | 38 | 0 | 0 | 0 | 15 |
| 2015-03-26 | 114 | 19 | 19 | 19 | 0 |
| 2015-03-31 | 117 | 13 | 13 | 13 | 0 |
| 2015-04-10 | 50 | 21 | 22 | 4 | 0 |
| 2016-05-12 | 21 | 11 | 11 | 10 | 0 |
| 2016-05-13 | 11 | 0 | 0 | 2 | 0 |
| **Total** | **368** | **71** | **72** | **53** | **15** |

We scored **19.29%** on known calls with raw gaps against **22.26%** for uniform guesses.
When we weighted dates equally, we obtained 23.33% against 23.77%.
We omitted each date in turn. The difference ranged from −5.07 to +3.66 percentage points.
The most frequent older label in each unit never occurred among the later targets.
That baseline scored zero. The available individuals changed between periods.

### Allow an unknown answer

We named a whale only when its profile was at most half as far away as the next profile.
We required a unique winner. We counted all 383 supported calls.

| Measure | Observed | Required |
| --- | ---: | ---: |
| Fraction answered | 130/383 (33.9%) | ≥50% |
| Correct among answers | 46/130 (35.4%) | ≥90% |
| Unfamiliar calls rejected | 12/15 (80%) | ≥90% |
| Dates with familiar labels | 7 | ≥5 |
| Dates with unfamiliar labels | 1 | ≥5 |

We made 84 errors and abstained 253 times. One whale on 31 March accounted for 71 errors.
For example, the table credits label 5560 on rows 1960 and 1964. We chose 5130 both times.
We repeated the comparison without 31 March. We then answered 49 of 266 calls and got 36 right.
The precision of 73.5% still missed the target.

All 15 unfamiliar calls came from label 6070 on 19 March.
The three mistaken answers were 5561 twice and 5560 once.
We cannot estimate general performance on unfamiliar animals from a single whale.

## The advantage of knowing the two names

One later date had two candidates in one unit with earlier reference profiles.
On 10 April 2015 we found 71 five-click calls in unit J.
We excluded 21 with competing starts. No focal mark met the double-credit rule.
We changed the candidate list on the same 50 calls and kept the timing profiles fixed.

| Candidates | ID 5979 correct | ID 5981 correct | Balanced accuracy | Uniform guess |
| --- | ---: | ---: | ---: | ---: |
| Two known to be present | 32/33 | 4/17 | 60.25% | 50% |
| Four in the reference list | 17/33 | 4/17 | 37.52% | 25% |

Balanced accuracy gives each whale equal weight. The chance level changes with the number of candidates.
Both comparisons beat their own chance level on this date.
All 13 errors for 5981 in the two-way choice occurred within 66 seconds.
Each whale had its own recorder. We cannot separate recorder effects from identity on one date.

Duration made the same two-way decisions as raw gaps. Fractions gave 61.14%.
Including overlapping calls gave 72.91% for gaps and 67.35% for fractions.
Only one retained call followed 60 seconds without a prior marked start.
There was no two-whale comparison left under that requirement.

## The older two-candidate test

We began with [Gero and colleagues' Dominica observations in S01](../../SOURCES.md#s01-dominica-dialogues).
We read the [published identity study](https://doi.org/10.1098/rsos.150372) before this analysis.
The authors used photographic identification and pulse intervals within clicks to attribute calls.
We used the gaps **between** clicks. We cannot verify each original assignment.
We treat this as a reanalysis of overlapping data.

We kept 4,930 of 8,719 rows through 2012. We removed 3,311 without a single valid four-digit label.
Of 1,619 labelled calls, 575 had another length. All 1,044 remaining calls had four positive gaps.
We had 21 labels on 38 dates. Of these calls, 56 lacked an eligible reference on another date.
Another 72 lacked a qualifying rival in the same unit on the test date.

We held out one calendar date at a time. For each caller we averaged the gaps within other dates.
We then averaged those daily profiles. We gave the analyst the two candidates and the end of each call.
We compared the same two labels on the same date, in the same social unit.
We scored both speakers equally, then averaged pairs within dates and gave dates equal weight.

| Test | Distinct calls | Pairs across dates | Dates | Raw gaps | Duration | Fractions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Other dates | 916 | 63 | 23 | 66.94% | 64.14% | 74.25% |
| Other years | 854 | 56 | 19 | 63.71% | 59.53% | 72.38% |
| At least two other dates | 874 | 61 | 21 | 67.64% | 64.57% | 75.46% |
| Earlier dates alone | 729 | 48 | 18 | 67.76% | 64.64% | 71.38% |
| Type 5R1 only | 138 | 9 | 5 | 82.81% | 59.80% | 82.28% |
| Type 1+1+3 only | 503 | 28 | 15 | 56.94% | 54.10% | 53.57% |

We tested 14 labels in three units. Rival choices reused some calls.
The 916 calls yielded 2,030 choices with 1,249 correct, 781 wrong and no ties for raw gaps.
The unweighted count gives more influence to prolific callers.
See the [pair scores](../../experiments/identity-pairs.csv) for each date and candidate.

We shuffled whole groups of calls between labels within each unit and date.
We rebuilt the profiles for each shuffle. None of 1,999 shuffles reached 66.94%.
The mean was 49.90%. Including the observed result gives a one-sided fraction of 1/2,000.
This assumes we can exchange callers' groups of calls within a date under the null.

We removed each date and rebuilt the profiles. Accuracy ranged from 65.39% to 72.09%.
Removing one unit at a time gave 63.84% to 70.05%.
The primary result passed our criteria against chance. The gain over duration was 2.81 points.
We required five points to credit the four raw gaps beyond duration.

In a later diagnostic, we chose the caller who used the published call type more often on other dates.
We scored 77.17%. The type labels use the corpus. The within-type tests also involve different animals and dates.
We cannot separate repertoire preferences from an individual signature in these comparisons.

### Two labels for one pattern

[The later repertoire study](later-repertoire.md) identified identical gaps under different labels.
We removed both rows (3382 and 3387 in the older S01 catalogue) before we rebuilt the reference profiles.
We kept 914 test calls across the same 63 pairs on 23 dates.
Raw gaps scored 66.63%, duration 64.24% and proportions 74.25%. The full roster score stayed at 71/368.
This sensitivity check leaves the original decision unchanged.

## Decision

Keep the evidence that timing helps in a constrained choice between familiar candidates.
Reject the claim that these rules reliably identify an individual without a list of animals present.
Test on new encounters with independent locations, multiple recordings per animal and unfamiliar callers.
Record the available candidates before listening. Do not assign a reply from a predicted identity alone.

[Plan and changes](../../experiments/voices-plan.md) · [Commands](../../experiments/README.md#caller-identification) · [Translation criteria](../current/dive-intention.md#evidence-for-translation)
