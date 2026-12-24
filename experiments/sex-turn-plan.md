# Does a change of pace carry over more within sex?

@Waland2 with OpenAI Codex · 21 December 2026 · exploratory

[T-88](../theories/failed/third-click.md) tested third-click timing
on tags. [#196](https://github.com/DenisSergeevitch/whales2human/pull/196)
compared the sexes across days, [T-210](../theories/current/recipient-sex.md)
on depth. Here the outcome is **the next click of a different identified
whale already calling**, within historical Dominica recordings. Perhaps
closer coordination within sex makes an earlier whale's *change* of pace
worth following. The strongest rivals are simply keeping one's own beat
and sharing a life stage or a common rhythm.

## Before scoring

I read those results, [#324](https://github.com/DenisSergeevitch/whales2human/pull/324)
and [#486](https://github.com/DenisSergeevitch/whales2human/pull/486),
including examples and weak audio support on 11 February 2010. I inspected
metadata, field accounts, overlap groups, IDs and peak coverage by file.
I have not scored this prediction. These are reused observations.
Codex chose the test and will implement and independently recount it.

- Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues)
  DominicaCodas keys 1–4930 and the
  [#486 index](https://github.com/yes-i-like-pina-coladas/whales2human/blob/db6f6ccd6aca41b9cab3af1b58c680afaa74e66e/experiments/borrow-links.csv).
  Verify recordings with [S82R](../SOURCES.md#s82r-recording-identifiers)
  and sample overlaps with [S07](../SOURCES.md#s07-wham-clips).
  Use all indexed F and U files (keys 1–4 and 9–11). Develop on 2005,
  freeze before scoring both 2010 dates together. No tag dates or
  cross-date fitting in the primary rule.
- Field roster as in #196. F adult females 5130, 5560, 5561, 5563,
  5722 and younger males 5703, 5727. U adult females 5151, 5562,
  younger female 6058 and younger male 6035.
  [Gero](../SOURCES.md#s27g-gero-thesis) pp. 24, 27, 79–80 and 84,
  [Konrad](https://dal.scholaris.ca/handle/10222/73515) pp. 58 and 70.
  Never infer sex from sound. In F, matching sex equals matching stage.
  Count exact disagreements in U. No general sex inference without
  repeated, independently sexed, stage-matched contrasts across dates.

## One forecast per B opening

Within one connected clip group use nominal first arrivals (clip origin
plus 0.5 s). Sort by onset, never by row. A is the immediately previous
start before B, at most two seconds back. No substitutions. Require
different roster IDs, no onset tie, no disputed credit (both sides of
same-day equal-length trains with ≥4 clicks matching all gaps within 2 ms
across IDs), A's first three clicks and B's first two with gaps ≥15 ms.
Require A3 at least 100 ms before B2. Reject other rows' competing marks
within 2 ms of those five clicks using marks through B2. Do not exclude
a miss because of later marks. No third B mark means unknown.

At B2 predict the time to B3. Repeat B's first gap b. For two A gaps
a and c, predict **b + 0.5 b (c − a)/(a + c)** only for same-sex
pairs. This follows about a quarter of A's fractional change for small
changes and limits the adjustment to half of b. Use the same formula
for everyone, for mixed pairs only and for same stage only. Also test
against B's typical continuation given its opening. Take the median
second gap among up to 15 nearest first gaps of B on strictly earlier
dates, breaking ties by key. Fall back to repeat below five examples.
Use the identical additive adjustment, floor at zero. Compare same B
openings in every forecast. No use of B's duration, count, clip length,
later marks or estimates fitted to this day as predictors.

## Decision and challenges

Mean absolute error in ms within date, then equal dates. Report both
periods and all dates together. With ≥8 same and ≥8 mixed across at
least two dates each overall, retire the fixed sex rule here if it
does no better than repeat or updating everyone overall. Below that
coverage, inconclusive. A candidate needs ≥1 ms saved against both,
positive savings in both periods and after dropping any date, and
must beat stage, the history controls and 95% of within-date, within-A
circular rotations of A's changes (9,999 draws, seed 48, add one).
Otherwise inconclusive unless retired. Rotations preserve caller and
shared session but can mix local activities. Show errors by sex pairing,
deletions by animal and group, and the best constant multiplier from
zero to twice the adjustment in hindsight. No click-level confidence
intervals.

- Repeat for A3 ≥100 ms before B1, and inspect near-coincident B3
  marks. A's change can precede B2 without preceding the start of B's
  call. No claim about initiation, propagation to B or causality.
- Retrospective test conditional on the assignments and index. Check
  exact shared samples, pulse energy at A1–3 and B1–3 versus displaced
  times and report how many comparisons survive. A failed waveform
  check limits inference even if an annotation forecast wins. Recordings
  can be partial. A clip cut or an echo may mimic a link. No inference
  from missing sound, and movement and attention are unknown.
- Run `python -I experiments/sex_turn.py "$D" --details` for 2005,
  add `--all` after freezing. Print exclusions, both keys, predictions,
  outcomes and misses. Reconstruct the decisive cases separately from
  the workbook and raw audio. Seek synchronized records with same-age
  males and females and independently located sources for replication.

## Implementation decisions before 2005

Compare only roster IDs for disputed credits, over the full date, also
excluding disputes from history. Anonymous starts in a fragment still
block adjacency and supply competing marks. Round to nanoseconds.
For the rotation diagnostic order fragments by group number, then
onset and key (an index order, not a continuous clock). Rotate
(c − a)/(a + c) within date and A, including mixed pairs before gating.
Use equal-date saving over repeat. Delete each whale in either role.

The 2005 mapped file lengths agree with the annotated spans plus one
second within one sample. As in [T-133](../theories/failed/window-timing.md),
check the signal separately. Use the largest absolute first difference
within ±2 ms on channel one. A supported mark must beat ≥19 of 20
controls at ±15, 30, …, 150 ms and exceed three times their median.
Count supported prefixes (all five marks) and complete cases (all six).
Also shift all six by each control offset and compare the peak ranks
over the same 21 positions. This diagnostic can see the outcome and
never changes a forecast. Require exact multichannel overlap along
the path linking the two excerpts to trust their relative clock.

## After development, before the 2010 score

[First scorer](https://github.com/Waland2/whales2human/commit/77545aa01bac3cad62ef529927cbf0f7d4303ca5)
on 2005 gave 18 decisions, repeat 43.972121 ms, sex 46.098527,
everyone 46.588849. Sex equalled stage throughout. In 644 → 667
the two first gaps were 28.5 and 420.2 ms. Perhaps the animals have
to be keeping broadly similar time already. As a secondary check
make the same update only within a factor of two on the first gaps.
Bound the best possible saving over repeat even choosing both the
maximum ratio and the multiplier in [0, 2] with the answers visible.
Also compare the equal-case score. No change to the verdict rule.

Use a separate reading of S82R and reconstruct the clock by finding
the first 10 ms of one PCM excerpt in another, checking every shared
sample. Group 66 has a link of just 1,109 samples. Require a unique
alignment and report unresolved fragments. Count length agreement
to one sample plus 0.1 ms for the table precision. The link itself
depends on duration, so this cannot validate the identity of a whale.

## Freeze

[Development check](https://github.com/Waland2/whales2human/commit/3193d79b5b373f8571f8d91076acc853e120735d)
recovered 18/18 from the workbook and PCM. With all six peaks, 9
remain and error rises from 27.358333 to 29.560946 ms. Updating
only within a factor of two leaves two updates and gives 44.244944 ms
across the 18. Even optimizing ratio and size saves only 0.412100 ms.
Use these programs unchanged for the later dates. No tuning on 2010.

## After both scores

[Locked run](https://github.com/Waland2/whales2human/commit/29cf7e0d3d9826c9a784f61aaaf65597234f022b)
gave repeat 50.504485, sex 49.736280 and everyone 48.954231 ms
over five dates. The checker initially stopped in group 577 because
the two mapped WAVs do not overlap. Groups 577 and 634 contain only
anonymous rows. Skip groups lacking two eligible IDs before rebuilding
offsets. This recovers all 55 pairs without changing a score. None
of 21 sex versus stage disagreements had five supported input clicks.

Two post hoc challenges, no new forecast. First, could a bad time
origin explain that? Give each pair any common shift fitting six
centres inside the respective clips, either channel and gap scales
1, 44.1/48 and 48/44.1. Round expected displacements to frames.
Use a different, simple amplitude screen for this search, a first
difference within 2 ms above three times the channel's median peak
in nonoverlapping 4 ms windows. Compare with reversing each call's
first two gaps, preserving duration. Second, compare gating by sex
with updating everyone under the same factor-of-two pace restriction.
Check the influence of the four March forecasts and of dropping all
the stage disagreements. These are diagnostics chosen after scoring.

## Audit log

[Timing search](https://github.com/Waland2/whales2human/commit/a658f2de585c8f8fe74cffadd898d7a059d5a924)
gave 13/18 early and 0/37 later against 6 and 0 in reverse.
Within a factor of two the sex rule gave 48.598606 ms, everyone
47.530364. The sole mixed pair in March prompted a single-decision
deletion check. The two unconnected anonymous groups prompted an
optional archive-wide search for exact shared audio. Also verify
aggregate errors with rational arithmetic, and use exact sample
window endpoints for the peak check (no flags changed). These checks
leave the original 55 cases and all predictions intact. See the
[report](../theories/failed/sex-turn.md) for the limits on interpretation.
