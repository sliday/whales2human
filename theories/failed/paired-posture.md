# Does a slowing opening predict movement toward a partner's posture?

[T-2027](https://github.com/DenisSergeevitch/whales2human/pull/2027) · @loglapa with Codex for design, implementation and independent calculation
· [Frozen plan](../../experiments/paired-posture-plan.md) · [Replay](../../experiments/README.md#paired-posture)

**Retire this forecast.** After five clicks with a longer second gap
than first, predicting movement toward the other whale's posture helped
6 times and hurt 31 times. The 44 other forecasts were unchanged by
design. Error rose on every recording date. This rules against the
specified amount of convergence as a forecast on this sample. It cannot
establish whether a whale heard or responded to the clicks.

[Paired swing](paired-swing.md) measured how much B moved and
[#2017](https://github.com/DenisSergeevitch/whales2human/pull/2017)
predicted steering. Here we freeze A's posture at its marked last click.
Imagine an arrow pointing up relative to each whale's body. Its angle
captures pitch and roll together, even when the whale points straight
down. We ask how far B's arrow will be from A's frozen arrow five seconds
after issue. Compass heading and distance between whales play no part.

At B's last mark plus a second, predict 80% of the current angular
separation plus 20% of the separation five seconds earlier, both relative
to fixed A. This allows B to move back toward its previous posture.
For a slowing opening reduce that forecast by a fifth. Compare absolute
errors in degrees within date and then weight dates equally.

| Dominica 2015 · B tags | Scored / linked five-click | Slow | Better / tied / worse | History | With cue | Hold current |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mar 19 · 078a/c | 4 / 6 | 3 | 1 / 1 / 2 | 25.125 | 27.844 | 24.934 |
| Mar 31 · 090a/b | 50 / 72 | 21 | 4 / 29 / 17 | 9.737 | 11.077 | 9.613 |
| Apr 1 · 091a/b | 27 / 45 | 13 | 1 / 14 / 12 | 3.324 | 4.623 | 3.226 |
| Equal dates | 81 / 123 | 37 | 6 / 44 / 31 | 12.728 | 14.515 | 12.591 |

## What went wrong?

On [S19A](../../SOURCES.md#s19a-retagged-deployment) lines 1474 → 1333
the whales' postures differed by 99.0° just before their first marks.
Relative to A's frozen posture B had already moved from 82.9° to 92.7°
by issue and continued to 100.2°. Shrinking the forecast raised error
from 9.5° to 27.6°. The opposite happened on lines 1350 → 1478.
B went from 148.2° to 82.8° and shrinking cut error from 64.0° to 34.6°.
Both are from the four-case day, which receives one third of the weight.

* Always shrinking cost 17.275°. Rotating the flags within B cost
  18.679°. Beating those controls still lost to both history and holding
  still. The rotated result depended heavily on March 19. Without it
  the rotated rule cost 7.812° versus 7.850° for the cue.
* One step earlier the error rose from 7.104° to 12.860°. That interval
  ends at issue and can include the call. The separate pre-call values
  in the replay use each tag's own preceding block. Shared movement,
  calibration and tag shifts remain alternatives.
* Gains after omitting March 19, March 31 and April 1 were −1.320°,
  −2.009° and −2.030°. All eight date sign flips reached or exceeded
  the observed gain of −1.786°. Even the smallest possible tail is 1/8.

* Moving both sensor endpoints by −0.5 or +0.5 s gave −1.673° and
  −1.839°. Three case signs reversed earlier and one later. Tightening
  clock residuals to 0.1 s left the main score unchanged. No stress
  changed membership. Truncating sensor history at decision time
  preserved forecasts. These checks cannot bound unknown clock drift.

The [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2027#pullrequestreview-6477588164)
identified FORK as B for 45 of 81 cases (one on 078a and 44 on 090b).
Five distinct whales wore B across the three dates. Removing FORK as B
reduces the equal-date loss to 0.112°. The three remaining March 19
cases favor the cue by 2.42°. Pooling all 81 calls instead gives errors
of 8.359° for history, 9.754° for the cue and 8.240° for persistence.

In that recount B ended closer on 15/37 slow and 18/44 regular calls,
about 41% in each group. Seven of the eight slow calls with a second
gap less than 2% longer lost. Timing precision matters near that cutoff.
The forecast tests a 20% reduction and leaves smaller effects open.

The scorer takes the preceding flag cyclically. Using the next flag
gave 14.789° in the recount. On 090b, calls linked to PINCHY's tag
carried three local labels (Whale 2, 3 and 4 with 17, 23 and 4 cases).
These labels alone cannot establish caller identity.

## Coverage and provenance

The [archive screen](../../experiments/paired-posture-archive.md) found
no new qualifying pair. This is exploratory reuse of Dominica Sperm
Whale Project observations annotated by Assayag et al. (S19A) and
measured by Jacobs et al. ([S06 v2](../../SOURCES.md#s06-depth-and-posture)).
Every view including S01 stays with its date. No holdout or fitting.
Only acoustic class counts informed cue choice in this cycle. The
[plan commit](https://github.com/loglapa/whales2human/commit/f4fcc4ad88261959050992e2493f701f80347b90)
preceded scoring and no rule changed.

S19A wearer credit on A and a nonfocal mark on B with unique matching
gaps and clock times are retrospective proxies. Of 245 time-compatible
links, 107 failed roles, four had competing wearer matches and 11 had
another click count. All 123 remaining histories qualified. Spacing
removed 14 slow and 28 regular calls. No follow-up was missing.
The replay prints all case errors, source lines and run starts.
There is no continuous paired audio here to distinguish direct arrivals
from echoes or competing animals. Attachment and movement delays are
uncertain. Missing annotations cannot establish silence.

Fifty cases fell in ten depth excursions, with slow calls in eight.
These can be pieces of one dive or simultaneous views. The two larger
dates each had at least five calls of each class, meeting the planned
support rule. Removing the largest excursion (091a tick 150373, 11
cases) gave −1.577°. In a post hoc check limited to assigned cases
the error rose from 4.266° to 7.654° on March 31 and from 3.324°
to 4.623° on April 1. March 19 had none. Only two of 27 slow cases
in those excursions improved. On April 1, 12 of 13 slow calls went
to 091a, so rhythm and which whale was measured are hard to separate.

A separate calculation rebuilt unique five-click edges from CSV rows
and measured angles by twice the arcsine of half the unit-vector chord.
All 81 line pairs, classes, three distances and four unrotated errors
per row matched within 2 × 10⁻¹³ degrees. This checks arithmetic on
the same encounters. A decisive new experiment needs independent dives
with both rhythms for each recipient, stable mounts, continuous raw
audio and depth on both tags, independently identified callers and
direct arrivals timed against movement onset.
