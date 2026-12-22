# The thirty plans in full

Written by five agents and revised by a sixth on 2026-12-22, before any code or score. [Summary and shared rules](../thirty-plan.md). Where a plan's own threshold differs from the shared decision rule, the shared rule decides.

## Changes made by the reviewing agent

- **ALL.** Verdicts aligned with experiments/thirty-plan.md. A pass now needs Holm over the 30 tests at .05, every leave-one-date-out p <= .05, and the stated direction on more than half the dates. This replaces the plans' own thresholds (D1-D6 used p <= .005; several B and C plans used a leave-one-date-out p of .10). Power is now reported at p .05 for the fail rule and at .0017, the Holm floor. Recommendation, not made here: thirty-plan.md says any p > .05 'fails', but every plan calls a low-power non-pass inconclusive. The plan should say such a result is 'not shown'.
- **ALL-coverage.** In the B and C tests, the comparison moments are now called 'unmarked', not 'silent'. Most S19A annotation lies in 232 short excerpts (161 min in all). Excerpt selection is named as a rival, and an in-excerpt variant is kept where the plan had one.
- **A1.** Kept. Brought in line with the Holm/LODO rule: with two dates, each date alone needs p <= .05, and the near-minus-far contrast is required for a pass. Recorded that A1 and A2 share their predictor events. Critic re-checked the S429C tag names and buzz shares (structure only).
- **A2.** Kept. Recorded as a pre-specified subset of next-click prediction 3, which was seen pooled on 8 dates; A2 covers buzz starts and true silences on 2 of those dates. Not independent of A1. Verdict aligned.
- **A3.** Kept. Added #312 (Norway, regular click returns on two tag pairs) as a closest prior. Pass now needs the Holm/LODO rule plus the onset-separated subset and the contamination limit.
- **A4.** REPLACED. The draft (partner 30-s silence -> listener 30-s silence within 5 min) duplicated D3: its author said the events are mostly ends of foraging bouts on the same pairs, testing the same 'stop together' idea, and it was close to #799 and T-180. The new A4 is a relay at depth: does a partner's bout start predict the end of the listener's foraging bout within 10-300 s? It uses the 1,202 wrong clocks of 10 min or more, a bout-age baseline, a decoy check for phase-locked cycles, and leaves 241 out of the primary score. Eligible counts were taken at wrong clocks only.
- **A5.** 'Listener S06 depth above 20 m' was ambiguous. It now reads 'deeper than 20 m', read at the round(10*sensor_time) index, with 078c used only before 16,316 s. Noted that A5 shares its predictor with the new A4, with disjoint listener states. Verdict aligned.
- **A6.** Kept as the approach test on 8 dates. Draft D4 (listed buzz -> approach on 140/241/215) asked the same question and is folded in as a no-vote sensitivity. Verdict aligned.
- **B1.** The post-coda window, counting clicks only in (e, s+8], is now a required pass condition instead of a no-vote check. Without it, masking of listed clicks during a loud coda (the gate idea in draft C3) could produce the effect. Verdict aligned.
- **B2.** Kept. Noted that draft C3 was dropped as its duplicate. Verdict aligned.
- **B3.** Kept. Verdict aligned only.
- **B4.** Kept. Verdict aligned only. The null has 1,082 shifts, which meets the 999 minimum.
- **B5.** Kept. Verdict aligned only.
- **B6.** Kept. Added T-213, #359 and T-131 as priors: reply timing on S19A has been tested before, so only the silent-descent phase is new. Added an own-rhythm descriptive (time since the wearer's last coda). Noted that the coverage rule biases against a pass.
- **C1.** REPLACED. The draft (heard surface coda -> sooner departure) repeated #155 and #514 on the same S06+S19A tags; it was the forward version of #155's matched-surface-time design. It was also partly unblinded. The new C1 asks whether heard codas during the ascent predict a longer following surface interval. It matches on the preceding dive's duration, adds an S_own control, and uses the CD9 shift null. The CD1-CD11 common definitions stay in C1's inputs.
- **C2.** Kept. Verdict aligned (LODO .05). Noted that it shares its ascents with the new C1.
- **C3.** REPLACED. The draft (later echolocation onset when codas are heard around departure) duplicated B2 on the same dives, and it read clicks from the wrong sw16_134a list. Its masking gate moved to B1. The new C3 asks whether heard codas in an active descent predict a shallower bottom depth for that dive, compared with the same tag's dives at the same depth, speed and pitch.
- **C4.** Kept. Spelled out the coda->click->sensor clock chain. Added a note to record the 061c SHA-256. Verdict aligned.
- **C5.** Kept. Added a tag-on-period sensitivity (without the first 1,800 s), because 119a/b and 078a units fall before the first deep dive. Verdict aligned.
- **C6.** Kept. Verdict aligned. Noted that C3 now asks about the whole dive after the same codas.
- **D1.** Fixed the 091a S06 clock. The draft used 2000.24 s all day, but next-click.md prescribes 2011.47 s before 6,432 s and 2000.24 s after. The fix maps 091a sensor time u to click time u + 11.23*(u > 6432) and uses PAIRS, leaving out 30 s around 6,432 s. The draft's clock gate (click-file z against S06 at sensor_time) would have dropped 091a for this already-handled offset, and it checks file identity, not timing. It is replaced by click_clock.py --score lags within 3 s. Hold rule aligned with Holm. Added #373 as a prior.
- **D2.** Uses D1's corrected clock map: partner clicks go through PAIRS, then the listener's sensor_time. Verdict aligned. Added #191 as a prior.
- **D3.** Kept, and it absorbs the 'stop together' question from the old A4. Added T-180 (#180), the same stop-to-stop question on Gulf data, and #799 as priors. Verdict aligned.
- **D4.** REPLACED. The draft (partner buzz -> listener vertical approach, 3 buzz dates) duplicated A6 and lives on as A6's sensitivity. The new D4 asks whether a partner's strike-like acceleration burst at 300 m or deeper predicts a listener burst 3-30 s later. It runs on the 7 S06 pairs, 5 dates, using the listener's local-rate baseline, 2,162 wrong clocks and a required near-minus-far contrast. It is the movement counterpart of A1 for dates whose click lists have no buzzes. A is finite in all files, and there are 45-125 bursts per tag.
- **D5.** Uses D1's corrected clock map. Verdict aligned. Added #527 as a prior. Noted that the new D4 uses the same pairs.
- **D6.** Uses D1's corrected clock map. Verdict aligned. Added #373 and A4 (relay at depth) as related.
- **E1.** Kept unchanged apart from wording.
- **E2.** Kept. Noted that the sw16_134a and 134b lists include buzzes (gap share .77 and .60) while 134ad does not (.001), so the a/ad and b/ad pairs may cross deployments. Critic confirmed all 27 candidate pairs exist.
- **E3.** Kept. Noted that the #429 nearest-match scan saw at most 7 runs at any other offset, so C may be small.
- **E4.** Kept. Critic re-derived all five published offsets from pursuit_origins.CLOCKS (5,848; 13,885; 8,037; 1,283; 21,907).
- **E5.** Kept. Added #554, #645 and #1045 as closest priors. Critic confirmed the buzz-gap shares (.08 vs .72).
- **E6.** Kept. Made explicit that it abstains until E2 or E4 report clocks.

## A1 · A companion's buzz start and the listener's own next buzz start, 3 to 30 s later

**Question.** When one tagged whale starts a feeding buzz, does the other tagged whale start a buzz of its own 3 to 30 s later more often than its own buzz history and current search state predict?

**Sound.** Partner buzz start: the first click of a C6 buzz in the partner tag's raw list with no partner buzz click in the 10 s before it, so the buzz is fresh and not a continuation.

**Caller.** The wearer of the partner tag, as assigned in the S429C list (not independently verified). The partner tag must list at least 20 buzzes inside J(0).

**Recipient.** The wearer of the other tag of a measured-clock pair. That tag must be buzz-qualified (C6): 140a, 140b, 241a, 241b or 215a.

**Behaviour.** Listener buzz start (first click of a C6 buzz). Y = 1 if any listener buzz starts in (t+3, t+30], otherwise 0. The span (t, t+3] is a dead zone against duplicate listings and the Norway delay drift of up to 2.5 s.

**Prediction time.** t = partner buzz start + m + w on the listener's clock (C3). The shared-click clock includes the travel time at the moments of the shared runs, so t approximates arrival at the listener if the range was similar.

**Horizon.** Primary (t+3, t+30]. Rival window (t+63, t+90], the same length.

**Unit.** Event = one fresh partner buzz start heard by one listener (one direction). Inference unit = recording date (one encounter). All pairs and both directions of a date are pooled.

**Expected direction.** One-sided upward: T(0) greater than the wrong-clock null.

**Strongest rival.** Shared prey patch or shared bottom phase: both whales buzz more in the same minutes without hearing each other. (1) The own-state expectation e uses the listener's own rate given time since its last buzz end in the current bout. (2) WRONG clocks keep both buzz sequences and break only their alignment. (3) Required contrast: the excess in (t+3, t+30] minus the excess in (t+63, t+90] must also give p < .05 against the same clocks; a minutes-scale shared state lifts both windows. (4) Already started: the listener must not be buzzing in [t-10, t]. Duplicate listings: 0-3 s dead zone and the C5 mask. Cannot exclude both whales reacting within seconds to the same prey school, a third whale or a vessel. Ranges unknown, audibility assumed. sw19_241 is a sonar exposure experiment.

**Who qualifies.** Directions whose listener is buzz-qualified and whose partner lists at least 20 buzzes inside J(0). At t: listener has at least 5 U clicks in [t-10, t) and at least 1 raw click in [t-2, t); no listener buzz click in [t-10, t]; [t-10, t+90] inside J(w); no listener bad time in [t-40, t+120]. Every eligible partner event counts, even when windows overlap. Expectation e: the listener's own integer-second moments m over its whole record meeting the same listener conditions (own record as coverage, own bad times), grouped by time since its last buzz end in the current bout (bout = since its last raw gap of at least 300 s, or record start): [0,30), [30,90), [90,300), 300 s or more or none. e = share of the group's moments with a listener buzz start in (m+3, m+30]; groups under 20 moments use the pooled share. e uses the listener only (including its record after t) and is identical at every clock, so it creates no true-versus-wrong difference.

**When to abstain.** A date qualifies with at least 20 eligible events at w = 0. Expected: sw18_140 and sw19_241 qualify; sw21_215 abstains (about 8 events). Fewer than 2 qualifying dates: no verdict. Drop an event whose listener has fewer than 100 eligible grid moments.

**Score.** Per event Y - e. D_date = mean over the date's eligible events. T = mean of D_date over qualifying dates. Report per date: events, share Y = 1, mean e.

**Comparison.** All 2,162 WRONG clocks. At every w recompute eligibility, coverage and Y; e stays fixed. p = common.p_upper(T over WRONG, T(0)). Near-minus-far contrast C = T_near - T_far on the same clocks.

**Grouping and split.** Recording date = encounter; two qualifying dates expected (sw18_140, sw19_241), so the leave-one-date-out check is each date alone with its own WRONG p. The 241 tags count as one encounter.

**Failure.** Failed: p > .05 and the +10-point plant passed (p < .05) in at least 80% of tries. Inconclusive: p > .05 with lower power, or fewer than 2 qualifying dates. Holds only under the thirty-test rule: Holm over the 30 tests at .05, each date alone p <= .05 and D_date > 0 on both dates, and the near-minus-far contrast p < .05. If p < .05 but any of these fails: a lead, not a pass (a failed contrast reads as shared minutes, not a response).

**Sensitivity.** Before scoring (C9): 40 pretend-true clocks, each Y = 0 flipped to 1 at probabilities .05, .10 and .20. Report the share with p < .05 (and p <= .0017). At least 80% at .10 is required to call a non-pass a failure. After scoring, no vote: 140 alone (241 is a sonar experiment); windows (3,15] and (3,60]; first partner buzz per listener 30-s block only; listener buzz starts within 3 s of a partner buzz start at w = 0 versus WRONG (duplicate-listing diagnostic).

**Seen before writing.** Read: AGENTS.md; thirty/common.py and test_common.py; next_click.py; click_clock.py header; SOURCES S429C and the #429 use row; LOG open tracks and rows on buzzes or S429C; next-click.md (full); buzz-ends.md and plan; openings of paired-descent, dive-windows, convergence, paired-opening, shared-foraging, heard-call, stillness, pair-range, descent-reinforcement; PR titles for S429C, buzz and dive; #360. Outcomes seen: every next-click score incl. the pooled pause test (27.9% vs 27.0%, p .18, buzzes counted as pauses on 140, 241, 215), the 2 March pace match, summaries of #775, #784, #792, #799, #801. Structure only on the 20 paired tags: click counts, spans, depth missing share, depth maxima, gap histograms, buzz counts under several join rules, bout counts, silences, joint coverage, shared-click minutes at the true offset, median eligible counts at 41 WRONG clocks. No outcome window evaluated at any clock; no eligibility counted at the true clock. Critic: re-checked S429C tag names and the share of gaps under 0.2 s (140a .47, 140b .45, 241a .59, 241b .26, 215a .32, 215b .03, 2014-2015 tags at most .002).

**Inputs and definitions.** Common rules C1-C11, shared by A1-A6. C1 Data: S429C (<D>/CUE) via experiments/thirty/common.clicks(D, tags) gives the raw list R (sorted unique times with listed depth). U = next_click.usual(R), dropping clicks next to a gap of 0.2 s or less. S06 only through common.sensors (A5 check, A6 for 091a). OMP_NUM_THREADS=1, one process, under 1 min and 2 GB. C2 Pairs: measured clocks only (common.PAIRS, second tag time + off = first tag's clock): 119a-119b, 061b-061c, 078a-078b, 078a-078c pre, 078b-078c pre, 078c post-078d, 090a-090b, 091a-091b (2011.47 s all day for click-click), 140a-140b, 241a-241b, 215a-215b. 078c pre = clicks at or before 16,316.25 s; post = at or after 16,376.25 s. No 078a or 078b with 078d. Detect events on each segment's own list and require every defining gap to lie inside that list. C3 Directions: partner P, listener L; work on L's clock; partner times become t + m + w, m = +off if L is the first tag, -off if second; w = 0 or a wrong clock. C4 Coverage: J(w) = [max(first L click, first P click + m + w), min(last L click, last P click + m + w)]; history and horizon of every event inside J(w). A gap inside J means no listed echolocation, not proven silence; 2014-2015 tags list no buzz clicks. C5 Shared listings: bad times = U clicks flagged by next_click.shared(U_x, U_y + o) in both orders at the true offset, mirrored to the other tag (as next_click.setup with exact=True), plus 6,432 s on 091a; fixed from the true clock; an event is dropped at every clock if a listener bad time lies in its exclusion span. C6 Buzzes and bouts: on R, runs of at least 3 consecutive gaps under 0.2 s; join runs separated by less than 0.5 s; keep clusters with at least 10 gaps under 0.2 s; start = first click, end = last click. Bout = maximal run of R with all gaps under 300 s. Buzz-qualified tag: at least 10 buzzes per bout-hour (140a 32.9, 140b 31.7, 241a 36.4, 241b 24.7, 215a 11.2; not 215b 5.9 or any 2014-2015 tag). C7 Null: the 2,162 common.WRONG values (A4 and A5: the 1,202 with |w| >= 600 s); recompute eligibility, coverage and outcome at every w; listener-only expectations stay fixed. C8 Score: D_date(w) = mean per-event score over the date's eligible events; T(w) = mean over dates that qualify at w = 0; a qualifying date without events at some w takes its mean D_date over the other null clocks; p = common.p_upper(T(null), T(0)). C9 Planted effect on null clocks only, before w = 0 is computed: 40 pretend-true clocks from the null list without replacement, numpy.random.default_rng(429); binary tests flip Y = 0 to 1 with probability pi using default_rng([429, k]) (A4 moves end(B), A6 adds delta); p against the null without that clock; commit the share with p < .05 per level. C10 Leave one date out: T(0) and p without each qualifying date, each D_date(0) with its own WRONG p, the number of dates with D_date(0) > 0. C11 Order: commit code, wrong-clock eligible counts and the plant table first, then run w = 0 once. Notation (a, b] means a < x <= b.

**Closest earlier work.** theories/failed/next-click.md prediction 3 (partner pause start predicting listener pause start within 15 s on usual() lists, buzzes counted as pauses; 8 dates, 27.9% vs 27.0%, p .18, seen). T-95 shared-foraging (Norway minute buzzes, failed), T-368 buzz-direction, T-127 search-time, T-246 buzz-ends (Norway S101B, insufficient coverage). First seconds-scale buzz-to-buzz test on S429C. 2018 pair new for buzz tests; 241 is the Norway 2019 S160W pair that #179 and #368 used through minute tables. A2 uses the same predictor events, so A1 and A2 are not independent.

**Eligible counts.** Median eligible events at 41 WRONG clocks, both directions: sw18_140 181, sw19_241 264, sw21_215 8 (abstains), 0 on all five 2014-2015 dates. C6 buzzes per tag: 140a 208, 140b 176, 241a 566, 241b 381 (median 1.6 s), 215a 73, 215b 25. Joint coverage: 140 7.39 h, 241 22.17 h, 215 8.39 h. Minutes with shared clicks at the true offset: 140 7, 241 138, 215 4.

## A2 · A companion's buzz start and a silent pause in the listener's regular clicking, 1 to 10 s later

**Question.** When one whale starts a feeding buzz, does the other stop its regular search clicking (a silent pause of at least 3 s that does not follow a buzz of its own) within 1 to 10 s more often than its own state predicts? This is the listening alternative to the contagion in A1.

**Sound.** Partner buzz start, as in A1 (fresh C6 buzz, no partner buzz click in the 10 s before).

**Caller.** The partner-tag wearer as listed, with at least 20 buzzes inside J(0).

**Recipient.** The other tag of a measured-clock pair, buzz-qualified (140a, 140b, 241a, 241b, 215a), so that the listener's own buzzes are listed and not mistaken for silence.

**Behaviour.** Listener silent pause: a raw gap g >= max(3 s, 3 x median of the 5 raw gaps before it). Its first click (the last click before the silence) must lie in (t+1, t+10] and must not be a buzz click (its own preceding gap is 0.2 s or more). Y = 1 if any such pause starts in the window.

**Prediction time.** t = partner buzz start + m + w on the listener's clock (C3).

**Horizon.** Primary (t+1, t+10]. Rival window (t+61, t+70].

**Unit.** Event = fresh partner buzz start x listener. Inference unit = recording date.

**Expected direction.** One-sided upward (listener pauses more than expected).

**Strongest rival.** Shared outside cause: both whales stop for the same reason (sonar on 241, a vessel, a prey school, a third whale), or the listener switches to its own approach. (1) Own-state expectation e by time since the listener's last buzz end and its current click pace. (2) WRONG clocks. (3) Required contrast: near-window excess minus the excess in (t+61, t+70] must give p < .05. (4) Already started: a pause starting from a buzz click is not counted, and a listener that buzzed or paused in the 10 s before t is ineligible. Duplicate stretches put the artefact before t; the C5 mask and the 1-s dead zone cover the rest. Cannot exclude a seconds-scale shared outside cue.

**Who qualifies.** All A1 listener conditions, plus: the listener's last 5 raw gaps before t all lie in [0.2, 2.0] s, and no listener raw gap of 3 s or more starts in [t-10, t). [t-10, t+80] inside J(w); no listener bad time in [t-40, t+110]. Expectation e: the listener's own integer-second moments meeting the same conditions, grouped by time since its last buzz end in the current bout ([0,30), [30,90), [90,300), 300 s or more or none) crossed with the median of its last 5 raw gaps (< 0.6 s, >= 0.6 s), 8 groups; e = share followed by a silent pause starting in (m+1, m+10]; groups under 20 moments use the pooled share.

**When to abstain.** A date qualifies with at least 20 events at w = 0. Expected: 140 and 241 qualify, 215 abstains. Fewer than 2 qualifying dates: no verdict.

**Score.** Per event Y - e. D_date = mean over the date's events. T = mean over qualifying dates. Report per date: n, share Y = 1, mean e.

**Comparison.** All 2,162 WRONG clocks, everything except e recomputed at each. p = common.p_upper. Near-minus-far contrast on the same clocks.

**Grouping and split.** Recording date. Two dates expected: pooled p plus each date alone with its own WRONG p (leave-one-date-out).

**Failure.** Failed: p > .05 and the +10-point plant reached at least 80%. Inconclusive: lower power, or fewer than 2 dates. Holds only under the thirty-test rule (Holm over 30 at .05, each date alone p <= .05 with D_date > 0) and with the near-minus-far contrast p < .05. Lead only if p < .05 but a date fails, the contrast fails (shared state), or 140 alone has p > .20 (would point to sonar periods on 241).

**Sensitivity.** Before scoring (C9): flip probabilities .05, .10 and .20; at least 80% at .10 is required. After scoring, no vote: 140 alone; pause thresholds 2 s and 5 s; window (1,5]; share of A2 hits that also have a listener buzz start in (t+3, t+30] (overlap with A1).

**Seen before writing.** As A1; structure checks common to the six A tests. Specific: wrong-clock eligible counts with the stricter regular-gap condition. No pause outcome computed at any clock.

**Inputs and definitions.** A-common C1-C11 (A1 inputs). Raw lists R for both tags; buzzes per C6.

**Closest earlier work.** next-click prediction 3: partner pause start predicted listener pause start within 15 s, failed (p .18), seen. On 140 and 241 both 'pauses' included buzzes, so A2's events are a pre-specified subset of that seen pooled test on 2 of its 8 dates (buzz starts as the predictor, true silences as the outcome); the subset result is not known. Also stillness.md and heard-call.md (movement after codas). A1 uses the same predictor events with the opposite hypothesis; A1 and A2 are not independent.

**Eligible counts.** Median eligible events at 41 WRONG clocks: sw18_140 179, sw19_241 242, sw21_215 8 (abstains), 0 on 2014-2015 dates. Raw silences of 3-60 s on buzz tags: 140a 261, 140b 200, 241a 1,228, 241b 1,413, 215a 322.

## A3 · Restarting together: a companion's return to regular clicking and the listener's own restart within 4 s

**Question.** When one whale resumes regular clicking after a pause of 3 to 60 s, does a companion that is itself in a pause resume within 4 s more often than the length of its own pause predicts?

**Sound.** Partner resumption: the first U click after a U gap of 3-60 s whose 5 preceding U gaps have a median in [0.25, 1.5] s (steady search before). U drops buzz clicks, so on buzz tags the gap contains any buzz and on 2014-2015 tags it may hide an unlisted buzz; the definition is the same on every tag.

**Caller.** The partner-tag wearer, on all 11 measured-clock pair segments, both directions.

**Recipient.** The listener tag of the same pair, itself in a U gap at t.

**Behaviour.** Listener resumes regular clicking: Y = 1 if its first U click after t lies in (t, t+4].

**Prediction time.** t = partner resumption click + m + w (C3).

**Horizon.** (t, t+4].

**Unit.** Event = partner resumption x listener in a pause. Every eligible partner resumption counts. Inference unit = recording date.

**Expected direction.** One-sided upward (more restarts than the own-pause hazard predicts).

**Strongest rival.** Shared interruption: both whales stop for the same reason and restart after similar intervals. Own pause-length hazard e(u) and WRONG clocks handle the listener's own timing. Required check: keep only events whose listener pause began at least 3 s before or after the partner's pause began (|l - s_p| >= 3 s, s_p = partner's last U click before its gap, mapped); this subset must give p < .10. Already started: the listener has been silent for at least 3 s at t. Duplicate listings: C5 mask; if more than 5% of Y = 1 events at w = 0 have the listener's restart click within 10 ms of a mapped partner click, report contamination and no pass. 241's 2.5-s delay drift blurs a 4-s window, so 241 is also reported separately.

**Who qualifies.** l = listener's last U click before t, u = t - l. Require u in [3, 30] s; the 5 U gaps before l with median in [0.25, 1.5] s; [l-5, t+4] inside J(w); no listener bad time in [l-35, t+34]. Expectation e(u) from the listener's own U gaps of at least 3 s that follow steady clicking (5-gap median in [0.25, 1.5]) over its whole segment, dropping gaps touching its bad times: e = #{u < g <= u+4} / #{g > u} at the event's exact u. Drop the event if the denominator is under 5.

**When to abstain.** A date qualifies with at least 10 events at w = 0. At least 5 qualifying dates needed, otherwise no verdict.

**Score.** Per event Y - e(u). D_date = mean over the date's events. T = mean over qualifying dates.

**Comparison.** All 2,162 WRONG clocks, eligibility and Y recomputed. p = common.p_upper. The onset-separated subset gets its own T and null on the same clocks.

**Grouping and split.** Recording date; up to 8 (078 counts as one date). Report dates with D_date > 0, a leave-one-date-out p for each date, and each date's own WRONG p.

**Failure.** Failed: p > .05 and the +10-point plant reached at least 80%. Inconclusive: lower power, or fewer than 5 dates. Holds only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, positive on more than half the dates), with the onset-separated subset p < .10 and contamination at most 5%. Otherwise a lead at best.

**Sensitivity.** Before scoring (C9): flip probabilities .05, .10 and .20; at least 80% at .10 required. After scoring, no vote: without 241; 2014-2015 dates apart from 140, 241, 215; windows (0,2] and (0,8]; first partner resumption per listener pause only.

**Seen before writing.** As A1. Specific: wrong-clock eligible counts with u in [3, 30], before the e-denominator rule. No restart outcome computed.

**Inputs and definitions.** A-common C1-C11 (A1 inputs). U lists of both tags.

**Closest earlier work.** next-click timing (listener's next gap during steady clicking, pauses left out, failed) and pause test (failed). #496 (return to regular search clicks did not predict a larger turn by the other whale, movement outcome). #312 (TeaOwl, Norway S101B/S299R: regular click returns after a buzz end on two tag pairs, forecast from the other whale's peak rate, failed). No prior test of paired restarts on S429C.

**Eligible counts.** Median eligible events at 41 WRONG clocks: sw14_119 14, sw15_061 21, sw15_078 53, sw15_090 34, sw15_091 32, sw18_140 29, sw19_241 269, sw21_215 15. Partner resumptions per tag: 84 (078b) to 1,276 (241b). Joint coverage per pair: 2.15 to 22.17 h.

## A4 · Relay at depth: a companion's first echolocation clicks of a dive and the end of the listener's foraging bout within 5 min

**Question.** When one whale starts echolocating at the start of a new dive, does a companion that has been foraging for at least 5 min end its own foraging bout (its last echolocation click before a long silence) within 10-300 s more often than its own bout age predicts? This tests staggered foraging, one whale taking over as the other leaves.

**Sound.** Partner bout start: the first usual click (next_click.usual) after a partner usual-click gap of at least 480 s inside its segment, followed by at least 10 usual clicks within 60 s. Bouts as in D3.

**Caller.** The partner tag's wearer, as listed in S429C (not independently verified).

**Recipient.** The other tag of a measured-clock pair segment (A-common C2), while inside a D3 foraging bout at depth.

**Behaviour.** End of the listener's current foraging bout B: its last usual click before a silence of at least 480 s (D3). Y = 1 if end(B) lies in (T+10, T+300].

**Prediction time.** T = partner bout-start click + m + w on the listener's click clock (C3). Confirming the start needs the next 10 partner clicks (at most 60 s later), partner information only. Listener conditions use listener clicks up to T; two look-ahead rules (observed end of B, end(B) > T+10) apply identically at every clock.

**Horizon.** (T+10, T+300].

**Unit.** Event = partner bout start x foraging listener. Inference unit = recording date; all pairs and both directions of a date pooled.

**Expected direction.** One-sided upward: mean (Y - e) higher at the true clock than at wrong clocks.

**Strongest rival.** Phase-locked dive cycles: two whales with similar, offset cycles put the partner's bout start near the listener's usual bout end without any response to the clicks. The listener's own bout-age baseline removes its own schedule; wrong clocks of 10-20 min break coincidences of independent cycles. Required decoy check against stable phase locking: decoy anchor T' = partner's previous bout end + the partner's median end-to-start gap over its other bouts + m + w, scored with the same listener rules; mean over events of (true x - decoy x) must be > 0. Already started: listener has at least 3 usual clicks in [T-20, T] with median listed depth >= 200 m and is not climbing (median depth in [T-20, T] minus in [T-80, T-60] >= -30 m). Cannot separate the first clicks from the partner's descent or departure (no S06 on 140, 215, 078d) or exclude a shared external trigger. 241 (S160W sonar experiment, a shared stimulus that can drive starts and stops) is left out of the primary score.

**Who qualifies.** Segments of A-common C2 on 7 dates: 119, 061, 078 (a-b all day; a-c and b-c with 078c <= 16,316.25 s; c-d with 078c >= 16,376.25 s), 090, 091, 140, 215. Bouts (D3): maximal runs of usual clicks with gaps < 480 s; foraging bout = duration >= 600 s and median listed depth >= 200 m; start/end observed if a gap of at least 480 s inside the segment precedes/follows. Partner event: observed start of a partner bout with at least 10 usual clicks in the next 60 s and no partner bad time (C5) within 60 s. Listener at T: inside a foraging bout B with observed start and end; a = T - start(B) >= 300 s; end(B) > T+10; the already-started rules above; [T-80, T+330] inside J(w); no listener bad time within 60 s of T or of end(B). Baseline e = #{a+10 < L <= a+300} / #{L > a+10} over the listener's other foraging bouts with observed start and end in the same segment (L = bout duration, current bout excluded); denominator >= 3.

**When to abstain.** Drop an event if the baseline denominator is under 3 or any rule fails. A date qualifies with at least 3 events at w = 0. No verdict with fewer than 5 qualifying dates or fewer than 25 events.

**Score.** x = Y - e per event; D_date = mean x; T = mean over qualifying dates.

**Comparison.** The 1,202 WRONG clocks with |w| >= 600 s (smaller shifts keep part of a 5-min response). Eligibility, coverage, Y and the listener-only e recomputed per event. p = common.p_upper. The decoy check uses the same clocks.

**Grouping and split.** Recording date, 7 in the primary. Leave-one-date-out p for each date, each date's own WRONG p, dates with D_date > 0. 241 reported alone. Linked units by S19A Name ({119+091} TBB, {078+090} FORK) as a no-vote check.

**Failure.** Fails if p > .05 and the plant at f = .25 reached p < .05 in at least 80% of pretend clocks. Holds only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, positive on more than half the dates) and with a positive decoy check; a pass with a non-positive decoy check reads as phase-locked cycles, not a response to the clicks. Otherwise not shown.

**Sensitivity.** Before scoring (C9): 40 pretend-true clocks from the 1,202, default_rng(429); for each eligible event with end(B) - T > 300, with probability f in {.10, .25, .50} set end(B) = T + U(15, 290) s; baselines unchanged. Report power at .05 and .0017 and the false-alarm share at f = 0; commit. After scoring, no vote: 241 alone; horizons 120 s and 600 s; silence rule 300 s; decoy check per date.

**Seen before writing.** Critic only, structure: per tag the observed partner foraging-bout starts and listener foraging bouts with observed start and end (480-s rule), and median eligible counts at up to 41 wrong clocks of at least 600 s, with a rough rule (no 078c split, no depth or climbing rules). No listener bout end was related to any partner event at any clock; no true-clock eligibility counted. Read D3 and the A drafts' structure checks.

**Inputs and definitions.** A-common C1-C11 (A1 inputs) plus D3's bout rules. <D>/CUE/clicks.npz (S429C). Proposed: OMP_NUM_THREADS=1 python -I experiments/thirty/a_tests.py <D> A4 --calibrate, then --score.

**Closest earlier work.** Replaces draft A4 (partner 30-s silence -> listener 30-s silence within 5 min), which duplicated D3. D3 here: end -> end on the same bouts. A5 here: the same partner bout starts with a silent listener. D6 here: relay at the surface on S06. #373 (dive rhythm against rotated days, Norway, inconclusive). T-180 (Gulf early stops, retired). #799, #801 (long gaps on S429C). No test used one whale's start of echolocation to predict another's end of foraging.

**Eligible counts.** Observed partner foraging-bout starts / listener foraging bouts with observed start and end, by direction: 119a->b 8/3, 119b->a 4/7; 061b->c 6/4, 061c->b 5/5; 078 before the skip split a->b 7/1, b->a 2/6, a->c 7/6, c->a 7/6, b->c 2/6, c->b 7/1, c->d 7/23, d->c 24/6; 090a->b 6/5, b->a 5/5; 091a->b 8/5, b->a 6/7; 140a->b 8/7, b->a 8/7; 215a->b 9/6, b->a 7/8; 241a->b 23/18, b->a 18/22. Median eligible events at the wrong clocks (rough rule) by date: 119 4, 061 4.5, 078 up to 19.5 before the split, 090 5.5, 091 6.5, 140 7.5, 215 6; 241 27.5 (descriptive only).

## A5 · Starting together: a companion's first clicks of a dive and a silent listener's own first click within 5 min

**Question.** When a whale starts clicking after at least 5 min of silence (the start of echolocation in a new dive), does a companion that has been silent for at least 2 min start clicking within 5 min more often than the length of its own silence predicts?

**Sound.** Partner bout start: the first raw click after a partner raw gap of 300 s or more. The first click of the file does not count.

**Caller.** The partner-tag wearer, all 11 measured-clock pair segments, both directions.

**Recipient.** The listener tag while silent (no raw click for at least 120 s).

**Behaviour.** The listener starts clicking: Y = 1 if its next raw click after t lies in (t, t+300].

**Prediction time.** t = partner first click + m + w; known at the click from the partner's preceding silence.

**Horizon.** (t, t+300].

**Unit.** Event = partner bout start x silent listener. Inference unit = recording date.

**Expected direction.** One-sided upward.

**Strongest rival.** Joint surfacing and fluke-up: whales that rest together dive together, cued by sight, touch or the dive itself, not by the first clicks. Own elapsed-silence hazard e and WRONG clocks of at least 10 min address part of this. Required check on 2014-2015 dates where the listener has S06 (all except 078d): drop events whose listener S06 depth at t is deeper than 20 m, read at index round(10 x common.sensor_time(tag, t)) of common.sensors(D, tag)['p'] (078c only before 16,316 s); such a listener was already diving. The rest must give p < .10. Descriptive: the partner's S06 descent start (first sample deeper than 20 m after at least 60 s shallower than 10 m) relative to its first click. A click-file test cannot separate the first click from the partner's descent, so a pass shows coupled dive starts, not a response to sound.

**Who qualifies.** l = listener's last raw click before t. Require t - l >= 120 s; [l, t+300] inside J(w); no listener bad time in [l-30, t+330]. Expectation e(u), u = t - l: e = #{u < g <= u+300} / #{g > u} over the listener's own raw gaps of 120 s or more across its segment. Drop the event if the denominator is under 3.

**When to abstain.** A date qualifies with at least 2 events at w = 0. At least 5 qualifying dates and 15 events in total, otherwise no verdict (a likely outcome, about 31 events expected).

**Score.** Per event Y - e(u). D_date = mean over the date's events. T = mean over qualifying dates.

**Comparison.** The 1,202 WRONG clocks with |w| >= 600 s, eligibility and Y recomputed. p = common.p_upper. The S06 subset uses the same clocks.

**Grouping and split.** Recording date, up to 8. Dates with D > 0, leave-one-date-out p for each, and every event (date, direction, u, Y, e).

**Failure.** Failed: p > .05 and the +25-point plant reached at least 80%. Inconclusive: lower power or below the minimum counts. Holds only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, positive on more than half the dates) and with the not-already-diving subset p < .10; otherwise a lead at best.

**Sensitivity.** Before scoring (C9): flip probabilities .10, .25 and .40; at least 80% at .25 required. After scoring, no vote: horizon 600 s; listener silent at least 300 s; without 241.

**Seen before writing.** As A1. Specific: bout starts per tag (2 to 28) and eligible counts at 41 WRONG clocks of at least 600 s with listener silence of 300 s and 120 s. No outcome computed. next-click.md reports 47 partner starts during a 5-min listener silence across all 13 pairs (seen, not analysed there).

**Inputs and definitions.** A-common C1-C11 (A1 inputs). Raw lists R. S06 depth via common.sensors and common.sensor_time for the check only.

**Closest earlier work.** next-click.md 'not about starting a dive' (47 cases, not analysed). T01 dive-intention tests with codas as predictor (#75, #128, #155, paired-descent, dive-windows). #373 dive rhythm. A4 here uses the same partner bout starts with a foraging listener (relay); the listener states are disjoint.

**Eligible counts.** Median eligible events at 41 WRONG clocks of at least 600 s (listener silent at least 120 s): sw14_119 5, sw15_061 1, sw15_078 7, sw15_090 0, sw15_091 2, sw18_140 2, sw19_241 8, sw21_215 6; about 31 in total. Inner bout starts per tag: 2 (078b, 078c pre) to 28 (241a).

## A6 · Moving toward a companion's depth after it interrupts its search clicking

**Question.** When one whale interrupts its regular clicking at depth (usually a buzz, or an unlisted buzz on 2014-2015 tags), does a companion move vertically toward that whale's depth over the next 60 s faster than over the previous 60 s?

**Sound.** Partner interruption: the last U click s_p before a U gap of at least 3 s, with the 5 preceding U gaps at a median in [0.25, 1.5] s. Partner depth d_p = depth listed with that click, at least 100 m. For 091a, d_p comes from S06 p at index round(10 x common.sensor_time('sw15_091a', s_p)), because its listed depths after 6,432 s are read 11.23 s late.

**Caller.** The partner-tag wearer, all 11 measured-clock pair segments, both directions.

**Recipient.** The listener tag, clicking steadily and 50-300 m above or below d_p.

**Behaviour.** Vertical approach to d_p. s = sign(d_p - d_L(t)), v = s x (d_L(t+60) - d_L(t)), v0 = s x (d_L(t) - d_L(t-60)). Event score Y = clip(v - v0, -100, 100) m per min. d_L(x) = depth listed with the listener raw click nearest x if within 2 s, else missing; for 091a as listener, S06 p at round(10 x sensor_time(x)).

**Prediction time.** t = s_p + 3 s + m + w: the moment the interruption has lasted 3 s.

**Horizon.** (t, t+60]; prior window (t-60, t].

**Unit.** Event = partner interruption x listener. Inference unit = recording date.

**Expected direction.** One-sided upward (the approach speeds up after the event).

**Strongest rival.** Both whales head for the same prey layer within a shared dive, or the listener moves to a layer the partner reached first. Subtracting v0 removes a steady approach and checks that the response had not already started. WRONG clocks keep both depth profiles. Required contrast: pseudo-events from partner U clicks during steady clicking at least 30 s from any partner U gap of 3 s or more, one per 30-s block of the partner clock (the click nearest each multiple of 30 s), scored identically; T - T_pseudo must give p < .05 on the same clocks, so the interruption must add information beyond the partner's depth. Overshoot near the target biases v - v0 downward (conservative).

**Who qualifies.** d_L defined at t-60, t and t+60; 50 m <= |d_L(t) - d_p| <= 300 m; the listener has at least 5 U clicks in [t-10, t); [t-60, t+60] inside J(w); no listener bad time in [t-90, t+90]. Every eligible interruption counts. No expectation term (v0 is the own-state term).

**When to abstain.** A date qualifies with at least 30 events at w = 0. At least 5 qualifying dates, otherwise no verdict.

**Score.** Per event Y in m per min. D_date = mean over the date's events. T = mean over qualifying dates. Also report mean v0 per date at the true clock against WRONG (descriptive check of an approach under way).

**Comparison.** All 2,162 WRONG clocks, eligibility, d_p, the distance filter and Y recomputed. p = common.p_upper. Pseudo-event contrast on the same clocks.

**Grouping and split.** Recording date, up to 8. Dates with D > 0, leave-one-date-out p for each, each date's own WRONG p.

**Failure.** Failed: p > .05 and a planted +6 m per min passed in at least 80% of tries. Inconclusive: lower power, or fewer than 5 dates. Holds only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, positive on more than half the dates) and with the pseudo-event contrast p < .05 (otherwise a shared layer, not the interruption).

**Sensitivity.** Before scoring (C9): add delta = 3, 6 and 12 m per min to every eligible Y at 40 pretend-true clocks; at least 80% at 6 required. After scoring, no vote: horizons 30 s and 120 s; distance band 50-150 m; without 241; buzz dates apart from 2014-2015; and the design of the withdrawn draft D4 on the buzz dates: partner events = listed buzzes (at least 10 consecutive gaps under 0.2 s, first onset in 30 s, median buzz depth >= 200 m) on 140a, 140b, 241a, 241b and 215a, listener depth = median listed depth of its clicks in [x-10, x] (at least 3 clicks), score sign(g) x [(z_L(t+60) - z_L(t)) - (z_L(t) - z_L(t-60))].

**Seen before writing.** As A1. Specific: depth missing share (0 on all 20 tags), maximum depths 676 to 1,485 m, share of clicks deeper than 200 m (0.90 to 1.00); wrong-clock eligible counts with depth available within 2 s at t-60, t, t+60, before the distance and d_p filters. No depth outcome computed. The withdrawn D4 draft reported buzz shares per foraging bout and partner buzz onsets inside coverage (structure only).

**Inputs and definitions.** A-common C1-C11 (A1 inputs). Raw lists R with listed depths, U lists. S06 depth via common.sensors and common.sensor_time for 091a only.

**Closest earlier work.** T-49 convergence (closure after coda openings, inconclusive). Norway buzz-to-depth tests #481, #629, #617, #1010, #326 and buzz-depth (#100), all other sources, failed or inconclusive. #784 (projection misses with S429C, failed). #792 (nearest-depth pace). Draft D4 asked the same question on the buzz dates only and was folded in here as a no-vote sensitivity.

**Eligible counts.** Median eligible events at 41 WRONG clocks, before the 50-300 m and d_p >= 100 m filters: sw14_119 173, sw15_061 135, sw15_078 419, sw15_090 246, sw15_091 206, sw18_140 312, sw19_241 757, sw21_215 169. Buzz-date sensitivity (from draft D4): partner buzz onsets (first in 30 s, at 200 m or deeper) inside listener coverage 140b->a 160, 140a->b 154, 241b->a 244, 241a->b 376, 215a->b 30.

## B1 · Heard coda during steady echolocation: less clicking in the next 8 s

**Question.** When another whale's coda reaches the tag while the wearer is clicking steadily, does the wearer produce fewer usual clicks in the next 8 s (stop, slow down or an unlisted buzz) than at matched clicking moments on the same tag with the same pace, pace trend, depth and vertical direction?

**Sound.** A coda that S19A credits to a non-wearer (Focal 0, voice 'other', at least 3 clicks) arriving while the wearer clicks steadily. Cue time s = the coda's first click on the wearer's tag (common.codas start, click-file clock). Contrast: the same tag's clicking moments without any marked coda.

**Caller.** Any unidentified non-wearer whose coda is marked on the tag. Identity, distance and direction unknown. No travel time needed; we cannot show the wearer attended to it.

**Recipient.** The tag wearer, through its own S429C clicks on the same tag (no cross-tag clock).

**Behaviour.** Echolocation output: N = usual clicks u in (s, s+8] against the number expected from the wearer's prior pace, 8/m. A stop, slowing and an unlisted buzz all lower N; buzz clicks are absent from the click file on every usable tag, so this test cannot separate them.

**Prediction time.** s. Eligibility and matching use only clicks before s, codas marked up to s, and S06 up to s.

**Horizon.** 8 s after s.

**Unit.** One heard coda with its set of matched clicking moments. Inference over dates (one date = one encounter), equal weight.

**Expected direction.** Less clicking: S1 < 0.

**Strongest rival.** (1) Stage of the click run: matched on prior median gap m (+-25%), pace trend r3 (+-0.2), depth (+-max(20 m, 20%)) and vertical class. (2) Masking or annotation: wearer clicks could go unlisted while a loud nearby coda plays. Coda clicks are not in the file (7 of 13,334 within 2 ms). REQUIRED post-coda check: the same score using only clicks in (e, s+8], expected count scaled to that length (e = coda end), must also give S1 < 0 with p < .10; if the drop is confined to the coda itself it is read as masking, not a response. (3) Comparison asymmetry: matched moments have no marked coda in [t-8, t+8]; cues may be followed by more codas, including the wearer's own (no-vote split). Matched moments are unmarked, not silent; unmarked codas there bias toward zero.

**Who qualifies.** COMMON C1-C10 (B1 inputs). Cue = onset s of a heard coda on a C2 tag meeting: (a) at least 4 u clicks in [s-6, s), every gap < 2 s, s minus the last click < 2 s, m = median of those gaps in [0.25, 2.0] s, r3 = median of the last 3 gaps / m; (b) no other marked coda (any voice or length) overlapping [s-3, s]; (c) S06 finite over [s-10, s+8]; (d) s+8 <= last u click; (e) not within 30 s of a shared click or skip (C4), not in a hole dive; (f) in time order, at least 10 s after the previous kept cue. Matched moments: whole seconds t on the same tag with |t-s| >= 10 s meeting (a) with m_t within +-25% of m and |r3_t - r3| <= 0.2, depth within +-max(20 m, 20% of cue depth), same vertical class (v10 > 0.3, < -0.3, otherwise level), no marked coda overlapping [t-8, t+8], and (c)-(e). Assignment in 8 rounds: each cue in time order takes the nearest unused qualifying t (ties to the earlier), >= 8 s from every used moment and >= 16 s from every cue. Keep cues with >= 2 matched moments.

**When to abstain.** Abstain (counts only) if fewer than 8 cues keep >= 2 matched moments or they span fewer than 5 dates. With planted power < 50% at the reference plant, a non-significant result is 'inconclusive, underpowered'.

**Score.** R = ln((N + 0.5) / (8/m + 0.5)). D = R_cue - mean(R_matched). S1 = mean over dates of (mean over the date's tags of mean D over the tag's cues). Predicted S1 < 0.

**Comparison.** Within-set label permutation: in each set a uniformly random member is relabelled as the cue; S1 recomputed over 9,999 draws, default_rng(429). p = (1 + #(S1_null <= S1_obs)) / 10,000. Keeps tag, date, depth, vertical direction, prior pace and trend.

**Grouping and split.** Tag mean -> date mean -> equal-weight mean over dates. Permutations stay inside sets. Leave-one-date-out (15_091 holds 4 of 10 cues). Per-date D, per-cue N, 8/m, matched values and depth as counterexamples.

**Failure.** Retired if S1 >= 0 or p > .05 while planted power >= 50%. Inconclusive if power < 50%. Holds only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, negative on more than half the dates) and with the post-coda check passing. A pass is an exploratory 'found' on reused dates: less listed echolocation after heard codas than at matched clicking moments; it does not separate a stop from an unlisted buzz and does not show causation.

**Sensitivity.** Before the real score, no real-cue outcome printed. Pseudo-cues: in each set drop the real cue and draw one matched moment as pseudo-cue; the others are its comparisons. Plants: (a) stop, deleting u clicks in (t, t+4] at f in {0, 0.25, 0.5, 1}; (b) slowing, deleting every second click in (t, t+8] at f = 0.5. 200 replicates x 999 permutations; share with p < .05. Reference plant (a) at f = 0.5; f = 0 gives the false-alarm rate. Already-started: SMD (cue minus matched) of r3 and of the prior count ratio n[s-6, s)/(6/m); |SMD| > 0.5 flags a change already under way and must be stated.

**Seen before writing.** Structure only; no click after any cue, moment or onset read. (1) S19A columns and counts per tag by voice (22 tags; 133b uncredited; 114a one coda); heard types; REC excerpts (232, median span 27 s, 161 min). (2) S429C clicks and spans per tag; share of gaps < 0.2 s (only the 'sw16_134a' list, 77%). (3) Coda onsets against click coverage: most before the first click or in gaps over 600 s. (4) Coda clicks coinciding with listed clicks: wearer 1/8,108, other 7/13,334. (5) Click-file depth against S06: 134a misses by a median 306 m at every lag; 115b constant 8 m offset; 091a 11 s off; others best within 1 s; hole dives 119b x2, 078c x1. (6) Click-run starts by vertical phase. (7) S06 state at coda onsets; dives with codas in the 120 s before leaving 10 m 16 of 219; before 40 m 5 of 145. (8) Eligibility and matched-moment availability for B1-B6. Critic: confirmed S19A voice counts per tag and that only sw16_134ad, not sw16_134a, has the Dominica-style click list (gaps < 0.2 s .001, depth max 722 m).

**Inputs and definitions.** <D> (outside repo): S19A/retag.csv; CUE/clall.txt (S429C, SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2) via CUE/clicks.npz; S06/sw*prh*.mat v2 (S06.sha256). Code: thirty/common.py (codas, clicks, sensors, PAIRS, SKIP_078C, SKIPS, near_skip, sensor_time, p_upper), next_click.py (usual, shared, beside). OMP_NUM_THREADS=1, one process. COMMON for B1-B6. C1: codas from common.codas (click-file clock; 091a after 6,432 s shifted +11.23 s). C2: the 21 S19A tags with S429C clicks, excluding sw16_134a (its S429C list does not match its S06) and sw16_133b (no clicks): 13 dates 14_106, 14_114, 14_119, 15_061, 15_078, 15_085, 15_090, 15_091, 15_097, 15_100, 16_103, 16_115, 16_133. C3: u = next_click.usual(clicks) minus any click within 5 ms of a marked coda click (start + cumulative ICIs, any voice). C4: shared clicks from next_click.shared(tag, partner + offset) with PAIRS (sign by order); 078c against 078a/b only for clicks <= SKIP_078C and against 078d only after; 078a/b against 078d not checked; drop anything within 30 s (next_click.beside) of a shared click or a skip (common.near_skip). C5: codas need >= 3 clicks; heard = voice 'other'; own = 'wearer', excluding the 136 wearer credits within 0.5 s of a wearer credit on the paired tag (PAIRS clock); end = start + sum of listed gaps; 'marked coda overlapping [a, b]' uses every coda of any voice and length. C6: S06 depth p and v10 = (p(t) - p(t-10 s))/10 (positive downward) at floor(10 x sensor_time(tag, t)); finite values; dive = maximal run deeper than 10 m; hole dive = max >= 300 m with no u click (excluded). C7: t + horizon <= last u click. C8: tag -> date -> equal-weight dates, leave-one-date-out. C9: verdicts by the thirty-test rule; fail = p > .05 with power >= 50%; otherwise inconclusive. C10: planted runs first, never printing a real score.

**Closest earlier work.** next-click (T-429, failed): cross-tag click timing, 'not about codas' (only 40 to 50 usable codas while the listener clicked). heard-call and stillness (T-429): movement around heard codas, restless before the call. regular-time (T-216), positive-control (T-89). Same-tag echolocation after a heard coda not tested. Draft C3's masking gate is carried here as the required post-coda check.

**Eligible counts.** Heard cues meeting the cue rules: 14 on 7 dates (14_106 1, 15_061 3, 15_090 1, 15_091 5, 15_097 1, 16_115 2, 16_133 1). With >= 2 matched moments: 10 on 7 dates (14_106 1, 15_061 1, 15_090 1, 15_091 4, 15_097 1, 16_115 1, 16_133 1). Own codas meeting the same rules: 3, all on 14_106 (no own-coda contrast possible).

## B2 · Heard coda in the silent descent: echolocation starts later

**Question.** When a whale descending silently, before its first echolocation click of the dive, hears another whale's coda, is it less likely to start echolocating within 30 s than at matched silent-descent moments of its other dives at the same depth, descent speed and time since leaving the surface?

**Sound.** A fresh heard coda (voice 'other', >= 3 clicks, no marked coda of any voice in the 5 s before) during the silent part of a descent. Cue time s = its first click on the tag.

**Caller.** Unidentified non-wearer whose coda is marked on the tag. Distance unknown; no travel time needed.

**Recipient.** The tag wearer; outcome from its own S429C clicks.

**Behaviour.** Echolocation onset: Y = 1 if the wearer's first usual click after s falls in (s, s+30].

**Prediction time.** s. Eligibility and matching use only S06 up to s, the absence of clicks up to s, and codas marked up to s. Comparison moments must also have no marked coda in the 30 s after them.

**Horizon.** 30 s after s.

**Unit.** One heard coda in silent descent with its matched moments from other dives of the same tag. Inference by dates.

**Expected direction.** Delay: S2 < 0 (fewer onsets within 30 s after a heard coda).

**Strongest rival.** Shared situation: descents with coda exchanges may be social or group descents in which every whale starts echolocating later, whatever it hears. Matching on depth, descent speed and time since dive start removes the stage of the dive, not the kind of dive. A within-coda-dive comparison is impossible (0 matched quiet moments found). B3 carries this rival. Unmarked codas at matched moments dilute toward 0 (they are unmarked, not silent). S2 > 0 with upper-tail p < .05 is reported as opposite-direction with no vote; B4 is the planned test of that pattern.

**Who qualifies.** COMMON C1-C10 (B1 inputs). Cue: onset s of a heard coda with depth >= 20 m and v10 > 0.3 m/s; no u click between the start of the current dive and s, and none in [s-60, s); no other marked coda overlapping [s-5, s]; S06 finite over [s-15, s+30]; s+30 <= last u click; C4 and hole exclusions; in time order >= 30 s apart. Matched moments: whole seconds t on the same tag in a different dive, |t-s| >= 120 s, silent since that dive's start and >= 60 s since the last click, v10(t) > 0.3 and within +-0.4 m/s of v10(s), depth within +-max(15 m, 15%), time since dive start within +-120 s, no marked coda of any voice overlapping [t-30, t+30], S06 finite, t+30 <= last click, C4/hole exclusions. Assignment joint with B3's own-coda cues, 8 rounds over all cues of both voices in time order: nearest |t-s| first (ties to the earlier), >= 10 s from any used moment and >= 30 s from any cue, at most 2 moments per other dive per set. Keep sets with >= 2 moments from >= 2 different dives.

**When to abstain.** Abstain if fewer than 20 heard cues keep valid sets or they span fewer than 6 dates. If planted power < 50%, a non-significant result is inconclusive.

**Score.** D = Y_cue - mean(Y_matched). S2 = mean over dates of the tag-mean of the cue-mean D. Predicted S2 < 0.

**Comparison.** Within-set permutation of the cue label, 9,999 draws, default_rng(430). One-sided p = (1 + #(S2_null <= S2_obs)) / 10,000. Keeps tag, date, dive stage, depth and speed.

**Grouping and split.** Tag -> date -> equal-weight dates. Leave-one-date-out for every contributing date (15_090 holds 11 of 34 cues). Per-date D and each cue's latency beside its matched latencies.

**Failure.** Retired if S2 >= 0 or p > .05 with planted power >= 50%. Inconclusive if power < 50%. Holds only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, negative on more than half the dates). A pass shows later echolocation than at the same stage of other descents; not evidence of hearing unless B3 also passes, because a social descent would do the same.

**Sensitivity.** Before scoring: in each set drop the real cue, draw one matched moment as pseudo-cue, rest as comparisons; plant a delay by deleting u clicks in (t, t+30] at f in {0, 0.25, 0.5, 1}, recompute every member's Y. 200 replicates x 999 permutations; reference f = 0.5; false alarms at f = 0. Already-started: SMD (cue minus matched) of v10, dv (mean vertical speed over [s-5, s) minus [s-15, s-10)), mean pitch over [s-5, s), log RMS of successive differences of S06 A over [s-10, s); |SMD| > 0.5 flags a pre-existing difference, and a no-vote rerun also matches dv within +-0.2 m/s.

**Seen before writing.** As B1: structure, clocks, coverage, eligibility counts. Specific: heard codas in silent descent per date and how many have matched moments in >= 2 other dives. No click after any s or t read.

**Inputs and definitions.** As B1 (COMMON C1-C10). S06 pitch and A for the already-started check.

**Closest earlier work.** heard-call (movement 0-8 s, raised before the call), stillness (rotation 2-4 s), T01 dive-intention and paired-descent (departure after calls), buzz-ends (T-246), search-time (T-127). Draft C3 (later onset when codas are heard around departure) was dropped as a duplicate of this test.

**Eligible counts.** Heard cues meeting the rules: 53 on 11 dates (14_106 1, 14_114 1, 15_061 13, 15_085 1, 15_090 11, 15_091 9, 15_097 2, 15_100 4, 16_103 5, 16_115 4, 16_133 2). With >= 2 matched moments from >= 2 other dives: 34 on 9 dates (14_114 1, 15_061 3, 15_085 1, 15_090 11, 15_091 7, 15_097 2, 15_100 3, 16_103 5, 16_133 1); 6 dates have >= 2.

## B3 · Hearing or calling: is the echolocation delay larger after a heard coda than after the wearer's own coda?

**Question.** At the same stage of the silent descent, is the drop in echolocation onset within 30 s, relative to matched moments, larger after another whale's coda than after the wearer's own coda?

**Sound.** Contrast between a fresh heard coda (voice 'other') and a fresh own coda (voice 'wearer', not double-credited), both in silent descent before echolocation. Time s = the coda's first click.

**Caller.** Heard cues: an unidentified non-wearer. Own cues: the wearer, as credited by S19A; the 136 wearer credits within 0.5 s of a wearer credit on the paired tag are excluded.

**Recipient.** The tag wearer.

**Behaviour.** Echolocation onset within 30 s (Y as in B2), each cue against its own matched moments.

**Prediction time.** s

**Horizon.** 30 s

**Unit.** One coda cue (heard or own) with its matched set (B2 joint assignment). Inference over dates that have both kinds.

**Expected direction.** S3 > 0: the heard-coda deficit is more negative than the own-coda deficit.

**Strongest rival.** Production rather than perception: being in a coda bout may delay echolocation whoever calls, giving S3 about 0; S3 < 0 would mean calling delays it more. Mis-credited voices blur toward 0. Heard cues may answer the wearer's earlier coda; the fresh 5-s rule removes only overlapping ones. Cannot separate hearing from a specific social role of the caller.

**Who qualifies.** COMMON C1-C10. Heard cues exactly as B2. Own cues: same rules applied to own codas (depth >= 20 m, v10 > 0.3, silent since dive start and >= 60 s since the last click, no other marked coda overlapping [s-5, s], >= 30 s apart within the voice, C4/hole/coverage, not double-credited). Matched moments from the joint B2 assignment. Keep cues with >= 2 moments from >= 2 other dives.

**When to abstain.** Abstain if fewer than 5 dates have >= 1 valid cue of each voice, or either voice has fewer than 15 valid cues. If planted power < 50%, a non-significant result is inconclusive.

**Score.** D = Y_cue - mean(Y_matched). On every date with >= 1 valid cue of each voice: mean D over own cues minus mean D over heard cues, pooling the date's tags. S3 = mean of that difference over those dates. Predicted S3 > 0.

**Comparison.** Permute voice labels among the valid cues within each tag (counts per tag kept), recompute S3; 9,999 draws, default_rng(431). p = (1 + #(S3_null >= S3_obs)) / 10,000.

**Grouping and split.** Dates with both voices, equal weight. Labels never cross tags. Leave-one-date-out for every contributing date. Per-date heard and own deficits side by side.

**Failure.** Hearing-specific delay not supported (retired) if S3 <= 0 or p > .05 with power >= 50%. If B2 passes but B3 fails, the delay is attributed to the coda bout or calling state, not hearing. Inconclusive if power < 50%. Holds only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, positive on more than half the dates).

**Sensitivity.** Before scoring: in each set one random matched moment inherits the real cue's voice label and becomes the pseudo-cue; the rest are its comparisons. Plant a delay (delete u clicks in (t, t+30]) for f in {0, 0.25, 0.5, 1} of pseudo-heard cues only. 200 replicates x 999 label permutations; reference f = 0.5. Already-started: B2's SMDs per voice and their difference; a difference > 0.5 flags different prior states.

**Seen before writing.** As B1. Specific: own-coda counts in silent descent per date, valid matched sets, and the double-credit count (136). No onset after any cue read.

**Inputs and definitions.** As B1 (COMMON). Double credits use PAIRS offsets on codas already placed on the click-file clock by common.codas.

**Closest earlier work.** heard-call (movement around own codas the same and stronger), size-reply (T-403) and identity-reply (T-189), both retired. No prior test contrasts heard and own codas on echolocation.

**Eligible counts.** Valid heard cues 34 on 9 dates (see B2). Own cues meeting the rules: 45 on 11 dates; valid: 32 on 11 dates (14_106 2, 14_114 1, 15_061 2, 15_078 3, 15_085 6, 15_090 3, 15_091 2, 15_097 2, 15_100 5, 16_103 4, 16_133 2). 9 dates have >= 1 valid cue of each voice; 6 have >= 2 of each.

## B4 · Timing lock: does echolocation start 1-5 s after a heard coda ends?

**Question.** Among dives whose echolocation onset comes within 30 s after the end of a heard coda, does the onset fall 1-5 s after that end more often than when the heard codas are moved 1 to 10 minutes on the same tag?

**Sound.** The end of a heard coda e (voice 'other', >= 3 clicks; e = start + sum of listed gaps), the last one ending at least 1 s before the onset.

**Caller.** Unidentified non-wearer, coda marked on the tag.

**Recipient.** The tag wearer.

**Behaviour.** Echolocation onset o: the first usual click of a dive while descending.

**Prediction time.** At each heard coda end e, the rule predicts an onset in [e+1, e+5]; scored at onsets with only coda times before the onset.

**Horizon.** 1-5 s after the coda end, within a 1-30 s context window.

**Unit.** One dive onset (one per dive). Dates are the aggregation units.

**Expected direction.** More locking: S4 above its shifted null.

**Strongest rival.** Stage of the dive: codas and onsets cluster at a typical descent stage. The 1-5 s versus 1-30 s contrast removes a smooth density; it cannot exclude a coda bout that ends a few seconds before onsets for another reason (e.g. both whales following a third). Masking: onsets with a heard coda overlapping [o-1, o] are dropped and the window starts 1 s after the end; reverberation longer than 1 s is not excluded. Shifted codas from dense surface bouts make the null conservative.

**Who qualifies.** COMMON C1-C10. Onset o: first u click inside a dive (C6) with depth >= 20 m and v10 > 0.3 at o, not a hole dive, not within 30 s of a shared click or skip, S06 finite at o. For a given set of heard-coda times: drop the onset if any heard coda overlaps [o-1, o]; L = o - (latest heard-coda end <= o-1); eligible if L <= 30, locked if L <= 5.

**When to abstain.** Abstain if the real data give fewer than 10 eligible onsets or fewer than 5 dates, or fewer than 999 shifts remain valid. If planted power < 50%, a non-significant result is inconclusive.

**Score.** S4 = mean over dates of (mean over the date's tags with >= 1 eligible onset of locked/eligible).

**Comparison.** Shift every heard coda's start and end on every tag by the same delta in {+-60, +-61, ..., +-600} s (1,082 draws), recompute eligibility and S4; drop draws with no eligible date. p = (1 + #(S4_delta >= S4_obs)) / (1 + valid draws).

**Grouping and split.** Tag -> date -> equal weight. Leave-one-date-out with the same shifts. Every locked case (tag, row, L, depth) and the L histogram in 1-s bins.

**Failure.** No lock (retired) if p > .05 with power >= 50%. Inconclusive if power < 50%. Holds only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, above the null on more than half the dates). A pass shows onsets follow coda ends at a fixed short delay beyond the bout's timing, not that the coda caused it.

**Sensitivity.** Before scoring: 100 pseudo-real alignments delta0 from the shift list; plant a lock at f in {0, 0.25, 0.5} of the onsets eligible under delta0 with e_last + 5 < o, adding synthetic clicks at e_last + U(1, 5) s and every 0.8 s up to the real first click; null from combined shifts delta0 + delta, skipping |delta0 + delta| < 60 s. Power (p < .05) per f, false alarms at f = 0; reference f = 0.5. Already-started: report onsets that fall inside a heard coda [s, e] (excluded); if as common as locked onsets, the response is not to the coda's end.

**Seen before writing.** As B1. Only the unconditional onset pool (dives, onset depth and vertical speed) counted; eligible and locked onsets deliberately not counted.

**Inputs and definitions.** As B1 (COMMON).

**Closest earlier work.** next-turn (T-213) and paired-starts (W03): timing of vocal turns. buzz-ends (T-246). coda-sonar (T-126, inconclusive on an unverified clock). Lock of echolocation onset to the end of a heard coda on the same tag not tested.

**Eligible counts.** Dive onsets in descent (unconditional): 121 on 13 dates (14_106 13, 14_114 13, 14_119 12, 15_061 6, 15_078 18, 15_085 7, 15_090 9, 15_091 12, 15_097 7, 15_100 11, 16_103 5, 16_115 1, 16_133 7). Upper-bound proxy: about 35 dives on 12 dates had heard codas in silent descent. Eligible subset not counted.

## B5 · Slower first echolocation clicks after a heard coda

**Question.** When a whale starts echolocating within 30 s after a heard coda ends, are its first 10 click intervals longer than at onsets of its other dives at the same depth and descent speed with no marked coda nearby?

**Sound.** A heard coda (voice 'other', >= 3 clicks) that ended 1-30 s before the dive's echolocation onset, against onsets with no marked coda of any voice from 120 s before to 30 s after.

**Caller.** Unidentified non-wearer.

**Recipient.** The tag wearer.

**Behaviour.** Initial echolocation pace F = ln(median of the first 10 gaps between u clicks, from the onset click).

**Prediction time.** At onset o, using only coda times before o. The 'no coda' group also needs no marked coda in (o, o+30].

**Horizon.** The first 10 click intervals after onset (<= 60 s).

**Unit.** One 'heard' onset with its matched no-coda onsets. Inference by dates.

**Expected direction.** Slower start: S5 > 0. A listening-gap hypothesis chosen in advance.

**Strongest rival.** Onset depth and target range set the click interval, and descents with codas may aim at other layers. Matching on onset depth (+-max(25 m, 20%)) and v10 (+-0.4). Later differences in the dive are not excluded. No-coda onsets may hide unmarked codas (bias toward 0).

**Who qualifies.** COMMON C1-C10. Onsets as in B4, with >= 11 u clicks within 60 s of o. H = a heard coda ended in [o-30, o-1] and no heard coda overlaps [o-1, o]. N = no marked coda of any voice overlapping [o-120, o+30]. Others unused. Match each H onset to up to 6 N onsets of the same tag with depth within +-max(25 m, 20%) and v10 within +-0.4 m/s, nearest in depth first; an N onset may serve several sets. Keep H with >= 1 match.

**When to abstain.** Abstain if fewer than 8 H onsets have >= 1 match or they span fewer than 4 dates. If planted power < 50%, a non-significant result is inconclusive.

**Score.** D = F_H - mean(F_matched N). S5 = mean over dates of the tag-mean of D. Predicted S5 > 0.

**Comparison.** Within-set permutation of the H label, 9,999 draws, default_rng(433). p = (1 + #(S5_null >= S5_obs)) / 10,000.

**Grouping and split.** Tag -> date -> equal weight. Leave-one-date-out. Each H onset's first gaps beside its matches.

**Failure.** Retired if S5 <= 0 or p > .05 with power >= 50%. Inconclusive if power < 50%. Holds only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, positive on more than half the dates). A pass shows a slower echolocation start after a heard coda, not that hearing caused it.

**Sensitivity.** Before scoring: in each set drop the real H and relabel one N onset as pseudo-H (sets with no remaining comparison dropped from calibration); multiply its first 10 gaps by 1.10 or 1.25 at f in {0, 0.5, 1}. 200 replicates x 999 permutations; reference 1.25 at f = 0.5. Already-started: SMD of H against matched for depth, v10, pitch and time from dive start to onset; |SMD| > 0.5 flags a difference before onset.

**Seen before writing.** As B1. Only the unconditional onset pool counted; the H subset and click intervals after any onset not read.

**Inputs and definitions.** As B1 (COMMON).

**Closest earlier work.** next-click (partner clicking did not change the next interval), regular-time (T-216), pursuit-rate (T-101), search-time (T-127). No test of initial echolocation pace after a heard coda.

**Eligible counts.** Onset pool: 121 dive onsets on 13 dates (as B4). H onsets not counted; at most about 35 dives on 12 dates had heard codas in silent descent.

## B6 · Vocal reply before echolocation: the wearer's own coda within 6 s of a heard coda in the silent descent

**Question.** In the silent descent before echolocation, does the wearer start its own coda within 6 s after a heard coda ends more often than its own codas would fall there if placed at random within the same annotated excerpt?

**Sound.** A fresh heard coda (voice 'other', >= 3 clicks, no marked coda in the 5 s before) in silent descent. Time = its end e.

**Caller.** Unidentified non-wearer.

**Recipient.** The tag wearer (its own marked codas, voice 'wearer', not double-credited).

**Behaviour.** The wearer starts its own coda in (e, e+6]. A vocal outcome: codas are the wearer's own clicking.

**Prediction time.** e, the end of the heard coda.

**Horizon.** 6 s after the coda end.

**Unit.** One heard coda in silent descent whose following 6 s lie inside its documented excerpt (REC). Inference by dates.

**Expected direction.** More replies than under within-excerpt circular shifts (S6 above null).

**Strongest rival.** Shared trigger: both whales answer a third whale. Credit errors: one coda split into two voices, or echoes credited to the wearer; the 136 double credits are excluded and only own codas starting after e count. The wearer's own calling rhythm (#359 found that matching time since the other voice last started explains most delayed pairs): the circular shift keeps each excerpt's own-coda count and spacing, and a no-vote check reports each cue's time since the wearer's own last coda beside the same quantity at null placements. Coverage: 'no reply' is scored only inside the excerpt (start to last marked coda); requiring e+6 <= w1 removes replies that end an excerpt, which biases against a pass. Says nothing about the surface or echolocating whales.

**Who qualifies.** COMMON C1-C10. Cue: heard coda meeting B2's cue rules (depth >= 20 m, v10 > 0.3, silent since dive start and >= 60 s since the last click, fresh 5 s, C4/hole, S06 finite), thinned to >= 10 s apart. Coverage REC window [w0, w1]: w0 = min(the REC-name second converted like common.codas, adding 11.23 s on 091a after 6,432 s; the first coda start in the REC); if the name has no numeric suffix, w0 = first coda start; w1 = latest coda end in the REC. Require e+6 <= w1. Own codas counted only from the same REC.

**When to abstain.** Abstain if fewer than 15 covered cues or fewer than 5 dates. If planted power < 50%, a non-significant result is inconclusive.

**Score.** Y = 1 if an own coda of the same REC starts in (e, e+6]. S6 = mean over dates of the tag-mean of Y.

**Comparison.** In each REC circularly shift all own-coda starts by one offset from U[0, w1-w0), wrapping inside [w0, w1); heard codas fixed. 9,999 draws, default_rng(434). p = (1 + #(S6_null >= S6_obs)) / 10,000.

**Grouping and split.** Tag -> date -> equal weight. Leave-one-date-out. Per-date Y and every replied case (rows, latency).

**Failure.** Retired if p > .05 with power >= 50%: no reply in the pre-echolocation descent beyond the excerpt's own calling. Inconclusive if power < 50%. Holds only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, above null on more than half the dates). A pass shows short-latency replies persist in this phase; since reply timing on S19A has been examined before (T-213, #359), only the phase is new.

**Sensitivity.** Before scoring: for each of 200 replicates draw one circular shift per REC as pseudo-real own-coda times; insert a synthetic own-coda start at e + U(1, 5) s for f in {0, 0.1, 0.25} of covered cues with none in (e, e+6]; then 999 further circular shifts of the pseudo-real times, synthetic starts included. Power and false alarms; reference f = 0.25. Already-started: own codas starting during the heard coda [s, e] are not counted and their number is reported.

**Seen before writing.** As B1. Specific: cue counts in silent descent with 10-s thinning; REC structure (232 excerpts, median 27 s). The coverage-qualified subset not counted (depends on codas after the cue).

**Inputs and definitions.** As B1 (COMMON). S19A 'REC' field and its numeric suffix.

**Closest earlier work.** size-reply (T-403, retired: wearer coda within 3 s after a larger caller's coda), identity-reply (T-189), matched-reply (T-131), next-turn (T-213: delayed excess survives as a count), delayed starts (#359: own elapsed time gives 93 expected against 97 observed). B6 differs only by the silent-descent phase, the within-excerpt null and coverage-limited scoring.

**Eligible counts.** Heard cues with 10-s thinning: 66 on 11 dates (14_106 1, 14_114 1, 15_061 15, 15_085 1, 15_090 12, 15_091 11, 15_097 2, 15_100 4, 16_103 8, 16_115 8, 16_133 3). Coverage-qualified subset not counted. REC excerpts: 232, median first-to-last span 27 s, 161 min.

## C1 · Heard codas during the ascent and the length of the next surface interval

**Question.** When a whale rising from a deep dive receives another whale's coda, does it then stay at the surface longer before its next deep dive than after its other dives of similar length?

**Sound.** Whether a heard coda arrived during the ascent: at least one heard coda (CD6) with sensor index i in [m_k, s_k), from the deepest sample of deep dive k to its surfacing (CD5). No split by type, tempo or count.

**Caller.** Any non-wearer voice marked on the wearer's tag; individual unknown.

**Recipient.** The wearer of the same tag, measured by S06 depth.

**Behaviour.** Length of the surface interval that follows: L_k = min(3,600, (a(k+1) - s_k)/10) s (CD5).

**Prediction time.** Surfacing s_k. The predictor is fully known then and the outcome starts there.

**Horizon.** To the next deep departure, capped at 60 min.

**Unit.** The closed surface interval after an ascent with a heard coda (one per dive).

**Expected direction.** Longer, one-sided: event better when L_event > L_j (ties 0.5). Hypothesis S > 0.5, fixed before any surface length was related to codas: a whale hearing others call as it rises stays to socialise.

**Strongest rival.** (a) Shared social period: groups that call during ascents also stay longer at the surface, whoever hears what. (b) Excerpt selection: codas were annotated in excerpts chosen around calling. (c) Recovery: longer dives need longer surface time; comparisons are matched on the preceding dive's duration. (d) The wearer's own calling: control S_own, the same score for dives with a wearer coda in the ascent; specific to hearing only if S_heard - S_own exceeds the 95th percentile of that difference under the same shifts. Already under way: flag if the events' mean ascent speed over the last 120 s before surfacing differs from the comparisons' by more than 0.2 m/s. Comparisons are unmarked ascents, not silent ones.

**Who qualifies.** CD2 tags. Deep dives k with surfacing s_k inside the valid record, followed by a closed SI (CD5) that ends inside the record and before any release cut. Event: >= 1 heard coda in [m_k, s_k), not within 30 s of a clock skip (common.near_skip). Comparisons: the tag's other closed SIs j whose preceding dive duration (s_j - a_j) is within +-25% of the event's and whose preceding ascent [m_j, s_j) holds no heard coda. At least 2 comparisons.

**When to abstain.** An SI with fewer than 2 comparisons abstains. Inconclusive with fewer than 10 scored SIs or fewer than 5 dates.

**Score.** U = mean over comparisons of 1{L_event > L_j} + 0.5 x 1{L_event = L_j}. S = mean over dates of the date's mean U (CD8). Reported: per-unit L and the comparisons' median, S_own, per-date U.

**Comparison.** Within-tag shift null (CD9): the 1,202 WRONG offsets with |k| >= 600 s, added to every coda start on every tag at once; events and comparisons rebuilt (comparisons are then dives whose ascent holds no shifted heard coda). p = common.p_upper.

**Grouping and split.** Date as unit, equal weight, tags of a date pooled. Leave-one-date-out; leave-one-wearer-out by S19A Name (FORK 078a/085a/090b, TBB 091a/097a/119b, JOCASTA 114b/133a).

**Failure.** Retired on these dates if p > .05 with planted power >= .5. Inconclusive with lower power or below the minimum counts. Holds only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, S > .5 on more than half the dates); a pass is 'not specific to hearing' per the S_own rule and 'already under way' per the flag. Exploratory on reused dates; moves no progress-bar check by itself.

**Sensitivity.** Before scoring (CD10): pseudo-real SHIFT[::3], each against the other 1,201; plants L_event <- min(3,600, 1.5 x L_event) and L_event + 300 s. Report power and the unplanted false-positive share. After scoring, no vote: cap 1,800 s; matching +-40%; ascent window only below 30 m; all 2,162 WRONG offsets; comparisons only SIs whose preceding ascent lies inside a marked excerpt.

**Seen before writing.** Critic only, structure: heard codas per tag by CD5 phase (surface, descent, bottom, ascent, outside deep dives); none fall in any bottom phase on the 21 tags. Per tag, deep dives with a heard coda between the deepest sample and the end of the 20-m run that are followed by a closed SI. No surface-interval length was looked at, with or without codas.

**Inputs and definitions.** COMMON DEFINITIONS CD1-CD11, used by all C tests. CD1 data: <D>/S19A/retag.csv (SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856) via common.codas(D); S06 v2 prh files via common.sensors(D, tag) at 10 Hz; S429C clall.txt via common.clicks(D) where clicks are needed. OMP_NUM_THREADS=1 python -I, one process. CD2 tags (S06 plus voiced S19A codas): sw14_106a, 106b, 114b, 119a, 119b; sw15_061b, 078a, 078b, 078c, 085a, 090a, 090b, 091a, 091b, 097a, 100a, 100b; sw16_103a, 115b, 133a, 134a (114a, 1 coda, and 133b, no Focal, excluded). Date = first 8 characters of the tag name, 14 dates. CD3: cut S06 at 10 x (heard_call.RELEASE[tag[5:]] - 30) samples where a release time is listed; index i = floor(10 x t) on the sensor clock; coda starts go through common.sensor_time. CD4: zc = np.convolve(p, ones(51)/51, 'same'); at i >= 100: d0(i) = mean of p[i-50..i]; q0(i) = mean pitch in degrees over [i-50, i] (negative = nose down, checked: descent means -18 to -69 degrees on all 21 tags); v(i) = (d0(i) - d0(i-100))/10 m/s, positive downward. CD5: deep dive = maximal run of zc >= 20 whose maximum is >= 300 m; departure a = first index; m = first argmax; b = one past its last index; surfacing s = first index >= b with zc < 10 (else censored); bs and ae = first and last index in the run with zc >= 0.8 x zc[m]; SI k = [s_k, a(k+1)) when s_k < a(k+1). CD6: heard coda = Focal 0.0, n >= 3, not near_skip; wearer coda = Focal 1.0; empty Focal ignored. CD7 surface-eligible: d0 < 10 m, v <= 0.2 m/s, q0 > -30 degrees. CD8: U = outrank share with ties 0.5; S = mean over dates of the mean U per date. CD9: SHIFT = [k for k in common.WRONG if abs(k) >= 600], 1,202 offsets in list order; p via common.p_upper. CD10: SHIFT[::3] as pseudo-real, each against the other 1,201. CD11: verdicts by the thirty-test rule plus each test's own conditions. Proposed script (not yet written): experiments/thirty/dive_decisions.py <D> --count | --calibrate | --score C1..C6; --count must reproduce the counts given here.

**Closest earlier work.** Replaces draft C1 (heard surface coda -> sooner departure), which repeated #155 (codas no more common in the 2 min before 78 dives than at matched surface time, same S06 and S19A tags) and #514 (surface chorus and departure, inconclusive) and was partly unblinded. C1 now asks about codas before the stay begins. Also T-53 resurfacing, #428 (surface codas and next-dive depth). C2 here uses the same ascents for the time to the surface.

**Eligible counts.** Deep dives with a heard coda between the deepest sample and the end of the 20-m run, followed by a closed SI: 13 on 6 dates (sw14_114 1; sw15_061 3; sw15_090 4 (090a 2, 090b 2); sw15_091 2; sw15_100 1 (100a); sw16_103 2). The full window to surfacing may add a few. Comparisons not counted.

## C2 · Time to reach the surface after a heard coda during the ascent

**Question.** While a whale is rising from a deep dive, does receiving another whale's coda bring it to the surface sooner than it reached the surface from the same depth, at the same climbing speed, on its other dives?

**Sound.** Whether a heard coda arrived during the ascent: the first heard coda (CD6) between the dive's deepest sample and its return above 20 m, while the wearer rises at 0.3 m/s or faster between 30 and 600 m.

**Caller.** Any non-wearer voice marked on the recipient's tag; probably mostly whales nearer the surface. Individual unknown.

**Recipient.** The wearer of the same tag (S06 depth).

**Behaviour.** Surfacing: the first index s after the dive's run end b with zc < 10 m (CD5).

**Prediction time.** Coda start on the sensor clock, trailing state only.

**Horizon.** Remaining ascent time A = (s - i)/10 s, capped at 1,200 s.

**Unit.** The ascent of one deep dive, with its first eligible heard coda.

**Expected direction.** Sooner, one-sided: event better when A_event < A_comparison. Hypothesis S > 0.5.

**Strongest rival.** Coordinated return and proximity: whales near the surface call, a rising whale close to them hears and has more of them marked, while its climbing speed is set by its own physiology. Matching on depth and current ascent speed within the same whale's other ascents; shift null keeps coda clustering. A shared decision to surface together remains possible. Already started: the event's v(i) - v(i-300) minus the comparisons'; flag 'already under way' if events were already speeding up upward by more than 0.2 m/s.

**Who qualifies.** CD2 tags. Deep dives with s inside the record. Eligible coda: heard (CD6) with m < i < b, v(i) <= -0.3 m/s, 30 <= d0(i) <= 600 m, i >= 100. Comparisons: for every other deep dive j with s_j defined, c = first index in [m_j, b_j) with d0(c) <= d0(i); require |v(c) - v(i)| <= 0.4 m/s; A_j = min(1200, (s_j - c)/10).

**When to abstain.** An ascent with fewer than 2 comparisons abstains. Ascents surfacing after the release cut or record end excluded. Codas near the 091a or 078c skips dropped. Inconclusive with fewer than 10 scored ascents or fewer than 5 dates.

**Score.** U = mean over comparisons of 1{A_event < A_j} + 0.5 x 1{tie}. S = date-weighted mean U (CD8). Reported: per-unit A, comparisons' median, pre-trend difference.

**Comparison.** Within-tag shift null (CD9): 1,202 offsets |k| >= 600 s on all coda starts at once; eligibility and comparisons rebuilt. p = common.p_upper.

**Grouping and split.** Date as unit, equal weight; leave-one-date-out; leave-one-wearer-out by Name.

**Failure.** Retired if p > .05 with planted power >= .5. Inconclusive with lower power or too few units. Holds only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, S > .5 on more than half the dates); 'already under way' if the pre-trend flag fires. Exploratory on reused dates.

**Sensitivity.** Before scoring (CD10): plants A_event <- 0.8 x A_event and A_event <- max(0, A_event - 30 s). After scoring, no vote: speed tolerance 0.3 m/s; depth band 50 to 600 m; no wearer coda in the previous 60 s; comparisons inside marked excerpts only; all 2,162 WRONG; without 2 March 2015.

**Seen before writing.** Structure only: heard-coda counts after the deepest point per tag; ascents with surfacing recorded (128 on 21 tags); eligible units and comparison availability at tolerances 0.3 and 0.4 m/s (0.4 chosen to raise scored units from 10 to 13). No surfacing times looked at for any coda moment.

**Inputs and definitions.** CD1-CD11 (C1 inputs). Proposed: dive_decisions.py <D> --score C2, after --calibrate.

**Closest earlier work.** resurfacing (T-53): return to the top 10 m within 3 min after fast versus slow openings, retired. calf-stay (#325). annotation-coverage (more codas marked near descents than ascents). C1 here uses the same ascents for the following surface interval.

**Eligible counts.** 14 ascents have an eligible heard coda (253 codas). 13 scored on 6 dates: sw14_114 1; sw15_061 3; sw15_090 3 (+1 abstains); sw15_091 2; sw15_100 1; sw16_103 3.

## C3 · Heard codas during the descent and the depth of that dive

**Question.** When a descending whale receives another whale's coda, does that dive level off shallower than its other dives that passed the same depth at the same speed and pitch?

**Sound.** Whether a heard coda arrived during an active descent: the first heard coda (CD6) in a deep dive's descent (a <= i < bs) with 20 <= d0(i) <= 200 m, v(i) >= 0.3 m/s and i >= 100.

**Caller.** Any non-wearer voice on the wearer's tag; individual unknown.

**Recipient.** The tag wearer (S06).

**Behaviour.** Bottom depth of the same dive: Zb = median zc over [bs, ae] (CD5), the layer of the deep part of the dive.

**Prediction time.** Coda start on the sensor clock; trailing state only.

**Horizon.** To the end of that dive's bottom phase (minutes).

**Unit.** One deep dive's descent, with its first eligible heard coda.

**Expected direction.** Shallower, one-sided: event better when Zb_event < Zb_j. Hypothesis S > 0.5 (cohesion: a listener stays nearer the calling group).

**Strongest rival.** (a) Dive type: social or group dives may target other layers, and excerpts may be cut in such dives; matching on depth, speed and pitch at the coda handles only the present state. (b) Time of day: prey layers move; a no-vote variant keeps comparisons within +-3 h. (c) The wearer's own calling: no-vote variant without units with a wearer coda in the previous 60 s. (d) Already under way: report the events' v(i) - v(i-300) against the comparisons'; flag if events were already slowing by more than 0.1 m/s. Comparisons are unmarked descents, not silent ones.

**Who qualifies.** CD2 tags with at least 3 deep dives. Comparisons: for every other deep dive j of the tag, c = first index in [a_j, m_j) with d0(c) >= d0(i); require |v(c) - v(i)| <= 0.4 m/s, |q0(c) - q0(i)| <= 15 degrees, and no heard coda in [a_j, c]. Zb_j = median zc over [bs_j, ae_j].

**When to abstain.** Fewer than 2 comparisons: the descent abstains. Codas near clock skips dropped. Inconclusive with fewer than 12 scored descents or fewer than 5 dates.

**Score.** U = mean over comparisons of 1{Zb_event < Zb_j} + 0.5 x 1{tie}. S = date-weighted mean U (CD8).

**Comparison.** Within-tag shift null (CD9): 1,202 offsets |k| >= 600 s on all coda starts at once; events and comparisons rebuilt. p = common.p_upper.

**Grouping and split.** Date as unit, equal weight; leave-one-date-out; leave-one-wearer-out by Name.

**Failure.** Retired if p > .05 with planted power >= .5. Inconclusive with lower power or too few units. Holds only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, S > .5 on more than half the dates); 'already under way' per the flag. Read with C6 (next 120 s after the same codas); C3 asks about the whole dive.

**Sensitivity.** Before scoring (CD10): plants Zb_event <- 0.85 x Zb_event and Zb_event - 50 m. Report power and false positives. After scoring, no vote: maximum depth zc[m] instead of the median bottom depth; comparisons within +-3 h; depth band 20 to 100 m; no wearer coda in the previous 60 s; all 2,162 WRONG.

**Seen before writing.** Critic only, structure: heard codas per tag in the CD5 descent phase [a, bs) (counts below); descent pitch sign (negative = nose down on all 21 tags); zero heard codas in any bottom phase. No bottom depth was related to any coda.

**Inputs and definitions.** CD1-CD11 (C1 inputs). Proposed: dive_decisions.py <D> --score C3, after --calibrate.

**Closest earlier work.** Replaces draft C3 (later echolocation onset when codas are heard around departure), a duplicate of B2 on the same dives. #428 (surface codas and the depth of the next dive, 7 dives, inconclusive). C6 here (depth gained in 120 s after the same codas). clan-depth (T-358), descent-reinforcement (T-352).

**Eligible counts.** Heard codas in the descent phase by tag: 106a 21, 106b 5, 114b 5, 061b 83, 078c 4, 085a 7, 090a 42, 090b 47, 091a 34, 091b 61, 097a 29, 100a 7, 100b 41, 103a 58, 115b 38 (only 1 deep dive, no comparisons), 133a 20, 134a 18. C6's stricter rule scored 24 descents on 11 dates; C3's own scored count was not computed.

## C4 · A partner's codas and the recipient's next dive-phase change (two tags, wrong clocks)

**Question.** When tagged whale A makes a coda, does a second tagged whale B on the same day reach its next dive-phase change sooner than B's own clock in that phase predicts? Phase changes: leaving the surface, reaching the bottom, starting the ascent, surfacing.

**Sound.** A coda credited to the wearer of tag A (Focal 1.0 on A, at least 3 clicks). Codas also credited to B's wearer are dropped with their copy (equal n, every listed gap within 2 ms, start within 2 s at the pair clock; 51 such).

**Caller.** The wearer of A, a known individual (S19A Name).

**Recipient.** The wearer of B, a different tag on the same date with a measured clock (common.PAIRS) and S06.

**Behaviour.** B's next phase change. Phases (CD5): SI [s_k, a(k+1)); descent [a, bs); bottom [bs, ae]; ascent (ae, s). Outcome: end of the current phase.

**Prediction time.** A's coda start (common.codas, click-file clock) mapped to B's click clock: t_B = t_A - off when A is the first tag in the PAIRS key, t_A + off when second; then common.sensor_time(B, t_B). Travel time ignored (under 1 s, negligible here).

**Horizon.** Remaining time in B's current phase, R = (end - i)/10 s, capped at 1,200 s.

**Unit.** A B episode (one occurrence of one phase) containing at least 1 eligible A coda; only the first counts.

**Expected direction.** Advance, one-sided: event better when R_event < R_comparison. Hypothesis S > 0.5.

**Strongest rival.** Loose dive synchrony: the caller calls at its own phase changes (W02) and the recipient moves in step, so the coda only marks shared timing. Wrong clocks break synchrony as well as any response; matching on B's elapsed time removes B's own phase clock. Pre-specified control S_move: the same score with A's own phase changes (from A's S06) as events; specific to the coda only if S_coda - S_move exceeds its 95th wrong-clock percentile. Also reported: share of units where B changed phase before A's next change.

**Who qualifies.** Ordered pairs both ways where A has codas and B has S06: 119a/119b, 061b->061c, 078a/078b, 078a/078c, 078b/078c, 090a/090b, 091a/091b. Pairs with 078c and 078a or 078b: only times at or before 16,316 s on 078c's clock. 078d not used. B moment i at least 300 samples into the episode. State by phase: SI surface-eligible (CD7); descent v >= 0.3; ascent v <= -0.3; bottom none. Episode ends inside B's record. Comparisons: B's other episodes of the same phase still running at the same elapsed time; R_j = min(1200, (end_j - start_j - el)/10).

**When to abstain.** An episode with fewer than 2 comparisons abstains. Censored episodes and episodes before B's first departure excluded. Inconclusive with fewer than 12 scored episodes or fewer than 3 dates.

**Score.** U as in C1 with shorter R better. S = mean over dates of the mean U, pooling phases and both directions. Also S per phase, no verdict.

**Comparison.** Wrong clocks: for each k in SHIFT (|k| >= 600 s, 1,202 from common.WRONG), use off + k for every pair at once; A's coda times and exclusions fixed; B-side eligibility, units, comparisons and S rebuilt. p = common.p_upper.

**Grouping and split.** Date as unit, equal weight; 4 dates contribute. Leave-one-date-out. A second check without 19 March 2015 (clocks measured at one time of day only, 078c skip).

**Failure.** Retired if p > .05 with planted power >= .5. Inconclusive with lower power or too few counts. Holds only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, S > .5 on more than half the dates). 'Synchrony, not coda' if S_coda - S_move does not exceed its 95th null percentile; 'already under way' if B's mean v(i) - v(i-300) at events differs from the comparisons' by more than 0.2 m/s in the predicted direction.

**Sensitivity.** Before scoring: pseudo-real SHIFT[::3] with R_event <- 0.75 x R_event, each against the other 1,201. After scoring, no vote: all 2,162 WRONG; without 078; only A codas also marked on B as 'other' (documented arrival: same n, gaps within 2 ms, start within 2 s); SI and descent scored separately.

**Seen before writing.** Structure only: PAIRS offsets; double-credit count (51 by the gap rule, 68 by a 0.5-s start rule); A-wearer codas by B's phase; scored-episode counts. No B outcome looked at near any A coda.

**Inputs and definitions.** CD1-CD11 (C1 inputs), plus common.PAIRS, SKIP_078C, WRONG; S06 for sw15_061c as recipient (record its SHA-256 from <D>/S06.sha256); A's S06 for S_move. Proposed: dive_decisions.py <D> --score C4, after --calibrate.

**Closest earlier work.** paired-descent (#14), one-minute-departure, calf-stay (#325), convergence, vertical-pace, pair-range. C4 uses any coda by a known caller, all four phases, horizons up to 20 min and wrong clocks. D1 and D6 here use the partner's movement instead of its codas on the same pairs.

**Eligible counts.** 32 B episodes have an eligible A coda; 30 scored on 4 dates: sw15_061 (061b -> 061c) 10 (descent 5, SI 3, bottom 1, ascent 1; +1 abstains); sw15_078 2 bottom (+1 abstains); sw15_090 11 (descent 6, SI 3, bottom 1, ascent 1); sw15_091 7 (descent 5, SI 2). sw14_119 none (codas before B's first deep dive or outside dives; 40 double-credited).

## C5 · Go deep or turn back after a heard coda while lingering at 10 to 150 m

**Question.** When a whale lingering at 10 to 150 m, neither steadily diving nor rising, hears another whale's coda, is it more likely to carry on to a foraging depth (300 m) within 20 min before returning to the surface, compared with the same whale at the same depth, speed, pitch and time below the surface?

**Sound.** Whether a heard coda arrived: the first heard coda (CD6) in an excursion (maximal run of zc >= 10 m) at a moment with 10 <= d0 <= 150 m and |v| <= 0.5 m/s.

**Caller.** Any non-wearer voice on the wearer's tag; individual unknown.

**Recipient.** The tag wearer (S06).

**Behaviour.** Commit = 1 if zc reaches 300 m within (i, i + 12,000] samples and before any later sample with zc < 10 m; otherwise 0.

**Prediction time.** Coda start on the sensor clock, trailing state only.

**Horizon.** 20 min (12,000 samples).

**Unit.** The excursion, with its first eligible heard coda.

**Expected direction.** Commit, one-sided: event 1 vs comparison 0 scores 1, equal 0.5, event 0 vs comparison 1 scores 0. Hypothesis S > 0.5.

**Strongest rival.** Group dive onset: others call as they begin a coordinated foraging dive, and a wearer that would have dived anyway goes with them; or the wearer had already decided. Matching on depth, speed, pitch and time below 10 m; shift null keeps clustering. Already started: report events' and comparisons' v(i) - v(i-300) and q0(i) - q0(i-300); flag 'already under way' if events are more than 0.1 m/s faster downward or more than 5 degrees more nose-down. Tag-on period: several units fall before the first deep dive (119a/b, 078a), when tagging may still affect behaviour.

**Who qualifies.** CD2 tags. Excursions = maximal runs of zc >= 10, excluding runs touching the record start or end. Event: heard coda with 100 <= i, i + 12,000 < n, 10 <= d0(i) <= 150 and |v(i)| <= 0.5. Comparisons: in each other excursion of the same tag, the earliest c (100 <= c, c + 12,000 < n) with |d0(c) - d0(i)| <= max(10 m, 0.2 x d0(i)), |v(c)| <= 0.5, |v(c) - v(i)| <= 0.2, |q0(c) - q0(i)| <= 15 degrees, |(c - start_r2) - (i - start_r)| <= max(600 samples, 0.5 x (i - start_r)); at most one per excursion; outcome computed the same way.

**When to abstain.** Fewer than 2 comparisons: abstain. Codas near clock skips dropped. Inconclusive with fewer than 12 scored excursions or fewer than 4 dates.

**Score.** U = mean over comparisons of the commit score. S = date-weighted mean U.

**Comparison.** Within-tag shift null (CD9): 1,202 offsets |k| >= 600 s, everything rebuilt. p = common.p_upper.

**Grouping and split.** Date as unit, equal weight; leave-one-date-out; leave-one-wearer-out (FORK on 078a, 085a, 090b gives 3 of the 5 dates).

**Failure.** Retired if p > .05 with planted power >= .5. Inconclusive with lower power or too few counts. Holds only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, S > .5 on more than half the dates); 'already under way' if the pre-trend flag fires.

**Sensitivity.** Before scoring (CD10): for pseudo-real units with event outcome 0, set it to 1 with probability 0.3 (seed 4295). After scoring, no vote: depth band 10 to 100 m; |v| <= 0.3; drop units with a wearer coda in the previous 60 s; 10-min horizon; comparisons inside marked excerpts only; without the first 1,800 s of each record (tag-on period).

**Seen before writing.** Structure only: heard codas at 10 to 150 m with |v| <= 0.5 per tag (653 in a broader first pass); excursion units; comparison availability. Whether any excursion went deep or returned was never looked at for any coda moment.

**Inputs and definitions.** CD1-CD11 (C1 inputs). Proposed: dive_decisions.py <D> --score C5, after --calibrate.

**Closest earlier work.** descent-command (F02) and descent-reinforcement (T-352): split openings against 20 to 30 s depth change in shallow water, failed or inconclusive. clan-depth (T-358). C5 uses any heard coda, a lingering state only and a 20-min binary choice.

**Eligible counts.** 31 excursions have an eligible heard coda; 28 scored on 5 dates: sw14_119 3 (+1 abstains); sw15_061 4 (+1); sw15_078 4; sw15_085 8; sw15_090 9. sw15_100 1 abstaining. Some fall before the first deep dive (119a/b, 078a).

## C6 · Descent pace after a heard coda during an active descent

**Question.** While a whale is actively descending at 20 to 200 m, does hearing another whale's coda slow its descent over the next 2 min, compared with its other descents through the same depth at the same speed and pitch?

**Sound.** Whether a heard coda arrived: the first heard coda (CD6) in a deep dive's descent (a <= i < m) with 20 <= d0 <= 200 m, v >= 0.5 m/s and q0 <= -30 degrees.

**Caller.** Any non-wearer voice on the wearer's tag, often probably group members still near the surface; individual unknown.

**Recipient.** The tag wearer (S06).

**Behaviour.** Depth gained over the next 120 s: G = d0(i + 1200) - d0(i), trailing means at both ends.

**Prediction time.** Coda start on the sensor clock, trailing state only.

**Horizon.** 120 s.

**Unit.** The descent of one deep dive, with its first eligible heard coda.

**Expected direction.** Slower, one-sided: event better when G_event < G_comparison. Hypothesis S > 0.5 (cohesion or attention).

**Strongest rival.** (a) Marking bias from flow noise: codas are marked more easily when the tag is quiet, which favours moments when the whale is slowing; matching on the current speed and pitch handles the present, and U_pre (same comparisons, G_pre = d0(i) - d0(i-300), slower better) shows whether slowing had already started. (b) A shared group descent pace. (c) The wearer's own calling (variant without units with a wearer coda within 60 s before).

**Who qualifies.** CD2 tags. Event as in the sound field, i >= 100 and i + 1200 < n. Comparisons: for every other deep dive j, c = first index in [a_j, m_j) with d0(c) >= d0(i); |v(c) - v(i)| <= 0.4 m/s, |q0(c) - q0(i)| <= 15 degrees, c + 1200 < n. G_j = d0(c + 1200) - d0(c).

**When to abstain.** Fewer than 2 comparisons: abstain. Codas near clock skips dropped. Inconclusive with fewer than 12 scored descents or fewer than 5 dates.

**Score.** U = mean over comparisons of 1{G_event < G_j} + 0.5 x 1{tie}. S = date-weighted mean U. Also U_pre and S_pre.

**Comparison.** Within-tag shift null (CD9), 1,202 offsets, everything rebuilt. p = common.p_upper; the same null for S_pre.

**Grouping and split.** Date as unit, equal weight; leave-one-date-out; leave-one-wearer-out by Name.

**Failure.** Retired if p > .05 with planted power >= .5. Inconclusive with lower power or too few counts. Holds only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, S > .5 on more than half the dates). 'Already under way' if S_pre > .5 with p_pre < .10, or if S - S_pre falls within the middle 90% of its shift null.

**Sensitivity.** Before scoring (CD10): G_event <- 0.8 x G_event. After scoring, no vote: 60-s horizon; tolerance 0.3 m/s with 10 degrees (18 units); depth band 20 to 100 m; no wearer coda in the previous 60 s; comparisons inside marked excerpts only.

**Seen before writing.** Structure only: heard codas before the deepest point per tag; eligible descents and comparison availability at two tolerances (0.3 m/s and 10 degrees gives 18 units; 0.4 and 15 gives 24, chosen for unit count only). No depth change after any coda looked at.

**Inputs and definitions.** CD1-CD11 (C1 inputs). Proposed: dive_decisions.py <D> --score C6, after --calibrate.

**Closest earlier work.** descent-reinforcement (T-352), vertical-pace (T-227), clan-depth (T-358), heard-call and stillness (0-8 s). C3 here asks the bottom depth of the same dives; B2 the echolocation onset.

**Eligible counts.** 32 descents have an eligible heard coda; 24 scored on 11 dates: sw14_106 1 (+1 abstains); sw14_114 1; sw15_061 5 (+1); sw15_078 1; sw15_085 2; sw15_090 5 (+2); sw15_091 4 (+1); sw15_097 1; sw15_100 1 (+2); sw16_103 2; sw16_134 1. sw16_133 1 abstaining.

## D1 · Departure following: does a listener at the surface leave within 100 s after its partner leaves?

**Question.** A tagged whale leaves the surface on a foraging dive while its tagged companion is still at the surface. Does the companion then leave within 10-100 s more often than its own time at the surface predicts, compared with the same pair on 2,162 wrong clocks?

**Sound.** None tested. The predictor is a movement event, the partner's departure measured by pressure; a blow, fluke-up, sound or sight could carry it and the test cannot tell which.

**Caller.** Partner: the wearer of the other S06 tag of the pair, departure from its own pressure record; no call attributed.

**Recipient.** Listener: the other tagged whale; each tag in turn. 7 pairs, 14 directions, 5 dates: 29 Apr 2014 (119), 2 Mar 2015 (061), 19 Mar 2015 (078), 31 Mar 2015 (090), 1 Apr 2015 (091).

**Behaviour.** The listener's departure D_L ending its current closed surface interval: the last second with 1-Hz depth at or below 5 m before a foraging dive that reaches at least 100 m.

**Prediction time.** T = the partner's departure second D_P on the listener's sensor clock (clock map below). Eligibility uses listener depth, pitch and surface age at or before T. Two look-ahead rules apply identically at every clock: the listener's interval must end in an observed departure, and D_L > T+10 (a departure within 10 s was already under way at 1-s precision). The baseline uses only the listener's other surface intervals and is identical at every clock.

**Horizon.** 10 < D_L - T <= 100 s.

**Unit.** Event = one partner departure x one listener. Events of all directions of a date pooled; the date is the unit for score and p, equal weight.

**Expected direction.** One-sided: mean excess (hit - e) higher at the true clock than at wrong clocks.

**Strongest rival.** Shared situation: the two whales surfaced together after similar dives and leave after similar recovery, or both react to one external trigger (e.g. the research boat). The surface-age baseline removes the listener's own schedule; wrong clocks remove coincidences of two independent dive cycles while keeping both cycles. Required subset for joint surfacing: events where the two whales arrived at least 120 s apart must also show a positive mean excess. Cannot exclude a common external trigger (no boat log) and cannot say whether vision or hearing carries the cue.

**Who qualifies.** Clock map: S06 times go onto the click-file clock, then PAIRS (first tag = second + off), then back to the other tag's sensor clock. For 091a, click time = sensor time u + 11.23 x (u > 6,432 s) and sensor time = common.sensor_time(click time), so 091a-091b runs at 2011.47 s before 6,432 s and 2000.24 s after it (the draft's 2000.24 s all day was 11.23 s wrong before the skip); leave out 30 s around 6,432 s on 091a. All other tags: S06 = click clock (click_clock.py --score: within 3 s on these 11 tags). Offsets: 119a-119b 1870.17; 061b-061c 3833.84; 078a-078b 1224.22; 078a-078c 2466.84 and 078b-078c 1242.62, only while every 078c time used is at or below 16,316 s; 090a-090b 1449.72; 091a-091b 2011.47 (click). 078d has no S06. Valid S06: t = 0 to release minus 30 s for 119a (33,470), 119b (31,620), 061b (26,830), 078a (35,600), 090b (32,485) (heard_call.RELEASE); whole record otherwise. 1-Hz depth P[k] and pitch = means of the ten 10-Hz samples in [k, k+1); pitch in degrees, negative nose down. Foraging dive: maximal run of seconds with P > 20 m and maximum >= 100 m. Departure D: last second with P <= 5 m in the 300 s before the run. Arrival U: first second with P <= 5 m in the 300 s after. Closed surface interval [U_j, D_(j+1)), both ends defined and in valid data; duration L. Listener at the surface at T: T inside a closed interval and P_L[floor T] <= 10 m; surface age a = T - U. Eligible: D_P defined in the partner's valid data; listener at the surface with a >= 60 s; listener mean pitch over [T-5, T) >= -30 degrees; D_L > T+10; listener interval and T in valid data and the 078c rule; baseline n >= 3. Baseline e = k/n over the listener's other closed intervals (current one excluded): n = #{L > a+10}, k = #{a+10 < L <= a+100}.

**When to abstain.** Drop an event if any D or U is undefined, the listener interval is open, n < 3, or the 078c rule is broken; 078b as listener always abstains (2 closed intervals). A date qualifies with at least 3 eligible events; S(s) is NaN with fewer than 3 qualifying dates. No verdict if, at s = 0, fewer than 3 dates or 15 events qualify. Clock gate, run first on single tags: rerun experiments/click_clock.py <D> --score; drop from all S06 tests any D tag whose whole-tag lag is beyond 3 s, apart from 091a after 6,432 s, which the map above handles. (The draft's gate compared click-file depth z with S06 at sensor_time; on 091a z is read at the uncorrected click time, so that gate would have dropped 091a for a known, handled offset, and it checks file identity rather than timing.)

**Score.** x = hit - e per event, hit = 1 if 10 < D_L - T <= 100. m_d = mean x per date. S = mean of m_d over qualifying dates.

**Comparison.** For each s in common.WRONG (2,162, +-120 to +-1,200 s) add s to every partner event time on the listener's clock; listener untouched; eligibility, baselines and hits recomputed. p = (1 + #{S(s) >= S(0)}) / (1 + #finite S(s)) via common.p_upper. Keeps both dive cycles and the listener's state, breaks only the moment.

**Grouping and split.** Equal weight per date. Leave-one-date-out p. Linked-date check by S19A Name (FORK 078a and 090b; TBB 119b and 091a): units {119+091}, {078+090}, {061}. 95% date-bootstrap interval of S(0) (9,999 resamples, seed 20261222), descriptive. Every true-clock event listed. D1, D2 and D6 share listener departures and are not independent.

**Failure.** Holds (exploratory, reused dates) only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, positive on more than half the dates) and if events with |U_L - U_P| >= 120 s have mean x > 0. Retired on these dates if p > .05 and the declared plant (f = 0.5) reached p <= .05 in at least 80% of pretend clocks. Otherwise not shown; uninformative if the declared plant's power at .05 is below 0.5.

**Sensitivity.** Before S(0), on wrong clocks only: 200 pretend clocks s* from default_rng(20261222).choice of WRONG offsets with |s| >= 300, without replacement. At each s*, for each eligible event with probability f in {0.25, 0.5} (rng [20261222, index]) set D_L = T + U(15, 90) s whenever D_L - T > 100; baselines from unmodified intervals. p of S_plant(s*) against the unplanted S(s) for |s - s*| > 300. Report power at p <= .05 and at p <= .0017, and the unplanted false-alarm share; commit before scoring. After scoring, no vote: windows (10, 60] and (10, 180]; 10 m departure threshold; 19 Mar 2015 dropped; linked units.

**Seen before writing.** Structure only per S06 tag: duration, release truncation, NaN fraction, foraging dives, dive and between-dive durations, departures and arrivals at 5 m, closed surface intervals and durations, surface depth percentiles, pitch sign in descent; pair coverage overlaps; S19A Names. No listener outcome aligned to a partner event at any clock; no cross-tag eligibility at the true clock. Earlier exposure: next-click (S429C, all 13 pairs), heard-call and stillness (S06 0-8 s around codas), #14, #49, #297. Critic: confirmed S06 files for the 11 tags (no 078d), RELEASE values, negative pitch in descent, and the 091a rule in next-click.md.

**Inputs and definitions.** <D>/S06 prh10 files of sw14_119a, 119b, sw15_061b, 061c, 078a, 078b, 078c, 090a, 090b, 091a, 091b (S06 v2; p and pitch). Checksums in experiments/heard-call.sha256; sw15_061cprh10.mat is not listed there, so record its SHA-256 from <D>/S06.sha256 before use. <D>/S19A/retag.csv Name column only. Code: thirty/common.py (PAIRS, WRONG, sensor_time, p_upper, SKIP_091A, LOST_091A), heard_call.RELEASE, click_clock.py for the gate. Proposed script experiments/thirty/partner_move.py: OMP_NUM_THREADS=1 python -I experiments/thirty/partner_move.py <D> D1 --calibrate (never evaluates s = 0; commit output), then ... D1 --score. Under 1 min each.

**Closest earlier work.** T01 paired descent (#14): fast openings on two tags against later descent, inconclusive, not the partner's departure as predictor. F05 and one-minute departure (#1, #2). Convergence (#49), pair-range (#297). #373 (Norway, other tags): a listed check found no extra diving in the 3 min after the other whale began to submerge (11 of 207 minutes against 202 of 3,222); D1 asks the same kind of question at second precision on five Dominica dates with a wrong-clock null. next-click (click-level coupling on the same pairs, failed).

**Eligible counts.** Partner departures in valid S06 (single tag): 119a 9, 119b 8 (overlap 8.8 h); 061b 9, 061c 7 (6.4 h); 078a 8, 078b 3, 078c 9 (about 3 before 16,316 s; overlaps a-b 5.3 h, a-c 4.5 h, b-c 4.5 h); 090a 7, 090b 7 (9.0 h); 091a 9, 091b 7 (9.9 h). Listener closed intervals: 119a 8, 119b 7, 061b 8, 061c 6, 078a 7, 078b 2, 078c 8, 090a 6, 090b 6, 091a 8, 091b 6; median durations 7.3-15.8 min; 090a/b share one 147-min interval. Cross-tag eligible events at the true clock not counted.

## D2 · Click onset: does a listener still at the surface leave within 100 s after its partner starts echolocating below?

**Question.** A partner has left the surface and, at least 110 s later, starts regular echolocation during its descent. The companion is still at the surface. Does it then leave within 10-100 s of the partner's click onset more often than its own surface age predicts, compared with wrong clocks? A decoy check asks whether its departure is locked to the click onset rather than to the time since the partner left.

**Sound.** The onset of the partner's regular echolocation: the first usual S429C click after the partner's departure D_P and before its arrival U_P that is followed by at least 10 usual clicks with all gaps under 5 s; at least 110 s after D_P, with the partner at 400 m or shallower (S06). A sound event combined with the partner's ongoing descent.

**Caller.** The partner, whose own tag lists the clicks. Clicks within 60 s of shared-listing minutes are excluded, so a doubled click cannot serve as onset.

**Recipient.** The other tag of an S06 pair, still at the surface. Pairs, clocks and directions as in D1.

**Behaviour.** The listener's departure D_L from its current closed surface interval (D1).

**Prediction time.** T = the click onset on the listener's sensor clock: partner click time (click-file clock) + PAIRS offset, then common.sensor_time for the listener (D1 clock map; 091a handled there). Eligibility and baseline as in D1. Identifying the onset needs the next 10 partner clicks (partner information only).

**Horizon.** 10 < D_L - T <= 100 s.

**Unit.** Event = one partner click onset (one partner dive) x one listener. Pooled within date; date is the unit, equal weight.

**Expected direction.** One-sided: mean excess (hit - e) higher at the true clock than at wrong clocks.

**Strongest rival.** (1) The listener follows the partner's fluke-up with a 2-4 min delay, or both share a surface schedule: the surface-age baseline removes the listener's schedule and the decoy check removes departure-relative timing (decoy anchors = the partner's departure plus the click lags of its own other dives). (2) The click onset coincides with the partner reaching about 150-400 m, so the test cannot separate hearing clicks from other cues tied to the partner's depth.

**Who qualifies.** D1 S06 definitions, pairs, clock map, valid data and 078c rule. Partner clicks: common.clicks, then next_click.usual. Doubtful times per tag: usual clicks in runs shared with the paired tag at the true click offset (next_click.shared(x, y + off) for the first tag, next_click.shared(y, x - off) for the second), fixed under wrong clocks, plus 30 s around common.SKIPS. Onset as defined; lag lambda = onset (sensor clock) - D_P. Partner: lambda >= 110 s; partner P at floor(onset) <= 400 m; no partner doubtful time within 60 s of the onset. Listener at T exactly as in D1 (closed interval, P_L <= 10 m, a >= 60 s, pitch >= -30 degrees, D_L > T+10). Baseline e = k/n with W = 100; n >= 3.

**When to abstain.** Drop an event if the partner dive has no listed onset, lambda < 110 s, the partner is deeper than 400 m at onset, a doubtful time lies within 60 s, n < 3, or a D1 rule applies. A date qualifies with at least 3 events; S(s) needs 3 qualifying dates. No verdict if, at s = 0, fewer than 3 dates or 12 events qualify. The D1 clock gate applies first.

**Score.** x = hit - e; m_d = mean x per date; S = mean of m_d over qualifying dates.

**Comparison.** For each s in common.WRONG (2,162), add s to the partner's onsets (its departures and lags move with them); listener untouched; recompute everything. p = common.p_upper over finite S(s).

**Grouping and split.** As D1: equal weight per date, leave-one-date-out p, linked units {119+091}, {078+090}, {061}, date-bootstrap interval, full event list. Shares listener departures with D1 and D6.

**Failure.** Holds (exploratory) only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, positive on more than half the dates) and with a positive decoy check: for each eligible event (partner dive j), decoy anchors T'_i = D_P(j) + lambda_i for every other dive i of the same partner with lambda_i >= 110 s and |lambda_i - lambda_j| >= 30 s, D1 listener eligibility at each anchor, decoy excess = mean (hit - e) over eligible anchors; mean over events of (true x - decoy excess) must be > 0 (events without decoys dropped from this check). Retired if p > .05 and the declared plant (f = 0.5) reached p <= .05 in at least 80% of pretend clocks. Otherwise not shown, or uninformative if the declared plant's power at .05 is below 0.5.

**Sensitivity.** Before scoring, on D1's 200 pretend clocks (same seed): with probability f in {0.25, 0.5} set D_L = T + U(15, 90) whenever D_L - T > 100; baselines unchanged. Power at .05 and .0017, false alarms; commit. After scoring, no vote: lambda >= 60 s with window (10, 50]; onset by 5 clicks; linked units. Design note: a coda-to-departure version was rejected (at most 18 eligible partner coda bouts on 3 dates; 80 of 541 partner wearer codas within 1 s of a wearer coda on the other tag).

**Seen before writing.** Structure only: per S06 tag the lag from departure to the first listed usual click after at least 480 s of silence inside the same dive and the S06 depth there (single tag); S19A coda counts by voice; partner-side coda-bout positions; wearer-coda coincidences across tags at the true clock (predictor cleaning). No listener outcome aligned to any partner event; no cross-tag eligibility counted. Earlier exposure as D1.

**Inputs and definitions.** As D1, plus <D>/CUE/clicks.npz (S429C t_ and z_ for the 11 S06 tags), next_click.usual and next_click.shared, common.SKIPS and near_skip. Commands: OMP_NUM_THREADS=1 python -I experiments/thirty/partner_move.py <D> D2 --calibrate, then ... D2 --score.

**Closest earlier work.** T01 dive-intention tests with codas (F05 #1, one-minute departure #2, paired descent #14), failed or inconclusive. heard-call and stillness (0-8 s). #191 (a more recent feeding buzz worsened the departure forecast, Norway). No earlier test used the partner's own echolocation onset, identified by its own tag, as the cue for a surface listener's departure.

**Eligible counts.** Partner dives with a listed first usual click at least 110 s after departure (first click after at least 480 s of silence; the frozen onset rule may differ by a few dives): 119a 8, 119b 5; 061b 6, 061c 5; 078a 8, 078b 3, 078c 7 (3 before the 078c limit); 090a 7, 090b 7; 091a 9, 091b 7. Lag 33-476 s, tag medians 146-280 s. Partner depth at the first click: tag medians 179-384 m. Cross-tag eligible counts not computed.

## D3 · End of foraging: does a listener stop foraging within 2 min after its partner falls silent at depth?

**Question.** A partner stops echolocating at the end of a foraging dive. Does a listener that is still foraging at depth end its own dive (its last echolocation click) within 10-130 s more often than its own dive length predicts, compared with wrong clocks? 7 dates.

**Sound.** The end of the partner's echolocation at depth: its last usual click before at least 480 s of silence, closing a foraging bout of at least 600 s with median depth at least 200 m and the last click at 100 m or deeper. Silence combined with the start of the partner's ascent.

**Caller.** The partner, clicks as its own tag lists them in S429C; partner ends within 60 s of shared-listing minutes dropped.

**Recipient.** The other tag of the pair, still clicking at depth. Pairs: 119a-b, 061b-c, 078a-b, 078a-c and 078b-c (every 078c time at or below 16,316 s), 078c-d (every 078c time at or above 16,376.25 s), 090a-b, 091a-b, 140a-b, 215a-b, both directions; dates 29 Apr 2014, 2 Mar 2015, 19 Mar 2015, 31 Mar 2015, 1 Apr 2015, 20 May 2018, 3 Aug 2021.

**Behaviour.** The listener's end of dive: the last usual click of its current foraging bout, followed by at least 480 s of silence. Pressure not used (only S429C for 078d, 140, 215).

**Prediction time.** T = the partner's last usual click on the listener's click clock (PAIRS). The partner event is confirmed only after 480 s of partner silence, so this is a timing association rather than an operational forecast; no listener information leaks. Listener eligibility uses clicks up to T plus two look-ahead rules (observed end of the current bout; end more than 10 s after T), both at every clock. Baseline from the listener's other bouts only.

**Horizon.** 10 < end(B) - T <= 130 s, B = the listener's current bout.

**Unit.** Event = one partner end of dive x one listener. Pooled within date; date is the unit, equal weight.

**Expected direction.** One-sided: mean excess (hit - e) higher at the true clock than at wrong clocks.

**Strongest rival.** (1) Both began the dive together and share oxygen limits, or exhaust the same patch. (2) The click detector assigns one whale's clicks to the other tag. The bout-age baseline removes the listener's usual dive length; wrong clocks remove coincidences of independent cycles; shared-listing minutes dropped. Required subset for the shared start: events whose two bouts began at least 180 s apart must also show a positive mean excess. Already started: not climbing (rule below). Cannot exclude a prey patch failing for both at once.

**Who qualifies.** Clicks: common.clicks then next_click.usual on every tag. Bout: maximal run of usual clicks with gaps under 480 s; start observed if a gap of at least 480 s precedes it, end observed if one follows. Foraging bout: duration at least 600 s and median listed depth at least 200 m. 078c bouts containing 16,346.25 s dropped everywhere. Doubtful times per tag: usual clicks in runs shared with its pair at the true offset (next_click.shared as D2) plus 30 s around common.SKIPS, fixed under all clocks. Partner event: observed end E_P of a partner foraging bout, last-click depth at least 100 m, no partner doubtful time within 60 s; T = E_P on the listener clock plus s. Listener: T inside a foraging bout B with observed start and end; a = T - start(B) >= 300 s; end(B) > T+10; at least 3 usual clicks in [T-20, T] with median depth at least 200 m; at least 3 clicks in [T-80, T-60] and median depth in [T-20, T] minus that in [T-80, T-60] at least -30 m (not already climbing); no listener doubtful time within 60 s of T or of end(B). Baseline e = #{a+10 < duration <= a+130} / #{duration > a+10} over the listener's other foraging bouts with observed start and end (whole segment, current bout excluded), denominator at least 3.

**When to abstain.** Not used: 078a-d and 078b-d (no clock) and 241a-b (sonar exposure experiment, a shared stimulus; its clicks continue into the ascent, last clicks shallower than 100 m in 41 of 41 bouts). 119b and 078b as listeners always abstain (fewer than 3 other complete bouts). Drop an event if the denominator is below 3, a doubtful time lies within 60 s, or needed clicks are missing. A date qualifies with at least 3 events; S(s) needs 4 qualifying dates. No verdict if, at s = 0, fewer than 4 dates or 20 events qualify.

**Score.** x = hit - e, hit = 1 if 10 < end(B) - T <= 130. m_d = mean x per date; S = mean of m_d over qualifying dates.

**Comparison.** For each s in common.WRONG (2,162), add s to all partner bout ends on the listener's clock; listener untouched; eligibility and baselines recomputed. p = common.p_upper over finite S(s).

**Grouping and split.** Equal weight per date; leave-one-date-out p; linked units {119+091} (TBB), {078+090} (FORK), 061, 140 and 215 alone; date-bootstrap 95% interval (descriptive); full event list with counterexamples.

**Failure.** Holds (exploratory) only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, positive on more than half the dates) and if events whose two bouts began at least 180 s apart have mean x > 0. Retired if p > .05 and the declared plant (f = 0.5) reached p <= .05 in at least 80% of pretend clocks. Otherwise not shown, or uninformative if the declared plant's power at .05 is below 0.5.

**Sensitivity.** Before scoring, on D1's 200 pretend clocks and seeds: for each eligible event with probability f in {0.25, 0.5} set end(B) = T + U(15, 120) whenever end(B) - T > 130; baselines unchanged. Power at .05 and .0017 and false alarms; commit. After scoring, no vote: without 20 May 2018 and 3 Aug 2021 (clocks pinned at one time of day); silence thresholds 300 s and 900 s; windows (10, 70] and (10, 250]; linked units.

**Seen before writing.** Structure only per S429C tag: click counts and spans; shares of gaps under 0.2 s and 0.1 s; bout counts under 60-s and 480-s rules; durations and median depths of foraging bouts; share of bout ends with last click at 100 m or deeper; bouts with observed start and end; pair coverage overlaps; partner ends inside listener coverage (clock for coverage only). No listener end aligned to any partner end at any clock. Earlier exposure: next-click (pauses up to 60 s on the same pairs); silences of 480 s or more were not part of it.

**Inputs and definitions.** <D>/CUE/clicks.npz from S429C clall.txt (SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2), t and z. <D>/S19A/retag.csv Name only. Code: common.clicks, PAIRS, WRONG, SKIPS, near_skip, p_upper; next_click.usual and shared. Commands: OMP_NUM_THREADS=1 python -I experiments/thirty/partner_move.py <D> D3 --calibrate, then ... D3 --score.

**Closest earlier work.** T-180 (#180, Gulf, other data): none of three early echolocation stops predicted a second stop on the one clock-compatible pair, retired; D3 asks the same stop-to-stop question on seven new dates with a dive-length baseline and a wrong-clock null. next-click (partner pauses of 60 s or less, failed). Gulf ascent T-174, buzz-ends T-246, shared foraging T-95, #799 (a widening gap and a long interval on the other tag, S429C, failed). Draft A4 (a partner's 30-s silence) was dropped as a duplicate of this test.

**Eligible counts.** Partner observed foraging-bout ends inside listener click coverage, by direction (before the 078c split): 119a->b 7, 119b->a 4 (7.1 h); 061b->c 4, 061c->b 5 (5.6 h); 078a->b 3, 078b->a 2, 078a->c 7, 078c->a 7, 078b->c 2, 078c->b 3, 078c->d 7, 078d->c 8 (2.5-7.7 h); 090a->b 6, 090b->a 6 (8.7 h); 091a->b 7, 091b->a 6 (6.5 h); 140a->b 7, 140b->a 8 (7.4 h); 215a->b 6, 215b->a 7 (8.4 h). Listener foraging bouts with observed start and end: 119a 7, 119b 3, 061b 5, 061c 4, 078a 6, 078b 1, 078c 6, 078d 23, 090a 5, 090b 5, 091a 7, 091b 5, 140a 7, 140b 7, 215a 8, 215b 6. Cross-tag eligible counts at the true clock not computed.

## D4 · Strike following at depth: does a listener make a sudden acceleration burst within 30 s after its partner does?

**Question.** While both tagged whales are at 300 m or deeper, the partner makes a sudden burst of acceleration (a strike-like movement, often linked to prey capture). Does the listener make a burst of its own 3-30 s later more often than its own recent rate of bursts predicts, compared with wrong clocks? This is the movement counterpart of A1 on the 2014-2015 dates, whose click lists hold no buzzes.

**Sound.** None tested directly. The predictor is a movement event from the partner's own S06 accelerometer. Such bursts often come with feeding buzzes that the listener may hear, but the test cannot tell sound from other cues, and the link to buzzes is not checked here.

**Caller.** Partner: the wearer of the other S06 tag of a D1 pair, from its own record.

**Recipient.** The other S06 tag of the pair, at 300 m or deeper. D1 pairs, clock map, valid data and 078c rule: 7 pairs, 14 directions, 5 dates.

**Behaviour.** A fresh burst by the listener: a 10-Hz sample k where j(k) = 10 x |A(k+1) - A(k)| exceeds the listener's own 99.5th percentile of j over its samples with zc >= 300 m, with no exceedance in the preceding 30 s.

**Prediction time.** T = the partner's burst sample time, mapped to the listener's sensor clock by the D1 clock map. The partner's threshold uses only partner data and the listener's threshold and baseline only listener data; both are fixed across clocks.

**Horizon.** Any listener burst in (T+3, T+30]. Rival window (T+63, T+90].

**Unit.** Event = partner burst x listener. Pooled within date; the date is the unit, equal weight.

**Expected direction.** One-sided upward: mean (hit - e) higher at the true clock than at wrong clocks.

**Strongest rival.** Shared prey patch: both whales in the same squid school strike more often in the same minutes. The listener's local burst rate in the 5 min before T removes its own foraging intensity; wrong clocks keep both burst sequences and depth profiles; a required near-minus-far contrast (excess in (T+3, T+30] minus excess in (T+63, T+90]) must also give p < .05, because a patch lasting minutes lifts both windows. Already started: no listener burst in [T-10, T]. Clock error up to 3 s (click_clock) lies inside the 3-s dead zone. Cannot exclude a fast shared prey movement or a third whale, cannot say the partner's burst was a capture, and cannot say that sound carried the cue.

**Who qualifies.** D1 pairs, clock map (091a via its click time), valid data and the 078c rule. zc = 5.1-s centred mean depth (CD4 of the C tests). Partner events: fresh bursts at partner zc >= 300 m. Listener at T: zc >= 300 m; no listener burst in [T-10, T]; at least 150 s with zc >= 300 m in [T-330, T-30); [T-330, T+90] inside valid data and the 078c rule. Baseline: r = listener fresh bursts at zc >= 300 m in [T-330, T-30) divided by its seconds at zc >= 300 m there; e = 1 - exp(-27 r); the same e for the far window.

**When to abstain.** Drop events breaking a rule. A date qualifies with at least 20 events. No verdict with fewer than 4 qualifying dates or 150 events. The D1 clock gate applies first.

**Score.** x = hit - e per event; m_d = mean x per date; S = mean of m_d over qualifying dates.

**Comparison.** All 2,162 common.WRONG clocks added to the partner's burst times; listener untouched; eligibility, baselines and hits recomputed. p = common.p_upper over finite S(s). The near-minus-far contrast uses the same clocks.

**Grouping and split.** Equal weight per date; leave-one-date-out p; linked units {119+091}, {078+090}, {061}; date-bootstrap interval (descriptive); after scoring a descriptive profile of x by lag from -60 to +60 s in 10-s bins.

**Failure.** Retired if p > .05 and the declared plant (hits added at f = .10) reached p <= .05 in at least 80% of pretend clocks. Holds only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, positive on more than half the dates) and with the near-minus-far contrast p < .05; a pass without it reads as a shared patch. Otherwise not shown; uninformative if power at .05 is below 0.5.

**Sensitivity.** Before scoring, on D1's 200 pretend clocks and seeds: set hit = 1 with probability f in {.05, .10, .20} for each eligible event; report power at .05 and .0017 and the unplanted false-alarm share; commit. After scoring, no vote: thresholds at the 99th and 99.8th percentile; depth 200 m; windows (3, 15] and (3, 60]; without 19 March 2015.

**Seen before writing.** Critic only, structure: S06 A is finite in all 11 files; per tag the number of fresh bursts at zc >= 300 m under this rule (counts below); median eligible counts at 41 wrong clocks with a rough 078c filter. No listener burst was aligned to any partner burst at any clock.

**Inputs and definitions.** <D>/S06 prh files of D1 (p and A via common.sensors), D1 definitions and clock map, common.PAIRS, WRONG, sensor_time, p_upper, heard_call.RELEASE. Commands: OMP_NUM_THREADS=1 python -I experiments/thirty/partner_move.py <D> D4 --calibrate, then ... D4 --score. One file in memory at a time, under 1 min.

**Closest earlier work.** Replaces draft D4 (partner buzz -> listener vertical approach on the buzz dates), which duplicated A6 and is kept there as a no-vote sensitivity. A1 here (listed buzzes on 140 and 241). T-179 repeated buzz and reversals, T-372 trio activity, T-119 buzz peaks and tilt, #801 activity after long gaps: other tables or outcomes, all failed or retired. No test used one whale's acceleration burst at depth to predict another's on a common clock.

**Eligible counts.** Fresh bursts at zc >= 300 m per tag (whole valid record): 119a 118, 119b 108; 061b 82, 061c 110; 078a 124, 078b 45, 078c 125 (fewer before 16,316 s); 090a 99, 090b 87; 091a 112, 091b 97. Median eligible events at 41 wrong clocks by direction: 119 a->b 80, b->a 68; 061 b->c 45, c->b 71; 078 a->b 22, b->a 25, a->c 82, c->a 89, b->c 24, c->b 28 (rough 078c filter); 090 a->b 55, b->a 64; 091 a->b 75, b->a 62.

## D5 · Reversal following at depth: does a listener reverse its vertical direction within 30 s after its partner does?

**Question.** While both whales forage at 300 m or deeper, the partner reverses its vertical direction by at least 10 m. Does the listener complete a reversal of its own within 2-30 s more often than its own recent reversal rate predicts, compared with wrong clocks?

**Sound.** None tested. The predictor is a movement event, the partner's vertical reversal by pressure. The listener might perceive it through the partner's clicks, but this test does not separate channels.

**Caller.** Partner: the wearer of the other S06 tag, reversal from its own pressure record.

**Recipient.** The other S06 tag of the pair, at 300 m or deeper. Pairs, clock map, valid data and the 078c rule as in D1: 7 pairs, 14 directions, 5 dates.

**Behaviour.** A vertical reversal by the listener, confirmed when it has moved 10 m back from its extreme depth since its last reversal.

**Prediction time.** T = the partner's reversal confirmation second on the listener's clock (D1 map). Confirmation is causal (the partner has already moved 10 m back). Listener eligibility and baseline use only listener data before T.

**Horizon.** Any listener confirmation k with T+2 < k <= T+30 s.

**Unit.** Event = partner reversal x listener; pooled within date; the date is the unit, equal weight.

**Expected direction.** One-sided: mean excess (hit - e) higher at the true clock than at wrong clocks.

**Strongest rival.** Same prey school or tight formation makes reversals coincide; both whales in the same dive phase where reversals are frequent. The listener's local reversal rate in the 5 min before T removes its own dive phase and zig-zag rhythm; wrong clocks remove coincidences of the two rhythms. Cannot exclude reversals driven by shared prey.

**Who qualifies.** D1 definitions with 1-Hz depth P. Causal zigzag with h = 10 m on each tag's valid series: track hi and lo since the last confirmation and a direction state (initially unknown); at each second update hi and lo; if not ascending and hi - P[k] >= 10, confirm an upturn and set ascending; else if not descending and P[k] - lo >= 10, confirm a downturn and set descending; after a confirmation reset hi = lo = P[k]. Partner events: confirmations with partner P >= 300 m. Listener at T: P_L[floor T] >= 300 m; no listener confirmation in [T-30, T]; at 300 m or deeper for at least 150 of the seconds in [T-330, T-30); every time from T-330 to T+30 in valid data and obeying the 078c rule. Baseline: r = listener confirmations at 300 m or deeper in [T-330, T-30) / seconds at 300 m or deeper there; e = 1 - exp(-28 r).

**When to abstain.** Drop an event if the listener is shallower than 300 m, turned within the last 30 s, has fewer than 150 deep seconds in the baseline window, or breaks validity or 078c rules. A date qualifies with at least 20 events; S(s) needs 4 qualifying dates. No verdict if, at s = 0, fewer than 4 dates or 150 events qualify. D1 clock gate first.

**Score.** x = hit - e; m_d = mean x per date; S = mean of m_d over qualifying dates.

**Comparison.** For each s in common.WRONG (2,162), add s to the partner's confirmation times; listener untouched; eligibility and baselines recomputed. p = common.p_upper over finite S(s). Shifts of 2-20 min keep both whales in the same dive phase on many shifts while breaking second-scale alignment.

**Grouping and split.** Equal weight per date; leave-one-date-out p; linked units {119+091}, {078+090}, {061}; date-bootstrap interval; after scoring a descriptive profile of x by lag from -60 to +60 s in 10-s bins.

**Failure.** Holds (exploratory) only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, positive on more than half the dates). Retired if p > .05 and the declared plant (10% of eligible events made hits) reached p <= .05 in at least 80% of pretend clocks. Otherwise not shown; uninformative if power at .05 is below 0.5.

**Sensitivity.** Before scoring, on D1's 200 pretend clocks and seeds: set hit = 1 with probability f in {0.05, 0.10, 0.20}; power at .05 and .0017 and false alarms; commit. After scoring, no vote: h = 20 m; depth threshold 200 m; windows (2, 15] and (2, 60]; same-type reversals only; linked units.

**Seen before writing.** Structure only per S06 tag: hours at 300 m or deeper (2.1-5.9); steep pitch reversals (0-18 per tag, too rare, rejected); zigzag turning points at 300 m or deeper at 10 m and 20 m; heading turns of at least 90 degrees within 15 s at depth (0-104 per tag; compass doubts, rejected). No listener reversal aligned to any partner event. Earlier exposure as D1.

**Inputs and definitions.** <D>/S06 files as D1 (p only). Code: common.PAIRS, WRONG, p_upper, sensor_time, D1 clock map and RELEASE. Commands: OMP_NUM_THREADS=1 python -I experiments/thirty/partner_move.py <D> D5 --calibrate, then ... D5 --score.

**Closest earlier work.** Repeated buzz T-179 (buzzes against another whale's vertical reversal, Norway, retired). #527 (faster search clicks failed to predict reversal of the other whale's turn). Recipient turn T-13, local-turn, fourth-turn. Stillness and heard-call (rotation 0-8 s after codas). D4 here uses acceleration bursts on the same pairs. No test used one whale's vertical reversal at depth to predict another's on a common clock.

**Eligible counts.** Zigzag confirmations (h = 10 m) at 300 m or deeper over each valid record: 119a 99, 119b 102; 061b 71, 061c 72; 078a 133, 078b 49, 078c 105 (fewer before 16,316 s); 090a 89, 090b 86; 091a 87, 091b 85. With 20 m: 35-97 per tag. Cross-tag eligible counts not computed.

## D6 · Relay: does a listener leave the surface within 3 min after its partner comes back up?

**Question.** A tagged whale returns to the surface from a foraging dive while its companion has been at the surface for at least 60 s. Does the companion leave on its own dive within 10-190 s more often than its own surface age predicts, compared with wrong clocks? This tests staggered (relay) diving.

**Sound.** None tested. The predictor is a movement event, the partner's arrival at the surface by pressure. Its ascent is normally silent; any cue (blow, sight, a coda) is not separated.

**Caller.** Partner: the wearer of the other S06 tag, arrival from its own pressure record.

**Recipient.** The other S06 tag, at the surface. Pairs, clock map and directions as in D1: 7 pairs, 14 directions, 5 dates.

**Behaviour.** The listener's departure D_L from its current closed surface interval (D1).

**Prediction time.** T = the partner's arrival second U_P on the listener's clock (D1 map). Listener state, look-ahead rules (closed interval, D_L > T+10) and baseline as in D1.

**Horizon.** 10 < D_L - T <= 190 s.

**Unit.** Event = one partner arrival x one listener; pooled within date; date is the unit, equal weight.

**Expected direction.** One-sided: mean excess (hit - e) higher at the true clock than at wrong clocks. A relay predicts a positive value.

**Strongest rival.** (1) The listener leaves when its own surface time runs out and the two whales happen to have similar, phase-locked cycles. (2) The research boat approaches the newly surfaced partner and disturbs the listener. The surface-age baseline removes the listener's own schedule; wrong clocks break coincidental phase. Boat effects cannot be excluded (no boat log).

**Who qualifies.** D1 definitions, pairs, clock map, valid data and 078c rule. Partner event: an arrival U_P defined in the partner's valid data. Listener at T: at the surface (closed interval, P_L <= 10 m); a >= 60 s (the listener arrived at least 60 s before the partner); mean pitch over [T-5, T) at least -30 degrees; D_L > T+10. Baseline e = k/n from the listener's other closed intervals, n = #{L > a+10}, k = #{a+10 < L <= a+190}; n >= 3.

**When to abstain.** As D1 with W = 190: drop an event if an interval end is undefined, the interval is open, n < 3, or the 078c rule is broken; 078b as listener always abstains. A date qualifies with at least 3 events; S(s) needs 3 qualifying dates. No verdict if, at s = 0, fewer than 3 dates or 15 events qualify. D1 clock gate first.

**Score.** x = hit - e, hit = 1 if 10 < D_L - T <= 190; m_d = mean x per date; S = mean of m_d over qualifying dates.

**Comparison.** For each s in common.WRONG (2,162), add s to the partner's arrival times; listener untouched; eligibility and baselines recomputed. p = common.p_upper over finite S(s).

**Grouping and split.** As D1: equal weight per date, leave-one-date-out p, linked units, date-bootstrap interval, full event list. Shares listener departures with D1 and D2; if D1 and D6 both pass, they are reported together as coupling of the two whales' dive cycles, not as two discoveries.

**Failure.** Holds (exploratory) only under the thirty-test rule (Holm over 30 at .05, every leave-one-date-out p <= .05, positive on more than half the dates). Retired if p > .05 and the declared plant (f = 0.5) reached p <= .05 in at least 80% of pretend clocks. Otherwise not shown; uninformative if power at .05 is below 0.5.

**Sensitivity.** Before scoring, on D1's 200 pretend clocks and seeds: with probability f in {0.25, 0.5} set D_L = T + U(30, 180) whenever D_L - T > 190; baselines unchanged. Power at .05 and .0017 and false alarms; commit. After scoring, no vote: windows (10, 100] and (10, 300]; listener age at least 120 s; 10 m arrival threshold; linked units.

**Seen before writing.** Structure only, as D1 (departures, arrivals, closed intervals and durations per tag, coverage overlaps). No listener departure aligned to any partner arrival at any clock.

**Inputs and definitions.** As D1. Commands: OMP_NUM_THREADS=1 python -I experiments/thirty/partner_move.py <D> D6 --calibrate, then ... D6 --score.

**Closest earlier work.** No relay or staggered-diving test in LOG.md or the theories. #373 (dive rhythm against rotated days, Norway, inconclusive). Calf-stay T-332, dive windows and one-minute departure (#2), paired descent #14. A4 here tests relay at depth with clicks on seven dates.

**Eligible counts.** Partner arrivals in valid S06: 119a 8, 119b 7; 061b 8, 061c 7; 078a 7, 078b 2, 078c 9 (about 3 before 16,316 s); 090a 7, 090b 6; 091a 9, 091b 7. Listener closed intervals and overlaps as D1. Cross-tag eligible counts not computed.

## E1 · Block-wise clock check of the click file against the motion sensors on 24 Dominica tags

**Question.** Do S429C click times and the S06 sensor record keep one clock through each recording? 091a changes at 6,432 s. Does any other tag change its offset part-way? Earlier checks fitted one lag per whole tag (click_clock.py) and scanned only the sensor record for depth steps (--missing).

**Sound.** The wearer's own echolocation clicks, used only as a timing marker: the last click before and the first after a pause of 4-30 s (click_clock.curves(): next_click.usual() clicks, median of the 10 gaps before and after below 1.6 s, S06 depth above 200 m, 100 s < t < sensor end - 140 s).

**Caller.** The tag wearer (its own clicks).

**Recipient.** None. A recorder-clock source check protecting every test that joins clicks with codas or movement (B, C, D).

**Behaviour.** Movement around each pause edge: click_clock.movement() (log |diff(A)|, 1-s running mean at 10 Hz) from 60 s before to 60 s after the edge; used only to place the click clock against the sensor clock.

**Prediction time.** Each pause edge on the raw click-file clock (no sensor_time correction, since the correction is what is tested). Lag searched from -20 to +20 s in 0.1-s steps; positive = movement late.

**Horizon.** +-60 s of movement around each edge; lags compared between consecutive 7,200-s blocks.

**Unit.** Pause edge, aggregated into the mean curve of a 2-h block; decision per tag, reported with its date. Tags of one date are separate recorders.

**Expected direction.** Expected: no adjacent pair of blocks differs by 6 s or more (one clock per tag apart from 091a). S tested upward (larger step) against a within-tag permutation null.

**Strongest rival.** A change of foraging style between blocks could move the best lag without a clock fault. Fixed reference curve from other tags; step threshold 6 s (twice the +-3 s whole-tag precision); permutation null keeps the tag's noise; both block lags inside +-19 s. A flagged boundary is checked with click_clock.lasting() for an S06 depth step within +-600 s and with S19A REC file changes (no vote). Cannot see a skip shorter than about 6 s or one inside a block with few pauses (see plants). Click-file depth z against S06 cannot replace this: z on 091a is read from the sensor at the uncorrected click time, so it shows no step.

**Who qualifies.** Tags with S06 and S429C clicks: sw14_106a, 106b, 114a, 114b, 119a, 119b; sw15_061a, 061b, 061c, 078a, 078b, 078c, 085a, 090a, 090b, 090c, 091a, 091b, 097a, 100a, 100b; sw16_103a, 115b, 133a (24). sw16_134a excluded (its S429C depths do not match S06). Blocks of 7,200 s from the tag's first click; a pause belongs to the block holding its last click before the gap; a block with fewer than 20 pauses merges into the previous one (or the next, if first). Pauses within 30 s of 6,432 s on 091a and 16,346.25 s on 078c dropped (near_skip). Controls: 091a (positive) and 078c (negative) split at their skip. 21 tags scored (24 minus 115b, 091a, 078c).

**When to abstain.** A tag with fewer than 2 blocks of at least 20 pauses is not scored (115b). A tag is 'insensitive' if a planted 12-s step is detected in fewer than 80% of tries; its result is reported but not counted as clean. The scan abstains if 091a is not flagged with a step of -11.23 +- 4 s.

**Score.** Per block, the mean start and end curves; lag_b = argmax over -20..+20 s of click_clock.match(block mean, reference); reference for tag k = mean of the whole-record mean curves of all other eligible tags except 091a and 078c. S = max over adjacent blocks of |lag_(b+1) - lag_b|. Flag if S >= 6.0 s, permutation p <= .002 (.05/21) and both lags inside +-19 s. PRIMARY: number of the 21 scored tags flagged. No vote: persistence, whole-record lag with 999 bootstrap resamples, controls. Secondary on identity (no vote): median |z - p| between S06 sw16_134a and the lists sw16_134a and sw16_134ad at lag 0 and the best lag within +-60 s; the list under 2 m over at least 80% of its clicks is the Dominica 134a.

**Comparison.** Within-tag reassignment, 999 draws per tag: pauses randomly reassigned to blocks keeping block sizes; S recomputed. p_tag = (1 + #{S_null >= S}) / 1000.

**Grouping and split.** One decision per tag, no pooling; tabulated by date (13 dates). Test-level p for Holm: min(1, 21 x min p_tag). Leave-one-date-out: the count without each date. A flagged change must be a step, not a drift (the two blocks before the step agree within 3 s when available, else 'drift').

**Failure.** 'One clock per tag apart from 091a' fails if at least 1 scored tag is flagged (a new clock fault), or if 078c shows |step| >= 6 s across 16,346 s (contradicting that clicks and sensors skip together there). Zero flags with the positive control detected: the claim holds for steps of 6 s or more at the measured sensitivity.

**Sensitivity.** Before any real block lag, on synthetic data only: per tag, the reference curve at the tag's real pause edges at lag 0 plus noise windows (1,201 samples) from the tag's own movement at least 120 s from any pause edge; plant steps of 6, 9 or 12 s from a random pause onward, 100 tries per size and tag; 100 tries without a step (false alarms, at most 1% expected). Detection rate and location error per tag and size; commit and push before scoring.

**Seen before writing.** Structure only: all 150 S429C tags (names, counts, spans, gap shares, z NaN share and maximum); S06 durations and fs; eligible pauses per tag and per 2-h block (4,423 in all); pauses before and after the skips (091a 27/190, 078c 89/151). Known from #429: whole-tag lags (20 of 21 within 3 s, 061a 7.1 s, 091a -12.4 s) and the S06 depth-step scan (only 091a and 078c). No block lag, curve or match computed.

**Inputs and definitions.** <D>/CUE/clall.txt (S429C) via common.clicks(); <D>/S06/*prh*.mat v2 (hashes in <D>/S06.sha256 and experiments/heard-call.sha256) via click_clock.movement(); click_clock.py (curves, match, lasting); next_click.usual; common.SKIPS and near_skip. Commands: OMP_NUM_THREADS=1 python -I experiments/thirty/e1_blocks.py <D> --calibrate, then --score; one S06 file at a time, in chunks of tags if needed.

**Closest earlier work.** click_clock.py whole-tag check and --missing scan in #429 (next-click.md#a-clock-that-is-11-seconds-off) and the blind recount. Same recordings, so a finer re-check, not a replication.

**Eligible counts.** Eligible pauses (blocks of at least 20 before merging): 106a 178 (3), 106b 186 (4); 114a 163 (4), 114b 230 (3); 119a 247 (4), 119b 145 (3); 061a 126 (2), 061b 184 (4), 061c 158 (3); 078a 257 (4), 078b 79 (2), 078c 241 (control, 89 before and 151 after); 085a 176 (4); 090a 242 (5), 090b 209 (5), 090c 193 (4); 091a 217 (control, 27 before and 190 after), 091b 252 (3); 097a 204 (3); 100a 94 (2), 100b 202 (4); 103a 221 (3); 115b 38 (1, not eligible); 133a 181 (3). 21 scored tags plus 2 controls on 13 dates.

## E2 · Shared clicks on same-date tag pairs that have no clock yet

**Question.** Does the click file list the same clicks for two tags beyond the eight dates in PAIRS? If so, do these runs give new click-level clocks (new paired dates for listener tests), and are the shared stretches mis-assigned neighbour clicks or copied rows?

**Sound.** Runs of 8 consecutive inter-click gaps that both lists repeat to within 4 ms (next_click_after.clocks() rule: all clicks, every gap 0.2-3 s, standard deviation of the 8 gaps above 4 ms).

**Caller.** Unknown: whichever whale made the clicks listed on both tags.

**Recipient.** The other tag's recorder, not a whale. A recorder hearing a sound does not show its wearer heard it.

**Behaviour.** None (source check).

**Prediction time.** Not applicable; offsets searched over the full joint range.

**Horizon.** Whole recording.

**Unit.** Tag pair; each date one encounter for reporting.

**Expected direction.** Expected: at least one candidate two-whale pair has a shared-run cluster larger than every decoy. One-sided upward against decoys.

**Strongest rival.** (1) Chance matches of similar regular trains: cross-date decoys keep annotation families, rhythms and list lengths but cannot share a sound. (2) Two tags on one whale (248a/b double deployment; 253b/c listed as a retag in S164F): one-whale rule. (3) Travel time spreads offsets by up to about 2.5 s (241a/b): 4-s cluster window.

**Who qualifies.** All pairs within a date code: pm10_222 a/b; pm10_228 a/b; pm13_061 a/b; sw02_238 a/b; sw02_239 a/b; sw02_240 a/c; sw02_254 a/b, a/c, b/c; sw03_165 a/b; sw03_197 a/b; sw03_206 a/c; sw03_249 a/b, a/c, b/c; sw03_253 a/b, a/c, b/c; sw14_106 a/b; sw14_114 a/b; sw15_100 a/b; sw16_134 a/b, a/ad, b/ad; sw19_253 b/c; sw19_255 b/c; sw19_259 a/b. 27 pairs on 19 date codes. Excluded: the 13 PAIRS, 061a and 090c (scanned in #429), sw05_199, sw17_182, sw17_186 (E4). Controls: sw19_248a/b must be found and classed as one whale; the 11 PAIRS with their own runs must be found again within 0.1 s of EXACT (078a/d and 078b/d are chained, left out). Note: the sw16_134a and 134b lists list buzzes (gaps under 0.2 s .77 and .60) while 134ad does not (.001), so a/ad and b/ad may join different deployments; scanning them is harmless.

**When to abstain.** A pair abstains if either tag has fewer than 500 run vectors (none do; smallest sw03_249b 989). The test is void if any control fails.

**Score.** Run vectors on raw click times; every b run within 4 ms of each a run via cKDTree.query_ball_point(p=inf, r=0.004). Offsets o = t_a - t_b (PAIRS convention). C1 = most offsets in any 4-s window; offset_hat = its median; C2 = the largest count in a window centred more than 10 s from offset_hat. A pair HAS A CLOCK if C1 >= 20, C1 exceeds every decoy C1 (p <= .001) and C1 >= 3 x C2. One-whale rule: at offset_hat, in minutes where both lists have at least 30 clicks, if more than half have over 90% of a's clicks matched by b within 3 ms (next_click_after.share), the pair is one whale (reported, not counted). PRIMARY: number of the 27 candidate pairs with a clock that are two whales. No-vote secondaries: (i) copied rows vs mis-assigned clicks by |z_a - z_b| of shared clicks (> half within 0.05 m = copied rows); (ii) offset_hat against S19A TagOnTime differences (106a/b 12,898 s, 114a/b 4,286 s, 100a/b 2,751 s): within 2 s, within 2 s of a whole number of hours, neither; (iii) coda clock for 100a/b (and 106a/b if both have codas in the joint span) from coda pairs with equal nClicks >= 4 and ICIs within 2 ms, largest 1-s cluster of at least 5; (iv) number and length of shared stretches.

**Comparison.** 999 cross-date decoy pairs, two tags from different date codes among this test's and E4's tags, stratified by era family of a randomly chosen candidate pair (2001-2003; 2005-2013 incl. pm10/pm13; 2014-2016; 2017-2021). C1 over all offsets. p = (1 + #{decoy C1 >= C1}) / 1000.

**Grouping and split.** One decision per pair; dates with at least one new clock counted. Leave-one-date-out: the count without each date. Test-level p for Holm: the smallest pair p (at least .001). Shared stretches reported with times so later listener tests can mask them by 30 s.

**Failure.** Fails if no candidate two-whale pair has a clock (shared stretches confined to the PAIRS dates). Void if a control fails.

**Sensitivity.** Before scoring, on decoys only: copy 30, 60, 120 or 300 s of decoy tag x's clicks into decoy tag y at a random offset with Gaussian jitter (sd 0.5 ms); 100 tries per length; rate of declared clocks and error of offset_hat; commit before scoring.

**Seen before writing.** Structure only: tag lists by date code, click counts, spans, gap shares for all 150 tags; run-vector counts; span overlaps under S19A TagOnTime offsets. While listing TagOnTime it was compared with measured PAIRS (119a/b 1,870 vs 1,870.17; 090a/b differs by 3,599.72 s; 078a/c by 3,599.16 s; 078b/c by -59.62 s; 091a/b 2,010): S19A start times can be off by an hour or a minute (exploratory; shaped secondary (ii), not looked at on 106, 114, 100). Analyses joining tags by TagOnTime (e.g. experiments/offbeat.py) should be checked; not done here. No cross-tag match on any candidate pair. Critic: confirmed all 27 candidate pairs exist in S429C and the 134 list shares.

**Inputs and definitions.** <D>/CUE/clall.txt via common.clicks(); <D>/S19A/retag.csv (TagOnTime, codas via common.codas); experiments/next_click_after.py (clocks rule, share); next_click.shared; common.PAIRS; scipy.spatial.cKDTree. Commands: OMP_NUM_THREADS=1 python -I experiments/thirty/e2_shared.py <D> --decoys 0:150 (repeat in chunks of 150 up to 999, each under 1 min), then --calibrate, then --score.

**Closest earlier work.** #429 GROUPS scan (next_click_after.py) on 9 date codes found the 13 PAIRS; shared stretches on all eight paired dates (next-click.md#the-false-discovery). T-95 identified 248a/b as one whale (two-tags.md). None scanned the other 19 date codes.

**Eligible counts.** Run vectors (8-gap) per tag: pm10_222 a/b 16,420/26,683; pm10_228 a/b 45,851/35,479; pm13_061 a/b 14,034/13,271; sw02_238 a/b 16,112/8,267; sw02_239 a/b 50,111/3,791; sw02_240 a/c 2,902/19,754; sw02_254 a/b/c 44,940/32,649/40,727; sw03_165 a/b 44,919/72,771; sw03_197 a/b 5,151/3,298; sw03_206 a/c 14,142/8,278; sw03_249 a/b/c 5,854/989/26,882; sw03_253 a/b/c 21,495/37,927/18,195; sw14_106 a/b 21,030/24,594; sw14_114 a/b 22,654/27,973; sw15_100 a/b 9,787/24,643; sw16_134 a/b/ad 8,894/36,514/14,489; sw19_253 b/c 24,517/45,944; sw19_255 b/c 35,686/19,997; sw19_259 a/b 15,655/49,750. Control sw19_248 a/b 25,483/57,807.

## E3 · How long is the 078c skip? Recovering the 19 March 2015 clocks

**Question.** How many seconds L did 078c lose at 16,346 s? Do three routes through 078d agree on L? If they do, 078a and 078b can be joined with 078d and with 078c after the skip, recovering most of the 19 March pairs at click level.

**Sound.** Runs of 8 gaps repeated by two lists to within 4 ms (E2 rule), offsets searched near the chained clocks.

**Caller.** Unknown: whichever whale's clicks appear on both lists.

**Recipient.** The other tag's recorder (source check).

**Behaviour.** None (source and timing check).

**Prediction time.** Not applicable. Route 1 uses only 078c clicks before 16,316.25 s.

**Horizon.** The whole joint span of each route.

**Unit.** Matched run, pooled over three routes of one date. The routes are views of one encounter, so their agreement is a consistency check, not a replication.

**Expected direction.** Expected: a significant cluster at L between 8 and 18 s (sensor fits 9-15 s, recount 10-17 s). L > 0 means the click file lost the seconds too.

**Strongest rival.** (1) A chance cluster near the chained clocks: 2,162 wrong clocks. (2) Error in the coda clocks 078a/c (2,466.84 s) and 078b/c (1,242.62 s), about +-0.1 s; route 1 does not use them, so route 1 against routes 2 and 3 tests them. (3) An unknown skip on 078d (no S06) would split route 2 into two clusters; all clusters with p <= .01 reported. (4) Travel time inside a shared stretch: 0.5-s window and per-route medians.

**Who qualifies.** Route R1: 078c clicks before 16,316.25 s against all 078d clicks, base 586.55 s. R2: 078a against 078d, base 3,053.39 s (chained, L = 0). R3: 078b against 078d, base 1,829.17 s. Model: before the skip t_c = t_d + 586.55 + L, so t_a = t_d + 3,053.39 + L and t_b = t_d + 1,829.17 + L. Per matched run L = (t_x - t_d) - base, kept if -5 <= L <= 25 s. 30 s around the 078c skip excluded; no other masks (shared runs are the signal).

**When to abstain.** Abstain if the pooled p > .001: the skip stays unmeasured and 078d stays unjoined with 078a/b. A route gives its own estimate only with at least 3 runs in the winning window.

**Score.** Matched runs as in E2 per route. PRIMARY: C = the largest number of matched runs, pooled over routes, whose L falls in any 0.5-s window within [-5, 25] s; L_hat = median L there; route estimates L_r = route medians inside the window. If it holds: 078a/d 3,053.39 + L_hat, 078b/d 1,829.17 + L_hat, 078a/c after the skip 2,466.84 + L_hat, 078b/c after the skip 1,242.62 + L_hat. Also run count and time span per route and whether all runs come from one stretch shorter than 60 s.

**Comparison.** 2,162 wrong clocks (common.WRONG): for each w recompute C with L = (t_x - t_d) - base - w within [-5, 25] s, the same w on all routes. p = (1 + #{C_w >= C}) / 2163.

**Grouping and split.** One date, no weighting. Routes reported separately; leave-one-route-out L_hat and p. Test-level p for Holm: the pooled p.

**Failure.** Fails if p <= .001 and either L_hat lies outside [8, 18] s or two routes with at least 3 runs disagree by more than 0.2 s. Holds if p <= .001, L_hat in [8, 18] and routes agree within 0.2 s.

**Sensitivity.** Before scoring, on wrong-clock windows only: copy 8, 16 or 32 consecutive pre-skip 078c clicks into 078d at L = 13 s plus a wrong clock w, jitter sd 0.5 ms; 100 tries per size; detection at p <= .001 and error of L_hat. No-vote variant: runs of 6 gaps at 3 ms. Commit before scoring.

**Seen before writing.** Counts of 078a/b/c/d clicks and run vectors and span overlaps under the chained clocks for L = -5, 9, 17, 25 s (no matching). Known from #429: the GROUPS scan found no clock among 078a, b, c from runs; EXACT 078a/d and 078b/d are chained across the skip; no other offset collected more than 7 runs in that nearest-match scan, so C may be small; the guessed 11.23-s repair was withdrawn (28d2ca8e). S19A has no codas on 078a/b after the skip.

**Inputs and definitions.** <D>/CUE/clall.txt via common.clicks(); common.PAIRS / next_click.EXACT; common.SKIP_078C; common.WRONG; scipy cKDTree. Commands: OMP_NUM_THREADS=1 python -I experiments/thirty/e3_skip.py <D> --calibrate, then --score.

**Closest earlier work.** next-click.md#078c-skips-too-and-that-touched-this-test (9-15 s by fits, 10-17 s by recount; five 19 March pairs partly on a wrong clock). First direct measurement from shared sound.

**Eligible counts.** 2015-03-19, one date. 078c before the skip: 11,699 clicks, 10,586 run vectors, span about 2.4 h up to 16,316 s (the start of the span, a click time, withheld on 22 December 2026 after the [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/429#pullrequestreview-6453440371); the frozen wording stays in this file's history). 078a 30,035 run vectors; 078b 11,117; 078d 89,744. Overlap with 078d under the model: R1 about 2.4 h, R2 about 7.2 h, R3 about 2.5 h (rounded on 22 December 2026, since R1 and the skip time gave the withheld start).

## E4 · Do shared clicks confirm the Norway deployment clocks used by earlier tests?

**Question.** The relative clocks of sw05_199a/b/c (18 July 2005), sw17_182a/b (1 July 2017) and sw17_186a/b (5 July 2017) come from attachment times plus the T-148 shifts (experiments/pursuit_origins.py, S95T/S101T). At least ten earlier tests used them, some with 5-s windows (T-246). Does the click file confirm them to within seconds?

**Sound.** Runs of 8 gaps repeated by two lists to within 4 ms (E2 rule).

**Caller.** Unknown: whichever whale's clicks appear on both lists.

**Recipient.** The other tag's recorder (source check).

**Behaviour.** None (timing check of a popular clock).

**Prediction time.** Not applicable; full-range offset search.

**Horizon.** Whole recording.

**Unit.** Tag pair; the date (encounter) is the unit of the verdict.

**Expected direction.** Expected: on every date with a shared-click cluster, the published offset lies within 3 s of the shared-run offsets (0 contradicted dates).

**Strongest rival.** (1) Travel time (about 0.67 s per km; Norwegian pairs were often kilometres apart): up to 3 s counted consistent, and Delta_min uses the nearest single run so opposite copying directions bracket the clock. (2) Chance clusters: the E2 decoys. (3) A different S429C time origin: a discrepancy equal for every pair of one date points to it, and it would still matter for any join of S429C with S101B.

**Who qualifies.** Published offsets (seconds to add to the second tag to get the first tag's clock = (attach_b + shift_b) - (attach_a + shift_a)): 199a/b 5,848; 199a/c 13,885; 199b/c 8,037; 182a/b 1,283; 186a/b 21,907 (critic re-derived all five from pursuit_origins.CLOCKS). All five pairs scanned over the full offset range. Buzz gaps under 0.2 s cannot form runs.

**When to abstain.** A date abstains if none of its pairs has a clock under the E2 rule. The whole test abstains if all three dates abstain (clocks stay unverified at seconds level).

**Score.** E2 machinery with the same 999 decoys. For each pair with a clock: Delta = offset_hat - published; Delta_min = distance from the published offset to the nearest single matched-run offset inside the C1 window. The pair with the largest C1 decides its date: CONSISTENT if |Delta_min| <= 3 s, UNDECIDED if 3 < |Delta_min| <= 6 s, CONTRADICTED if > 6 s. PRIMARY: number of contradicted dates (of 3). Reported: Delta, Delta_min, offsets of every shared stretch (spread, drift), whether Delta is equal for all three 2005 pairs.

**Comparison.** Detection: the 999 cross-date decoys of E2, p = (1 + #{decoy C1 >= C1}) / 1000. For 2005, no-vote check: matched runs within +-3 s of the published offset against the same count at the 2,162 wrong clocks, p = (1 + #>=) / 2163.

**Grouping and split.** Three dates as units, each once. Leave-one-date-out: the count without each date. Test-level p for Holm: the smallest detection p among dates.

**Failure.** Fails if at least 1 date is contradicted; tests on that date with windows under about 60 s then need rechecking (T-246, T-236, T-123, T-127). Holds on a date if consistent.

**Sensitivity.** Before scoring, on decoys: the E2 plants, plus plants at a known offset to measure the error of Delta_min (60 s of clicks with a planted delay drift up to 2 s), 100 tries. Commit before scoring.

**Seen before writing.** Only the published attachment times and shifts (pursuit_origins.py), click spans and run-vector counts per tag, and overlaps under the published offsets. No cross-tag matching. Known: Norwegian pairs were often kilometres apart, so abstention is a real risk.

**Inputs and definitions.** <D>/CUE/clall.txt via common.clicks(); published clocks copied as constants from experiments/pursuit_origins.py CLOCKS; decoys and matching as E2. Command: OMP_NUM_THREADS=1 python -I experiments/thirty/e2_shared.py <D> --score --norway (reuses the E2 decoys).

**Closest earlier work.** T-148 recording origins (182a: 141/141 covered starts on the recorded clock), #157 (a common two-hour shift on 2005), experiments/buzz_clock_check.py (minute agreement cannot establish precise synchronization), T-246 buzz-ends (5-s windows on these dates).

**Eligible counts.** 2005-07-18: 199a/b overlap 1,279 s (run vectors 6,057 and 18,368); 199a/c 0 s under the published clock (still scanned); 199b/c 34,781 s (18,368 and 18,136). 2017-07-01: 182a/b 44,683 s (43,283 and 32,805). 2017-07-05: 186a/b 45,456 s (49,669 and 30,009). 5 pairs on 3 dates.

## E5 · Two tags on one whale: is a pause in a click list a pause by the whale?

**Question.** sw19_248a and sw19_248b are a double deployment on one sperm whale, so each click list is a separate record of the same click train. How often does a 5-60 s pause in one list contain regular clicking in the other? Earlier and planned tests use list pauses as listener outcomes (next-click pause test; A2, A3, B1). Missing annotation is not silence.

**Sound.** The same whale's echolocation clicks listed on two tags (usual() clicks, buzz clicks dropped).

**Caller.** The one whale wearing both tags.

**Recipient.** None. The second tag is a second recorder of the same whale; a check of the outcome measure.

**Behaviour.** Pausing: a 5-60 s gap in a click list.

**Prediction time.** The start of each eligible pause in one list.

**Horizon.** The pause itself (5-60 s), 0.5 s trimmed at each end.

**Unit.** Pause, grouped into dives for uncertainty (dive = a 248a clicking bout separated by at least 300 s without clicks; a 248b pause goes to the 248a bout containing it on the common clock).

**Expected direction.** Expected F <= 5% (list pauses are real). One-sided test for the counterexample F > 5%.

**Strongest rival.** (1) Different annotation policies: 248b lists buzzes (2,875 runs of gaps under 0.2 s; gap share .72), 248a few (151; .08), so approach clicks before a buzz may be listed on one tag only; no-vote F_ex excludes pauses within 10 s of a buzz (at least 10 consecutive gaps under 0.2 s) on either list. (2) Foreign clicks filling a real pause: report the share of filling clicks also listed within 5 ms in the pausing tag's raw list. (3) A wrong clock between the two tags would fake fills: the true-clock fill rate must be below the first percentile of wrong-clock fills.

**Who qualifies.** Clock: offset from the E2 rule on 248a/b (8-gap runs, 4-s window median), refined per 30-min window as the median offset of matched runs (at least 5 runs), interpolated linearly elsewhere. Pause in list X (usual clicks): gap 5 <= g <= 60 s; the three gaps before have a median of 0.25-1.5 s, each within 30% of it (next_click.steady); the three after have a median of 0.25-1.5 s; listed depth above 100 m at the click starting the pause; both ends at least 60 s inside the other list's span; not within 30 s of a gap over 300 s in the other list. FILLED = the other list has at least 3 usual clicks inside (start + 0.5, end - 0.5) forming at least 2 gaps of 0.25-1.5 s.

**When to abstain.** Abstain if fewer than 100 eligible pauses or 10 dives remain, or if the true-clock fill rate is not below the first percentile of wrong-clock fills (clock invalid).

**Score.** PRIMARY: F = (filled pauses of 248a + of 248b) / (eligible pauses of 248a + 248b). No-vote: F per direction; F_ex; click-level completeness (share of each list's usual clicks with a click of the other within 5 ms); clock drift (slope of the 30-min offsets in ms per hour with a dive-bootstrap CI; any step of 20 ms or more), which bounds how far a clock fixed at one time of day can move between two recorders (PAIRS of 140, 215, 078c/d).

**Comparison.** Clock validity: F at the 2,162 wrong clocks (common.WRONG on the other list). Counterexample p: 9,999 bootstrap resamples of dives; p = share of resamples with F <= 0.05.

**Grouping and split.** One whale, one date; the dive is the resampling unit. Leave-one-dive-out range of F. Test-level p for Holm: the bootstrap p.

**Failure.** 'List pauses are real' fails (counterexample) if F > 5% with bootstrap p <= .05; holds if the 95% upper bound of F is at most 5%; otherwise undecided. Generalising needs other double deployments (e.g. 250a/b, not in S429C as a pair).

**Sensitivity.** Before looking at 248b at all: use 248a's usual list as a stand-in second list; delete random stretches so that k% of eligible pauses gain a fill-free twin (k = 2, 5, 10, 20), 0.5-ms jitter, 100 tries per k; the estimator must recover k within +-2 points. Commit before scoring.

**Seen before writing.** Counts only: usual clicks per list (248a 29,349; 248b 70,438), eligible pauses before the span rule (337 and 621), runs of buzz gaps (151 and 2,875), spans. The offset between the two tags was not computed. Known from T-95: minute buzz labels agree 558/558. Critic: confirmed the gap shares (.08 and .72).

**Inputs and definitions.** <D>/CUE/clall.txt via common.clicks() for sw19_248a/b; next_click.usual and steady; E2 matching for the clock; common.WRONG. Commands: OMP_NUM_THREADS=1 python -I experiments/thirty/e5_onewhale.py <D> --calibrate, then --score.

**Closest earlier work.** theories/failed/two-tags.md (T-95). #554 (two tags on one whale agree on all 30 ascents but disagree on one exit) and #645 (two tags on one whale need at least 383 starts for 369 and 364 marked minutes), minute or dive scale. #1045 (a missed click creating a false pause across microphones, S09 array). The next-click pause measure (#429). No earlier test measured click-list completeness at pause scale from two recorders on one animal.

**Eligible counts.** One date code (sw19_248, Norway 2019, one whale). 248a 337 candidate pauses, 248b 621, 958 before the joint-span rule. Dives to be counted from 248a bouts.

## E6 · Does the listener's click lean toward one position in the partner's rhythm on new paired dates?

**Question.** In #429 the listener's clicks leaned toward one position in the partner's click rhythm on the four old dates (p .005-.02 in the recount), not on the four new ones, and the frozen score failed (p .24; .028 without the Azores on measured clocks); the page said this needs new dates. On paired dates newly clocked by E2 or E4, does the lean appear beyond what minute-scale pace similarity gives?

**Sound.** The partner's echolocation clicks: the phase at which the listener's click falls in the partner's last arrived gap, arrival delays -2 to +4 s in 1-s steps (next_click.timing with place=True).

**Caller.** The partner tag's wearer (its own list).

**Recipient.** The other tag's wearer.

**Behaviour.** The timing (phase) of the recipient's echolocation clicks relative to the partner's rhythm.

**Prediction time.** Each eligible listener click (next_click.listener: steady pace, next gap under 1.5 times the usual gap), using only partner clicks that arrived at most 1.5 s earlier.

**Horizon.** The listener's next click.

**Unit.** Listener click -> minute statistic -> direction -> date; dates weigh equally.

**Expected direction.** Upward: listener clicks gather at one phase more than with near-wrong clocks.

**Strongest rival.** (1) Minute-scale pace similarity (in #429 clocks wrong by 10-110 s scored as high): primary null = clocks wrong by only 10-110 s, which keeps that similarity and scrambles phase. (2) Mutual rhythm not caused by hearing: reverse control against the partner's NEXT click (not yet arrived). (3) Shared clicks: masked by 30 s with setup(exact=True). (4) Clock errors: only shared-click clocks qualify.

**Who qualifies.** Pairs that E2 found to have a clock and classed as two whales, and E4 Norway pairs with a shared-click clock, using offset_hat. Both directions. Excluded: the eight next-click dates, 248a/b, any one-whale pair. Masks: shared clicks and known skips +-30 s. A direction is eligible with at least 1,000 listener-eligible clicks inside the joint span after masks.

**When to abstain.** Abstain if fewer than 2 dates have an eligible direction (0 until E2 and E4 report clocks).

**Score.** next_click.measures(pairs, ear, clicks, lags=np.arange(-2., 5))['position'] per direction; z = (value - mean of that direction's near-wrong null) / its sd; mean over directions within a date, then over dates (next_click.pool). PRIMARY: this pooled z. Reverse control: same pipeline with k replaced by the first partner click after (t - shift - lag), phase within that click's gap, 'until' under 1.5 s. No-vote: the same score against the 2,162 far-wrong clocks.

**Comparison.** 2,002 near-wrong clocks s = +-10.0 to +-110.0 s in 0.1-s steps, applied to all pairs at once. p = (1 + #{pooled null >= observed}) / 2003.

**Grouping and split.** Date as the unit, equal weight. Leave-one-date-out p; direction per date. Holds only under the thirty-test rule (Holm, every leave-one-date-out p <= .05, positive on more than half the eligible dates).

**Failure.** Fails if p > .05, if the pooled reverse z is at least the forward z, or if the effect is positive on half the dates or fewer.

**Sensitivity.** Before scoring, at a far-wrong clock (true + 600 s) per eligible pair: move q = 5%, 10% or 20% of listener clicks to a fixed phase (random per pair) of the partner's last arrived gap plus a 0.85-s delay, then score against that clock's own near-wrong null; 40 tries per q; pass rate (p <= .05) and false passes at q = 0. Commit before scoring.

**Seen before writing.** Only listener-eligible click counts per candidate tag (whole records) and the #429 position results named in the question. Eligible pairs depend on E2 and E4, not yet scored.

**Inputs and definitions.** <D>/CUE/clall.txt via common.clicks(); next_click.py (usual, listener, partner, timing, setup, measures, pool); clocks from E2 and E4 outputs; common.WRONG for the secondary. Commands: OMP_NUM_THREADS=1 python -I experiments/thirty/e6_position.py <D> --calibrate, then --score, in chunks of null shifts.

**Closest earlier work.** theories/failed/next-click.md measure 4 (position) and 'What would reopen it'; the near-wrong-clock observation and the four-old/four-new split come from the same page.

**Eligible counts.** Listener-eligible clicks per tag (whole record): pm10_222 a 16,369 / b 25,835; pm10_228 a 45,729 / b 29,670; pm13_061 a 14,172 / b 12,183; sw02_238 a 16,774 / b 8,475; sw02_239 a 50,354 / b 3,876; sw02_240 a 2,842 / c 19,238; sw02_254 a 45,459 / b 33,092 / c 41,843; sw03_165 a 44,853 / b 73,935; sw03_197 a 5,333 / b 3,385; sw03_206 a 14,345 / c 8,320; sw03_249 a 5,983 / b 1,001 / c 26,960; sw03_253 a 20,991 / b 37,426 / c 17,886; sw05_199 a 6,128 / b 18,969 / c 18,848; sw14_106 a 21,432 / b 25,969; sw14_114 a 24,357 / b 27,323; sw15_100 a 9,988 / b 26,244; sw16_134 a 8,719 / b 37,274 / ad 14,523; sw17_182 a 43,720 / b 33,307; sw17_186 a 51,165 / b 30,690; sw19_253 b 25,718 / c 48,043; sw19_255 b 38,030 / c 20,579; sw19_259 a 16,347 / b 51,748. Eligible dates 0 until E2 and E4 report clocks.
