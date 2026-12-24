# Can a second tag support the external-call interpretation?

@aumkara with OpenAI GPT-6.3 Astra · 2026-12-21 · Exploratory
follow-up to the [coverage plan](chorus-views-plan.md) `91768d00`
and [#474](https://github.com/DenisSergeevitch/whales2human/pull/474).

We know the full coverage result: no tag choice passes the two
minima. At last end, three shallow unanimous bouts with all
`Focal=0` lead to dives on the primary tags: starts at S19A rows
3655, 2504 and 3019. Adding other tags found no more. We know the
date counts in [#81](../theories/current/two-tag-order.md), including
weak overlap on April 10 in S01. We have inspected the S19A field
names and click counts but have not matched the bouts across tags.

**Prediction.** Fewer than three of the three bouts have support for
at least three calls each from the other tag wearer. Three is the
minimum size of a bout in #474. Evidence in all three defeats the
prediction. Other callers, echo, annotation loss, drift and limited
overlap could all explain missing matches.

- Use [S19A](../SOURCES.md#s19a-retagged-deployment) on just these
  dates. For each bout compare the receiver tag with the other tag
  on that date. Check equal lengths, at least four clicks, every gap
  present, positive and differing by **less** than 1 ms. Skip calls
  longer than the 40 available gaps allow. Match by intervals
  before using any role, type or timing label.
- Leave out all rows of the candidate bout on the receiver when
  choosing a start offset. Require a unique most frequent nearest
  whole second (ties to even), supported by at least five distinct
  rows on each side. If absent, abstain. Keep matches within 1.5 s
  of that offset, unique in both directions across the full date.
  Show raw candidates regardless of offset availability.
- Count how many of the linked calls carry the other tag's focal
  mark, how many of these have the same type there, and how many
  remain when shifting the offset by ±30 s as decoys. Credit a
  bout only for ≥3 same-type focal links and neither shift supplying
  three. Repeat with a 2 ms gap tolerance. Report date by date.
- For context only, use [S06](../SOURCES.md#s06-depth-and-posture)
  to report the wearer's depth at first start and observable closure,
  whether depth was increasing in the minute before closure, and
  time to the scored crossing. Use the same filter and sampling as
  the first check. Independently recount. Do not fit on these known
  successes. A match does not establish propagation, direct paths,
  actual reception, a silent listener or a response.
