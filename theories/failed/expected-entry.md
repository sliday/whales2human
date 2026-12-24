# T-837 · An on-time coda did not improve the S19A return forecast

**The forecast failed its main test.** On seven development dates the tag wearer
started a new series of clicks within half a second on **13 of 48**
occasions when another voice started on schedule, against **36 of 159**
when its expected start went unmarked. Knowing about that start made
the forecast slightly worse after accounting for earlier behavior and
giving each date equal weight.

Adding the cue lowered error on both May 2018 dates. The wearer returned quickly
after 9/17 marked starts and 5/33 blanks. In **8 of those 9** quick pairs
the wearer's first click reached the recorder before the other voice's
third. **We would expect 6.7 of 9** if each quick return fell independently
and uniformly within its half-second window. The chance of at least eight
would be 19%. The order alone gives little evidence of a response.

@Waland2 with OpenAI Codex · [#837](https://github.com/DenisSergeevitch/whales2human/pull/837)
· [T02](../current/shared-rhythm.md) · [Plan and decisions](../../experiments/expected-entry-plan.md)
· [Replay](../../experiments/README.md#on-time-starts-t-837)

## Set the clock before the sound

[Earlier work](https://github.com/DenisSergeevitch/whales2human/pull/737)
found many wearer starts just after another voice began.
[Changing the comparison moments](https://github.com/DenisSergeevitch/whales2human/pull/740)
changed the apparent advantage of going first. Both voices might be
following the same rhythm. Instead of starting the test when a call
arrives, use the previous two starts to schedule it.

Suppose the other voice A started at 0 and 4 seconds. Expect another
start at 8. At 8.5 seconds, predict whether the wearer B will start
in the next half-second. Add just one fact to the history forecast.
Was there an A start after 7.75 and through 8.25 seconds? The test
runs at 8.5 even if the answer is no.

A pools annotations attributed to whales other than the tag wearer.
B last started 1–8 seconds ago.
We score timing **given that B has another marked start within eight
seconds in the excerpt**. This future condition defines the sample.
Neither model sees the wait. A blank means no marked A onset in the
slot. Coverage cannot establish silence. The procedure assumes immediate
access to the published onset and role, which may require later clicks
in practice.

## How much did the forecast change?

Lower log loss is better. Savings are history loss minus updated loss
in nats per forecast, averaged within dates then across dates. History
includes A's projected period and prior activity, B's previous period,
elapsed time, click recency and activity, plus B's depth, pitch, changes
and acceleration on [S06](../../SOURCES.md#s06-depth-and-posture).
Fit ridge logistic models on the other six development dates, then fit
on all seven for later tests. May lacks aligned motion here, so both
May models use timing alone. No recording date crosses a split.

| Sample | Quick after marked | Quick after blank | History | With mark | Saved | Drop one scoring date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) development | 13/48 | 36/159 | .355390 | .357277 | −.001887 | −.005163 to +.004524 |
| S19A later | 0/4 | 5/23 | .380414 | .387623 | −.007209 | −.008732 to −.005145 |
| [S04](../../SOURCES.md#s04-may-recordings) May | 9/17 | 5/33 | .530061 | .519938 | +.010123 | +.007777 to +.012468 |

The plan required a saving of .005 in both S19A samples. The fitted
effect was positive in every development fold. Only four development dates had
both slot types. The later comparison missed the floor of 20 marked
slots and three dates with both types. Its result is inconclusive.
The May gain is a secondary result. All dates have been studied before.

| Date and tag | Quick after marked | Quick after blank | Saved |
| --- | ---: | ---: | ---: |
| 2014-04-16 · 106a | 0/2 | — | −.040353 |
| 2014-04-24 · 114b | 0/4 | 0/3 | −.001131 |
| 2014-04-29 · 119b | — | 0/3 | +.004643 |
| 2015-03-02 · 061b | 10/32 | 24/99 | +.001204 |
| 2015-03-19 · 078a | 1/3 | 4/16 | +.003176 |
| 2015-03-26 · 085a | 2/7 | 8/36 | +.001487 |
| 2015-03-31 · 090b | — | 0/2 | +.017765 |
| 2015-04-01 · 091b | 0/1 | 1/5 | −.004900 |
| 2015-04-07 · 097a | 0/1 | — | −.003265 |
| 2015-04-10 · 100b | 0/2 | 1/6 | −.001070 |
| 2016-04-12 · 103a | — | 1/8 | +.000405 |
| 2016-04-24 · 115b | — | 1/2 | −.017526 |
| 2016-05-13 · 134a | — | 1/2 | −.016898 |
| 2018-05-20 · 140 | 4/6 | 5/25 | +.007777 |
| 2018-05-23 · 143 | 5/11 | 0/8 | +.012468 |

- Weighting every forecast equally gives +.001173 on development.
  March 2 supplies 131/207. Refitting without it gives −.004936 on the
  other six development dates, −.005647 on later S19A and +.002849 in May.
  Removing April 16 from scoring alone changes the development sign. At S19A
  lines 3236 and 3238, line 3239 raised the chance of a quick return
  from 38.5% to 43.1%. Line 3241 came too late.
- The middle 95% of all ordered resamples of seven fixed date scores
  runs from −.01613 to +.00834. This measures sensitivity to date weights.
  Individuals can recur and fits share training data.
- Rotating the marks within excerpts with the fits fixed matched or
  beat the gain in 356/999 draws on development, 453/999 on later S19A
  and 27/999 in May. The shifts include zero. On three development dates
  and four later dates every shift preserves every mark because each
  excerpt has only one slot type. Elsewhere a shift can also change the
  relationship to movement. The May comparison is exploratory on two
  previously studied dates.
- Removing any one May sheet from scoring **without refitting** kept
  its date's saving positive. Dropping 140a clip 2 reduced May 20 to +.001500.
  Marked slots contributed +.007751 of May 20's +.007777 and +.008680
  of May 23's +.012468, dividing each sum by all forecasts that day.

## How much do the raw rates tell us?

These post hoc comparisons count quick returns without fitting a forecast.
On development the difference was +4.4 percentage points (pooled 95%
confidence interval −8.3 to +19.5, two-sided Fisher p = .56). Comparing within
dates gave an odds ratio of 1.42 (95% interval 0.67–3.04). Without
March 2 the rates were 3/16 after a mark and 12/60 after a blank.

In May only **4 of 10** contributing clips had both slot types. One
clip, 143a clip 7, supplied 10/17 marked slots and 4/9 quick marked
returns. Pooling all slots gives two-sided Fisher p = .008. Randomly
reassigning marks within each clip, keeping both the number of marks
and the number of quick returns fixed, gives a 5.3% chance of at least
nine quick marked returns (exact two-sided p = .078). The odds ratio
within clips was 18.25 with a wide 95% interval of 0.95–351. Repeated
targets and shared histories weaken the assumption that slots within
a clip are interchangeable. May still supplies only two recording dates.

## When could B use the cue?

| Timely B starts after marked A | A click 2 by forecast | Click 3 by forecast | Click 3 + 100 ms by forecast | Click 3 + 100 ms before B |
| --- | ---: | ---: | ---: | ---: |
| Development (13) | 7 | 1 | 0 | 1 |
| May 2018 (9) | 5 | 1 | 1 | 1 |

The 100 ms is an assumed reporting delay. This tests when the cue
might be available to a detector. We do not know how long a whale needs.
With zero delay, B preceded click three in 10/13 development cases by 49–378 ms and
8/9 May cases by 54–399 ms. If the assignments and sound paths are
right and the order at the tag matches that at B, those starts could
not have waited for click three.

The clock already puts a quick B start 0.25–1.25 s after A's marked
start. Following [@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/837#pullrequestreview-6443576675),
we held A's clicks fixed and used the fraction of each scoring window
before click three as the chance of B going first. In May, three windows
lay entirely before click three and one entirely after it. Only five
could give either order. Combining independent uniform starts gives
6.7/9 expected in May (75%, probability of at least eight .19) and
8.5/13 on development (65%, probability of at least ten .23).
This checks the window design. It cannot distinguish a quick response
to clicks one or two from unrelated starts.

Four of the five quick marked pairs on May 23 came from 143a clip 7.
In the largest May gain, row 11 raised
the probability from 9.5% to 10.9% and row 10 started in time. Its
first click preceded row 11's third by 129 ms. In 143a clip 5, row 6's
third preceded row 7 by 623 ms. Local peaks near both marks confirm
all nine orders after filtering the mono audio at 3–20 kHz and finding
energy peaks within 2 ms of the marks. Reflections or different
paths to the animal could change what arrived first there.

Post hoc, [T-108's waveform screen](early-entry.md#two-close-examples-in-may)
passed **0/9** quick pairs and **2/8** slower ones. It requires strong
similarity within each opening and low similarity across them. It also
passed only 11/159 comparisons pairing those nine cues with other wearer
codas at least two seconds away in the same sheet. Those comparisons
reuse marks. A failed screen cannot identify a shared caller. No May
quick pair has independent support from this check.

## Challenges to the result

| Change | Development saved | Later saved | May saved |
| --- | ---: | ---: | ---: |
| Offline, predict half a second ending 0.5 s **before** the expected start | −.013344 | +.001624 | +.000931 |
| Include waits without a marked B return within eight seconds | +.000067 | −.006750 | +.020026 |
| Report A only after click three plus 100 ms | +.019365 | +.006997 | −.014571 |
| No intervening A start before the slot or B clicks from slot opening to forecast | −.003493 | −.014127 | +.014702 |
| Omit motion from both fits | −.004013 | −.004584 | +.010123 |

The earlier check uses a future flag and separately eligible waits.
Dropping the planned eight-second return requirement gives 13/59 vs
36/201 on development and 9/21 vs 5/46 in May. Four of the 17 extra May
forecasts had less than eight seconds of audio left. In
`sw140b_Coda_11` one forecast fell 0.40 s past the end of the clip.
These additional cases count missing marks as misses. They cannot
establish silence and none entered the primary score.

The delayed fit learned the **opposite** direction. All five reportable
development flags and all three later flags missed. No rule that only
raises the history probability at those flags can improve log loss, even
if it can choose each increase in hindsight. The May flag survived twice,
with one timely start. Its gain reversed. The fourth check kept 88, 17
and 34 forecasts for 86, 17 and 31 distinct returns. With the original
fits and equal weight per forecast the savings were +.004391, −.007124
and +.014760. The fifth check is post hoc.

## Coverage and assignment

[Assayag et al. and the Dominica Sperm Whale Project](../../SOURCES.md#s19a-retagged-deployment)
provided S19A, [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)
provided tag motion and [Gubnitsky et al.](../../SOURCES.md#s04-may-recordings)
provided May sheets and audio. Use one S19A view per date and the 17
eligible May sheets. In 43/48 development flags and 4/4 later flags,
the two earlier starts and new A share a local role code. Those include
12 of the 13 quick development returns. Codes need not identify individuals.

| Counts in selection order | Development | Later | May |
| --- | ---: | ---: | ---: |
| Excerpts / codas / parsed click positions | 99 / 2,423 / 13,925 | 42 / 566 / 3,043 | 17 / 399 / 2,243 |
| Consecutive A pairs | 1,498 | 335 | 158 |
| Outside 1.5–8 s / overlapping deadlines | 409 / 29 | 57 / 8 | 36 / 2 |
| No prior B within 8 s / already started within 1 s | 583 / 145 | 159 / 45 | 22 / 29 |
| History or slot quality / unavailable motion | 59 / 8 | 18 / 0 | 2 / 0 |
| No B follow-up / suspect target | 53 / 5 | 17 / 4 | 17 / 0 |
| Kept / distinct targets / contributing excerpts | 207 / 188 / 32 | 27 / 26 / 15 | 50 / 44 / 10 |

Parsed positions include invalid rows before screening and at most 41
per S19A row. Screen both sides of double wearer credits across tags
(equal length ≥4, every gap within 2 ms), competing clicks within 2 ms
of an onset, nonpositive gaps and unusable counts. These retrospective
checks can use later annotations. They never replace a rejected target
with a more convenient one. Overlapping histories and repeated targets
remain. Codex wrote the plan, scorer and [independent calculation](../../experiments/expected_entry_check.py).
The second implementation recovered all 284 trials and matched
probabilities and gains within 0.000001 on the same observations.

**Next test.** Set the same clocks on new continuously recorded tag pairs.
Verify the two senders independently of timing, record when the first
arrival can actually be assigned, and compare on-time and missed slots
at matched prior movement. Both a shared rhythm and the way overlapping
calls were marked remain plausible here.
