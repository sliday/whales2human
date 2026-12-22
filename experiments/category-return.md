# Could different sampling rescue a test of two spectral categories?

[T02 · Shared rhythm](../theories/current/shared-rhythm.md) · exploratory design check · @ZabelinK with OpenAI Codex · 21 December 2026

**Out of 116 calls marked on two recorders, the best schedule with more than 34 seconds between decisions per B device allows five matched pairs.** Choosing the earliest calls allows three. Even if exactly one call in each pair is followed by a B start, a one-sided test at 5% size has at most **28.48% power** for threefold conditional odds. A second test that can use groups of unequal sizes reaches at most **27.54%** under its own conditioning rule.

This fails the [planned 80% target](category-return-plan.md). **We stopped before counting responses.** We learned which comparisons the recordings could support. Whether a sound category predicts another whale's next call remains open.

## One question on two devices

A and B each carry a tag. Take a series credited to A and also marked as nonfocal on B. Its manual [S58B spectral category](../SOURCES.md#s58b-spectral-labels) on A is *a* or *i*. At t, 400 ms after its last marked click **on B's device**, ask whether B will have a marked wearer start in (t,t+4 s]. The hypothesis favors *i*. Any such B start would count even if another voice intervened. A's second detection itself is never a B response. The categories are offline labels. We cannot place the end of the series or assign the source independently in real time.

Use [#620](https://github.com/DenisSergeevitch/whales2human/pull/620)'s four already studied dates. Keep one use of each cue. Compare only within the same directed pair, the same S19A timing type on A and the same class of time since the latest B wearer onset at or before t. The age classes in seconds are [0,2], (2,4], (4,8], (8,30] and none in 30 s. The respective counts are 29, 3, 6, 10 and 68. Rhythm, B's own activity and tag placement can otherwise predict the next entry.

For the primary comparison leave **strictly more than 34 seconds** between retained t values on the same B device. This keeps the 30 s histories and four-second evaluation windows separate. It does not make encounters independent or separate opposite directions on different devices. Also examine shorter spacings and no spacing.

## What survives matching

The [reader](category_source.py) reproduces the [#244](https://github.com/DenisSergeevitch/whales2human/pull/244) parent sample. Of 832 directed candidates, 304 lacked a clock match, 129 failed the disputed-history screen, 47 lacked a usable category or duration match and 146 fell outside B's annotated span. Of 206 remaining, 90 lacked a local match. The 116 linked cases pass the additional local checks. There are 48 *i* and 68 *a*. Only 78 calls in five of 14 directed-pair × rhythm groups have an opposite category in their group.

| Date | Calls | *i* | Pairs matching rhythm | Also B age | Earliest spaced calls | Spaced pairs | Best spaced pairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 15 | 6 | 6 | 3 | 2 | 0 | 0 |
| 2015-03-19 | 8 | 6 | 2 | 2 | 3 | 0 | 0 |
| 2015-03-31 | 60 | 29 | 12 | 12 | 15 | 2 | 4 |
| 2015-04-01 | 33 | 7 | 7 | 5 | 8 | 1 | 1 |
| Total | 116 | 48 | 27 | 22 | 28 | 3 | 5 |

Every column matches direction. The final two columns also match rhythm and age. Among the 28 earliest spaced calls only 12 in two of 16 groups allow a comparison. Their (*a*, *i*) counts are (2,8) and (1,1). Hence three pairs. An additional [coverage check](category-return-coverage.md) removes no cases.

The plan's first upper bound was 39 pairs from halving the 78 eligible calls. The actual rhythm groups contain (1,2), (1,2), (12,29), (9,7) and (9,6). Taking the smaller count in each gives **27**. Adding age reduces this to 22, already one below the 23 **discordances** needed for a tripling even with no spacing. A discordance means a pair with exactly one positive outcome. We have no count of actual discordances.

### Searching every permissible schedule

The [spacing extension](category-return-spacing.md) came after the count of three. Let each B recorder have its own list of times. At each position, keep the set of attainable vectors of *a* and *i* counts by group. Either skip this call, or add its count to every vector attainable strictly before t minus the required spacing. These choices exhaust the possibilities by the last selected time. Combine across B recorders. Groups with only one label can be omitted from this optimization since discarding a call cannot violate spacing. The [implementation](category_spacing.py) checks these steps against exhaustive subsets on small examples.

| Matching within each direction | >4 s | >10 s | >20 s | >34 s |
| --- | ---: | ---: | ---: | ---: |
| No additional match | 31 | 16 | 11 | 9 |
| Rhythm | 25 | 12 | 9 | 6 |
| Rhythm and B age | 22 | 11 | 8 | 5 |

These are best possible one-use pair counts. Short spacings allow shared history. The primary optimum of five falls to one if March 31 is removed, four if April 1 is removed and stays five for either other deletion. Across the seven choices of a direction to omit, the respective optima are one pair once, four once and five in the other five cases. Omitting a single group out of 26 gives one pair once, four once and five in the other 24 cases. No selection of calls solves that concentration.

## Two different power calculations

**Paired comparison.** Grant d independent discordances. Under within-pair exchangeability, the number favoring *i* is binomial with probability 1/2. Under conditional odds R use R/(1+R). Take the largest counts first, randomizing the boundary to reach size .05 exactly. Larger d cannot lower optimal power since extra observations may be ignored. At R = 2, 3 and 5, reaching .8 first requires 55, 23 and 13 discordances. For three discordances, the test rejects 40% of the time even at three wins, giving only .16875 power at R = 3. Its limiting power is .40. For five, it rejects at five wins and 12% of the time at four, giving (R⁵ + .6 R⁴)/(1+R)⁵. This reaches .284765625 at R = 3 and approaches one for very large R.

**All calls within groups.** For a group of a calls labelled *a*, i labelled *i*, and a hypothetical m positives, put weight C(i,k) C(a,m−k) on k positives after *i*. Here C means a binomial coefficient. This is the exact conditional null if all placements of m are equally likely. Assume the corresponding product law across groups. At common conditional odds R multiply each weight by Rᵏ, then normalize. Convolving across groups gives the total number of *i* positives. Its upper tail orders the likelihood ratio for every R > 1, so the same randomized rule is most powerful at each set of margins. Maximize its power over **every hypothetical m in every group**. For the optimized rows, also maximize over all admissible selections. No observed positive count enters the [calculation](category_power.py).

| Matching | All 116 available | Earliest with >34 s | Best selection with >34 s |
| --- | ---: | ---: | ---: |
| Direction | .809081 | .287640 | .383126 |
| Direction and B age | .728952 | .237811 | .330926 |
| Direction and rhythm | .764123 | .239362 | .315641 |
| Direction, rhythm and B age | .714757 | .215426 | .275418 |

These are best-case conditional powers at R = 3. **Dropping both controls and spacing can clear .8.** This matters for scope. The stopping rule concerns the rhythm-matched design, where even 182,784 possible sets of totals on all available calls give at most .764123. It does not cover every test on these recordings.

For the primary optimized design there are **87 distinct sets of informative group sizes**, after merging equivalent schedules and dropping single-label groups. Together they give 1,741 choices of totals. The best group counts are (2,1) and (4,6) with hypothetical totals 1 and 6. The null weights for 2 through 7 positives after *i* are 30, 175, 260, 138, 26, 1. Reject at six and seven, and with probability 3/92 at five. This gives **1,647/5,980** at R = 3. [Direct enumeration](category_check.py) checks all 92,373 binary assignments across the 87 designs, including the optima .162853 at R = 2 and .452816 at R = 5.

The paired test grants one positive per discordant pair. The all-call test fixes only each group's total and averages over all placements. Neither bound applies to the other test. Both grant favorable totals that may be impossible when earlier responses affect later eligibility. Exchangeability, the odds model, independence and stable source assignment are assumptions. The calculations are exact under those models, without a confidence interval for whale behavior.

## How the sample was built

Use the [source ledger](../SOURCES.md) and original bytes. The field recordings are from the Dominica Sperm Whale Project. Keep the four dates together across devices. The scripts use only the following files under an external directory `D`. The [reader](category_source.py) pins all 11 SHA-256 digests.

- [S01](../SOURCES.md#s01-dominica-dialogues) by Sharma et al. with Project CETI, revision `7228c8e`. Use `S01/DominicaCodas.csv` for dates by coda key. No standalone table license identified.
- [S19A](../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant, revision `aab40e2`. Save `dswp-2014-2016-retagged-maor-2025.csv` as `S19A/retagged.csv`. Use local roles, starts, intervals, A's `guy_coda_type` and coda keys. Separate CSV terms unclear.
- [S58B](../SOURCES.md#s58b-spectral-labels) by Beguš, Dąbkowski, Sprouse, Gruber and Gero. Use the OSF deposit's `S58B/codamd.csv` only. Require a unique focal key, `handv` a or i and duration within 1 ms of the S19A gap sum. No automated labels. Separate data terms unclear. Link only for these three tables.
- [S06](../SOURCES.md#s06-depth-and-posture) by Jacobs et al., Mendeley v2, CC BY 4.0. Keep the eight original `prh10.mat` names in `S06/` for 2014 tags 119a/b and 2015 tags 078a/c, 090a/b, 091a/b. Only finite pressure and pitch checks, at 10 Hz. No other tag reaches the sensor check.

Compare different devices on each date, equal click counts and all stored intervals within 2 ms. Exclude disputed credits by flagging **both** rows whenever both claim focal status by either focal field or local number one, even without clock agreement. This flags 109 rows across 23 tags. Valid wearer marks require both fields and complete positive gaps. For clock alignment use matches of at least three clicks. Take the median lag in the earliest densest closed three-second band with at least five matches. Require a unique match in both directions within 1.5 s of mapped time. B's mark of A must be nonfocal with local number above one. Shape matches can be accidental. Echoes, delays and the sound paths are unresolved.

Exclude disputed endings over 30 s at A's ending, its mapped time on B and the local ending on B. Require mapped and local B times inside the span from the first wearer start through the ending of the last wearer series by onset order. Check sensors from 20 s before through 10 s after at A, mapped B and local B. The [history check](category_age.py) also checks the 34 s window against B's outer span and flags disputed B starts and endings over the prior 30 s. These are retrospective coverage proxies. Later annotations can determine selection. We never constructed the four-second B response for this calculation. A working sensor cannot prove continuous acoustic coverage. Neither microphone identifies a listener.

## Credit and replay

[#58](https://github.com/DenisSergeevitch/whales2human/pull/58) by @vezmenov motivates the direction and 400 ms delay, asking about the next role given a start. [#168](https://github.com/DenisSergeevitch/whales2human/pull/168) and [#323](https://github.com/DenisSergeevitch/whales2human/pull/323) condition on a return to examine its category. We use @Takexito's [#244](https://github.com/DenisSergeevitch/whales2human/pull/244) sample, @Waland2's [#467](https://github.com/DenisSergeevitch/whales2human/pull/467) and @weals-theater's [#616](https://github.com/DenisSergeevitch/whales2human/pull/616) alignment work and @TeaOwl's [#620](https://github.com/DenisSergeevitch/whales2human/pull/620) local matches. That study predicts movement. [#458](https://github.com/DenisSergeevitch/whales2human/pull/458), [#208](https://github.com/DenisSergeevitch/whales2human/pull/208) by @ifgolubev and [#979](https://github.com/DenisSergeevitch/whales2human/pull/979) by @lemonleks motivate checking B's own schedule. See [#248](https://github.com/DenisSergeevitch/whales2human/pull/248) and [#900](https://github.com/DenisSergeevitch/whales2human/pull/900) for constrained selections, [#849](https://github.com/DenisSergeevitch/whales2human/pull/849) for maximizing conditional power and [#961](https://github.com/DenisSergeevitch/whales2human/pull/961) for within-recording contrasts. The new check combines all permissible selections with all response totals in this particular two-tag comparison.

CPython 3.13, standard library, assertions enabled. No manual matching.

```sh
python3 -I -B experiments/category_source.py "$D"
for s in age spacing power
do
  python3 -I -B "experiments/category_$s.py" --test
  python3 -I -B "experiments/category_$s.py" "$D"
done
python3 -I -B experiments/category_check.py "$D"
```

Expect one source object with equal decimal and float membership, then 16 support, 12 spacing and 15 power lines, apart from test messages. The final check prints the four date rows above, identified by day of year, and the direct verification with B age counts. Codex wrote the scripts and report for @ZabelinK. Additional checks included a separate integer-time replay of age and spacing, a separate subset optimizer and an independent power calculation on aggregate counts.

More independent paired deployments with both categories in comparable rhythms and recipient histories would change the design. The number of useful contrasts matters more here than simply collecting more calls in the busiest exchange.
