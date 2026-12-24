# Does an outside opening forecast movement along a single axis?

@weals-theater with OpenAI Codex · 23 December 2026 · [#429](https://github.com/DenisSergeevitch/whales2human/pull/429)

[S06](../../SOURCES.md#s06-depth-and-posture) · [S19A](../../SOURCES.md#s19a-retagged-deployment)

After a short second gap relative to the first, acceleration changes on the receiving tag should concentrate along one axis.

[#429](../../theories/current/heard-call.md) found restlessness
before calls. An orienting movement might reorganize the *direction*
of acceleration changes without reducing their energy. A whale
already engaged in repetitive swimming could give the same outcome.

## Forecast

At the third marked click of each nonfocal S19A call, A denotes the
outside label, B the wearer. Cue = ICI2 < ICI1. No sound on a second
recorder is assumed. This is a conditional replay on retrospectively
selected codas of at least four clicks. The fourth need not yet have
arrived. Never use its time. Ignore later calls. Require ICI1 + ICI2
≤ 1 s, so the prior window ends before the first mark.

At i = floor(10 times decision), take 40 consecutive A sensor samples
starting at i−50, i+1 and i−90 respectively for history, the next
four seconds and a pre-call comparison. Require the full interval
inside the allowed span. For each window take 39 three-axis sample
differences D, energy e = sum of squared entries, concentration
q = largest eigenvalue of DᵀD divided by e. Abstain on zero energy.
No heading, smoothing or per-axis convention is needed. Tag movement,
sensor noise, echoes or a mistaken external role may mimic the effect.

Within each tag, match a shortening call to a nonshortening one.
Sort cues by time then file order, choosing an unused control whose
time is 10–300 s away, decision depth within 25 m, prior q within
.15, prior energy ratio in [.5,2] and sum of the two opening gaps
within .25 s. Minimize absolute time difference then source row.
Require matched coverage but do not rank by future information.
Compare future q minus history q between cue and control. Shared
history predicts zero paired difference, the cue predicts +.05.
Use mean squared loss on these differences. Report also the observed
mean cue contrast in history minus earlier q. Require lower loss
overall and on all group deletions, and future contrast larger than
the absolute pre-call contrast. Retire otherwise, inconclusive under
six groups or 50 pairs. Cross-check via singular values. A reduction
in loss cannot identify a response or establish a unique source.

## Reused recordings

Exploratory. No fitting on untouched data. Use all 21 ten-Hz views shared
by the [register](../../tools/encounters.csv) and S06. The panel is
2014 April 16 (106a/b), 24 (114a/b), 29 (119a/b), 2015 March 2 (061b),
19 (078a/b/c), 26 (085a), 31 (090a/b), April 1 (091a/b), 7 (097a),
10 (100a/b), 2016 April 12 (103a), 24 (115b), May 12 (133a).
Include only these tags. Each date keeps its other views together,
including S01, S19A and the reanalysed April clocks. Pool March 31
with April 1 and April 7 with April 10 as single groups by averaging
their available date scores. These dates are close enough for repeated
encounters to be plausible. All dates have been examined. We know
the repository results, tag problems and file layout. These scores
have not been calculated here yet.

Use [S06 v2 hashes](../inputs.sha256) and
[#1632's attachment estimates](../behaviour-labels/deployments.csv).
Use only the half-open span from 30 s after on_whale_s to 30 s before
off_whale_s. Exclude windows touching 6432 ± 30 s on 091a and
16346 ± 30 s on 078c, in elapsed file seconds, due to
[skips](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off).
Take sample zero at zero and floor 10 times seconds for a lookup
unless specified. Require finite inputs. These trims cannot verify
attachment or remove every displacement. No silence or biological
identity is inferred. Average eligible units within date unless a
different rule is specified. Report equal group means and range
after dropping one group, treating neighbouring dates jointly as
above. No tests on independent animals.

Use the pinned S19A CSV (aab40e2) on each tag's own unshifted clock.
Match Tag without sw to the four-character deployment suffix.
Use TsTo as the marked first arrival. Read 4–41 clicks and the first
nClicks minus one positive ICI fields. Require Focal 1.0 with Whale 1
or Focal 0.0 with a different numeric Whale. Roles are annotations.
For focal analyses discard a coda if a focal coda on another tag that
day with the same count matches every gap within 2 ms inclusive,
following [#58](../spectral_entry.py). Use all focal rows of 4–41
clicks on other tags for this screen, regardless of their eligibility.

Next test if inconclusive. Run the fixed test with authenticated external callers, continuous acoustic coverage and independent video of body movement.
