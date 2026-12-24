# How much of the ten-minute excess is still ahead when the pause is known?

2026-12-23 · @ormeilu with Codex · exploratory audit. Closest is
[T-1328](../../theories/current/silence-or-schedule.md). On its **same nine near dates**
below, an excess of deep B endings *still ahead* after eight minutes without
usual A marks, larger than when A keeps its start but takes another of its
own durations, would separate usable warning time from retrospective alignment
with a shared dive schedule.

[T-1229](../../theories/current/companion-stop.md) explicitly warns that the
stop is known later. Neither paper claims a live forecast. I have seen their
published results (including 24 links, 13 after vs 8.82, and examples of
rounded durations in the output), T-1338's attribution check, the pressure
results of T-1434 and open [#1274](https://github.com/DenisSergeevitch/whales2human/pull/1274)
(three minutes, then ten **more**) and [#1635](https://github.com/DenisSergeevitch/whales2human/pull/1635)
(a short interruption and a rise). Here keep the original deadline, apportion
the original observed **and expected** count and check prior motion on pressure.
The 3–15 min band was picked after looking. No training, reservation, new
observations or replication. Keep all views of each date together, including
S01/S19A calls, S06 pressure and S160W minutes. No partial dates or distant pair.

## Rebuild the denominator

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt
and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) Supplementary_data.Rdata
at ledger SHA-256. Follow [T-1328](../silence-or-schedule/silence_or_schedule.py)
and [T-1229](../companion-stop/companion_stop.py) at f0a995432.
Add seconds to elapsed sss (zero at file origin), in tag suffix order.

| Date | Prefix and suffixes | Offsets |
| --- | --- | --- |
| 2002-09-11 | sw02_254 abc | 40164, 37731, 38055 |
| 2014-04-29 | sw14_119 ab | 0, 1870.17 |
| 2015-03-02 | sw15_061 bc | 0, 3833.84 |
| 2015-03-19 | sw15_078 abc then cd | 0, 1224.22, 2466.84 then 2466.84, 3053.39 |
| 2015-03-31 | sw15_090 ab | 0, 1449.72 |
| 2015-04-01 | sw15_091 ab | 0, 2011.47 |
| 2018-05-20 | sw18_140 ab | 0, 2093.46 |
| 2019-08-29 | sw19_241 ab | 1567067565.2, 1567071795.2 |
| 2021-08-03 | sw21_215 ab | 0, 13570.05 |

* Sort each tag's unique times keeping first z. A usual mark has both adjacent
  gaps >0.2 s (missing neighbour passes). Split usual marks at gaps ≥480 s.
  Require first mark ≥480 s from origin or a preceding run, a following run,
  duration ≥600 s and median usual z ≥200 m. Gulf starts must be ≥55200 on
  local clock. For Norway require nonempty and all true fitBool_baseline for
  mtab rows of that ind with datetime strictly between start−60 and end, UTC.
* Screen all usual marks against every other list in each clock group except
  the Gulf as in T-1328. Match five successive marks with first times <2.5 s
  apart and each gap differing by <.002 s (search ±9 indices from left insertion
  of the first time). Drop runs ending <60 s from any such mark on that tag.
  Also flag either start at that distance. Gulf attribution remains unchecked
  in replay. In a separate stricter audit screen both edges there too.
* Use all pairs where B starts [180,900) s after A, B has ≥2 retained runs
  and 078c ends ≤16316 in abc or starts ≥16376 in cd (local elapsed).
  Number runs from one in time order among retained runs. Keep repeated B
  links for replay, count distinct B runs too. These are retrospective
  denominators. A later run brackets a gap but proves neither continuous
  recording nor acoustic silence. Full-run medians, endpoint screens and
  baseline eligibility can use the future. Never use these as online selectors.

## Fixed audit and attempted refutation

Let t be A's last usual mark, d = B end minus t. Split T-1328's
[0,600) s into [0,480.2] and (480.2,600). The usual filter can need
0.2 s lookahead to rule out a mark just before 480. Assume instantaneous
table access, zero processing or travel delay beyond that. This is the
earliest guaranteed table decision for the gap alone. Also report the count
after 480 exactly and after moving t by ±3 s (±60 Gulf), holding links fixed.
These are stresses, not established bounds. No assumption that whales
wait eight minutes. Count pre-stop ends in [−600,0) separately.

For each bin sum the actual indicators and T-1328's expected ends. For each
retained duration x of B that puts its end in the bin at this start, if the
actual B lasted at least x, add 1 divided by the number of that tag's retained
durations ≥x. Report by date, pooled and dropping each date. Verify the totals
against T-1328 before interpretation. This is an observed risk set calculation,
not an out-of-sample probability.

**Bet.** A positive excess remains in the late bin and deep late hits outnumber
the schedule control. Deep means both actual endpoints have z ≥100 m as in
T-1229's A rule. For this control keep both starts and B's entire record
(including prey-related click activity and motion). Replace A's duration and
endpoint depth together by each other retained run on A's tag in turn.
Average deep late indicators over donors per link, sum over links. No donors
means omit that link on both sides. This breaks specific A timing but retains
typical hunt lengths and the start lag. These synthetic ends may conflict
with adjacent dives. No observation of prey or mechanism is implied.
Repeat after dropping links with either edge flagged on either tag (also
exclude flagged donors). Count pre-stop and late hits in the [0,180) s
start-lag control. Do not select a new window.

If either primary difference is nonpositive the bet fails for this table.
Otherwise require positive differences without each date and under the
stricter screen, else inconclusive. Even a pass is only a lead. Report
number of dates with positive deep contrasts and the optimistic minimum
one-sided sign probability 2^−k for k nonzero dates (five needed for .05
even if all agree, assuming independent fair signs). No population claim.

## Could B already be leaving?

On the five 2014–15 dates check both tags where available in
[S06](../../SOURCES.md#s06-depth-and-posture) v2 (all above except 078d,
[hashes](../inputs.sha256) plus [061c](../last-ascent.sha256)).
Use p at 10 Hz, zero-based floor on each tag's own elapsed clock,
[subtract 11.23 s](../../theories/current/coda-clock.md) for 091a after
6432. Discard times ≥26800 (061b), 35570 (078a), 32455 (090b), 33440
(119a), 31590 (119b) per [W02](../dive.py). Abstain on missing/nonfinite
samples or intervals crossing 6432 on 091a or [16316,16376] on 078c.
Require continuous valid pressure from 80 s before the earlier of t and
each tag's end through 480.2 s after the later of t and its end, on that
tag. This checks coverage of the gaps on pressure only.

At t and t+480.2, flag B as already rising if median p in the trailing
20 s is >30 m shallower than in the 20 s ending 60 s earlier (both
windows inclusive, T-1229 motion threshold), shallow if latest median
<200 m. Also report whether A has reached ≤10 m at any sample from t
through decision (T-1434 surface). Report all 24 cases by tag/run and
category, including missing coverage. Only clean, covered, deep late hits
with B deep and not rising at both instants could motivate a listener
follow-up. Even those lack independent caller, hearing, audio coverage
and shared prey checks. No animal-level forecast will be scored without them.

Run python -I experiments/known-stop/audit.py D with D holding the two
ledger files and S06/ files above. Independently recount the split and
expectations with a separate implementation. Report disagreements and stop.

### Implementation notes, 2026-12-23 before scoring

For the strict comparison remove flagged runs from both pools, then
reapply the same rules (including ≥2 retained B runs). Keep the original
numbers as locators. A donor can come from either clock span of the
same tag, as only its duration and endpoint depth transfer. Use
inclusive floor indices for pressure intervals. Evaluate B's status
even if A lacks pressure and vice versa. For a clock stress move only
the A reference instant relative to B, recomputing bin membership.
Check the schedule score against a second calculation as well.
