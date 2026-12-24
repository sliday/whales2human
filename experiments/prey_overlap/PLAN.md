# Is the overlap in hunting depths more than time spent there?

23 December 2026 · local follow-up by @ERuban with My Hermes (OpenAI).
Exploratory; commit this protocol before looking at the new contrasts.
No prey map, no attachment-to-attachment distances and no verified reception.
A mark is one or more annotated feeding buzz starts, not a kill, prey species,
quiet on an unmarked minute, or evidence that the other animal heard it.

Closest studies: [T-273](../../theories/failed/buzz-locality.md) and
[T-442](../../theories/failed/buzz-layer.md) use these four 2019 pairs to
forecast B's next start. We instead ask whether **both** whales overrepresent
similar depths in marked minutes, compared with the depths *each* visited
in the very same overlapping dive segment. This separates shared depth of
activity from occupancy and gives no direction of communication.
[T-547](../../theories/current/buzz-within.md) addressed timing within a
dive. [T-1401](../../theories/current/shared-layer.md) and
[T-1566](../../theories/current/same-depth-again.md) addressed dive depths.
[T-1636](../../theories/failed/layer-landing.md) asked where B ended, not
where B started its own pursuit. All dates and those results are known,
including strong previous associations on 241. No unused dates or model fit.

## Panel and measurement

Use [the pinned T-629 files and reader](../layer_pass.py) from the
[T-1636 replay](../landing/README.md). Main panel S160W: 241a/b (2019
Aug 29–30), 244a/245a (Sep 1–3), 255b/c (Sep 12–13), 259a/b (Sep 16–17).
Separate geographical check on the two 2017 pairs where reconstructed tracks
suggest considerable separation: 182a/b (Jul 1–2) and 186a/b (Jul 5–6), and
report 199a/b (2005 Jul 18–19) separately. Also show equal mean of all three
earlier deployments. Preselect 241 as the only positive sustained-proximity
lead per [T-401](../../theories/failed/norway-pair-separation.md), not a
known range at every minute. No other views or duplicated tags. Do not
count directions, extra devices, nights or annotations as new encounters.

Sort by tag and UTC, nominal clocks rounded to tenths, one-minute grid.
Use `depth_first` at each boundary and `BUZZ_pres > 0` in S160W, masked
by `fitBool_baseline`; `nBUZZ > 0` in S148M, `Session == Baseline` and
for 182/186 only minutes ending by 2017-07-01 22:18 / 2017-07-06 04:12 UTC.
Require the mask on every depth and flag used; never bridge missing data.
No sound localization or clock bounds. Masks can themselves be retrospective.

## Primary: a shared vertical band within the same overlap

1. Use the first listed tag once as the time grid. Pair each minute start
   with the closest start on the second tag within 30 s inclusive, earlier
   on a tie. Use the infinite second-tag grid then require the row exists.
   Do not reuse a minute. Require valid start flag and both depths of
   each minute (start and end) at least 100 m down (deep screen motivated
   by T-442). Split at every rejected minute. These are joint deep runs,
   not necessarily whole dives. Record every exclusion and every run.
2. For each run with at least two marked and two unmarked minutes **on each
   tag** (avoid single-mark profiles), compare all cross-tag pairs of
   minutes in that run, not just simultaneous ones. Minute depth is the
   mean of the two boundary readings. A hit means the two depths differ
   by at most 100 m, the scale of T-442. It does not measure the exact
   depth of a click. Compute four hit fractions, grouped by flags on A/B.
3. Score S = P11 − P10 − P01 + P00. Equivalently compare the marked-minus-
   unmarked profile on one tag against that on the other. If either tag's
   marks follow time at depth indiscriminately, the conditional expectation
   under uniform order is zero. High P11 alone can reflect co-diving. Also
   report P11 minus all-minute overlap and the four fractions. Give runs
   equal weight within a deployment, then deployments equal weight. Report
   each pair and omit each 2019 pair. The many minute pairs are not trials.
4. Circularly move each tag's flag sequence independently within each run,
   preserving counts and cyclic bouts. Enumerate all relative placements
   on the depth profiles (n × n absolute rotations incl. identity); average
   independent draws for each panel, 9999 draws, NumPy default_rng(1636),
   2019 then earlier, listed order and chronological runs; one uniform flat
   index with replacement per run per draw, row major, A rotation outer.
   Report add-one upper tail with tolerance 1e−12. This is a stress check,
   not a population p-value: dive phases are not freely exchangeable.
5. Challenge occupancy: keep each tag's observed number of starts within
   each vertical phase of each run. Split by end minus start depth below
   −10, above +10, otherwise level (T-547 scale). Replace each flag by its
   residual from that tag/run/phase mark rate; compute residual products
   against the same hit matrix, retaining original denominators. Specifically
   use weights (flag − phase mean) × n/(n1 n0) on each side, where n1,n0
   are whole-run counts and n their sum. Report unadjusted and adjusted S
   and number of runs where both residual vectors vary. Repeat unadjusted S
   with the smooth proximity 1/(1+(gap/100)^2) from T-273, with starting
   depths alone, and with second clock −20 and +20 s (rebuild runs).
6. Support: ≥3 of four main deployments each with ≥2 eligible runs, ≥2
   runs on 241, and ≥3 deployments with any phase variation on both tags.
   Otherwise inconclusive. If supported but S ≤0, the predicted positive
   profile contrast fails here. A lead requires ≥.05 (five points), positive
   on 241 and ≥3 main deployments, every omission positive, positive pooled
   phase, smooth, start and both clock controls (same supported deployments
   for clock tests), upper tail ≤.05. Otherwise mixed. Report earlier pairs
   separately even if these fail. Do not optimize the scale.

## Secondary: following an approach, does B start a pursuit there?

Use both directions and the original T-1636 approaches without changing
cutoffs. At B time t take A boundary u with 60 ≤ t−u <120 s; cue is the
minute ending at u. Require finite depths on the last four boundaries and
three previous completed flags on both tags relative to their own cut.
A(u) and B(t) ≥30 m; vertical gap 10–150 m inclusive. Let s point toward
A(u); B moved v ≥10 m that way last minute. Require B depths at +60 and
+120 s and both future minute flags after issuing. Count losses by cue.
No future predictors. Reproduce original 241 and 171 before flag exclusions.
For each issue record (i) any B start in [t,t+120), (ii) any such marked
minute with midpoint-depth proxy within 100 m of A(u), the main secondary
outcome. Both outcomes include ongoing hunts. No claim of their exact depth.

Report raw rates after A mark vs none. Compare within same B, direction,
any B start in its last 3 minutes and whether 2v reaches the gap. Use only
cells containing both A flags, weighted by the smaller flag count, normalize
within pair then average pairs equally. Report support, unchanged strata,
per-pair and omission differences. As an offline specificity check also
compare (ii) among (i) only, recomputing support; not a prediction. For
all approaches repeat (ii) spacing issues ≥120 s within B (reserve before
checking follow-up). Report pre-existing B activity in [t−240,t−180) before
the cue, separately for each flag when valid. Secondary support: three main
pairs with ≥5 matched units each; a consistent positive lead needs a positive
matched contrast in at least three pairs, all omissions and spaced check,
and positive depth specificity among starts with the same support. Otherwise
inconclusive or inconsistent; never overturn the primary decision.

Replay `python -I experiments/prey_overlap/study.py D`. Independently
reconstruct keys, fractions, scores and matched differences from raw timestamps.
Keep a diagnostic example with a locatable miss. Stop with the evidence gap:
shared prey can also be vertically broad, displaced, or used at different times.
