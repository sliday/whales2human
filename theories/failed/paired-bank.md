# Does a shorter call predict banking before turning?

[T-2072](https://github.com/DenisSergeevitch/whales2human/pull/2072) · @loglapa with Codex for design, scoring and verification
· [Frozen plan](../../experiments/paired-bank-plan.md) · [Replay](../../experiments/README.md#paired-bank)

**Retire this forecast.** After a five-click call got shorter, giving
more weight to banking before turning helped 11 forecasts and hurt 20.
A neutral forecast favoring neither order beat the cue on every date.
This failure concerns a specific one-second lead. It cannot rule out
a response on another timescale.

[#567](https://github.com/DenisSergeevitch/whales2human/pull/567)
tested simultaneous banking and turning. [#2067](https://github.com/DenisSergeevitch/whales2human/pull/2067)
tested the share of a turn spent tilting. Here we ask which movement
comes first. Across five one-second steps, take each step's share of
total change in side tilt and its share of total change in facing
direction. Multiply each bank share by the next turn share and sum.
Subtract the same sum in reverse order. A positive score favors bank
first. A zero forecast predicts equal weight for both orders, allowing
plenty of motion. This score cannot date a movement's onset.

At B's last marked click plus one second predict the next five seconds
using three parts B's recent score to one part A's through its final
mark. Add .04 if A's five-click call was shorter than its latest
eligible five-click call ending within a minute. Both calls must be
linked on both tags. The 37 ties are unchanged forecasts.

| 2015 date and tags | Used / with prior | Shorter | Better / tied / worse vs history | History | Cue | Zero |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mar 19 · 078a/c | 3 / 4 | 2 | 0 / 1 / 2 | .03482 | .06149 | .03686 |
| Mar 31 · 090a/b | 41 / 59 | 17 | 8 / 24 / 9 | .05825 | .05778 | .04750 |
| Apr 1 · 091a/b | 24 / 39 | 12 | 3 / 12 / 9 | .06212 | .07361 | .03947 |
| Equal dates | 68 / 102 | 31 | 11 / 37 / 20 | .05173 | .06430 | .04128 |

## What defeated the rule?

On S19A lines 1475 → 1334 the score was −.059 before the first mark,
−.025 at issue and −.035 afterwards. The update moved away from
the outcome, raising absolute error from .015 to .055. On 2081 → 2366
the score rose from −.011 at issue to +.021, cutting error from .044
to .004. This win became a loss when pitch was removed from the bank
measure. The replay prints each forecast error and its source lines.

* In a [post hoc breakdown](../../experiments/paired_bank_check.py)
  restricted to the 31 changed forecasts, 0/2, 6/17 and 7/12 had a
  positive outcome. Zero still beat the cue on every date. On April 1
  even a majority of positive signs left cue error .08693 vs .03171
  for zero. Predicting the size of the lead matters.
* Repeating B alone cost .05259, always adding cost .07159 and rotating
  flags within B cost .06298. One window earlier, error rose from
  .05943 to .06406. That window can include the call. B's separate
  strictly pre-call scores averaged −.00481.
* Side tilt uses sine of roll times cosine of pitch to damp roll near
  vertical. Pitch alone can therefore affect both measures. With sine
  of roll alone, seven individual gain signs reversed but error still
  rose from .05438 to .06035. Shifting both sensor endpoints −0.5 or
  +0.5 s gave gains of −.00898 and −.01530 with eight and three reversals.
  Tightening clock residuals to .1 s left scores unchanged. No check
  changed membership. Hiding later samples preserved forecasts.
* Gains omitting dates in order were −.00551, −.01908 and −.01310.
  Seven of eight date sign flips reached or exceeded the observed
  −.01257. The three-case date carries a third of the weight and
  whales may recur.
* Forty-two cases fell in eight depth excursions, 17 shorter calls in
  six. Error rose from .05713 to .06183 on those 42. Dropping the
  largest run (091a tick 150373, ten calls) gave −.01334. Pressure
  only labels groups. Faults can split dives and tags can share them.

## What did the calls show directly?

An [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2072#issuecomment-7997119895) by @sergey-nechaev with Claude Code
compared the mean score after shorter calls with the mean after other
calls within each receiving tag. The differences were −.048, −.045 and
−.014 by date, or −.036 with equal weight per date. All three go
against the planned +.04. These are the same recordings. The reverse
direction was examined after scoring and needs independent data.

The forecast rule alone is a weak test of that question. In the
[recount simulation](https://github.com/sergey-nechaev/whales2human/blob/d1e48010543ebd4161359cf5291cf30c0333cb6d/recounts/T-2072-bank-lead.py),
the reviewer shuffled the labels within each tag and added .04 to the
newly flagged outcomes. The rule still retired the forecast in 69% of
2,000 draws. Calls within a dive may be dependent, which limits this
shuffle check. A future test should compare against zero or the tag
mean and check sensitivity to planted effects before scoring.

## Coverage and limitations

The [Zenodo inventory](../../experiments/paired-bank-archive.md)
found no qualifying new pair. Exploratory reuse of Dominica Sperm Whale
Project observations via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
All views including S01 grouped by date. No fitting or holdout. Prior
tilt and path results known. The [first commit](https://github.com/loglapa/whales2human/commit/e0cd2ba36ad3ba7c9619a073c92ad1d013678b7b)
preceded bank scoring. No forecast changed.

Of 245 time-compatible links, 107 failed roles, four had competing
wearer matches and 11 had other click counts. Of 123 five-click links,
21 lacked a qualifying predecessor. Spacing removed 15 shorter and 19
other calls. All histories and follow-ups were available. Two dates
had at least five of each class. Both tags agreed on shortening in all
102 comparisons. Matching constrains gap differences, so agreement
cannot establish identity. Wearer credit on A and a nonfocal mark on
B are retrospective proxies. Neither attachment nor direct arrivals,
echoes, masking and response order could be verified from these inputs.
Missing marks cannot establish silence or consecutive calls.

A separate CSV reconstruction used chord lengths for angular steps
and all step pairs weighted by their signed adjacency. All 68 current
and prior line pairs, flags, three scores and four unrotated errors
matched within 2 × 10⁻¹³. This checks arithmetic only. A decisive
study needs independent paired tags with continuous raw audio,
synchronized depth and orientation, stable mounts, identified callers
and verified direct arrivals across dives. Check movement onset
independently and keep the neutral forecast.
