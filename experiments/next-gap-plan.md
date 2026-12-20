# T02 · Can the latest opening predict the other voice's next gap?

@vezmenov · 2026-12-20 · exploratory · [parent](../theories/current/shared-rhythm.md)

At the **second arrival** from a non-focal source A, forecast the interval
from the first to second click of the **next annotated start** from wearer B.
Predict that B shifts towards A's current first gap. Do not select by how
close the two starts turn out to be or by the new call lengths. This tests
a future rhythm, a different endpoint from [W03](../discoveries/paired-starts.md).

Use [S01](../SOURCES.md#s01-dominica-dialogues) on the seven development
dates only (one view per day as in [#1](https://github.com/DenisSergeevitch/whales2human/pull/1),
106a, 114b, 119b, 061b, 078a, 085a, 090b). Separately transfer unchanged to
[S04](../SOURCES.md#s04-may-recordings), the 27 non-duplicate May sheets
in [inputs.sha256](inputs.sha256). Exclude blank focal labels and the
disputed sw140b_27 sheet. Repeat including that sheet and separately swap
the four multi-view S01 tags to 106b, 119a, 078c, 090a. Keep whole dates
together. No training. Prior exposure includes S01 work for #1, W03
examples, launch summaries and S04 column and focal inventories. These
are reused recordings, with no transfer scores yet inspected.

- A = role above 1 in S01 or Focal 0 in S04. B = 1. Work within one REC
  or sheet. Require at least two clicks and positive first gap. At A2,
  require two most recent B starts and a prior non-focal start within the
  previous 16 s, all three first gaps completed before A1. Reject if a
  B start intervenes, or another marked click through A2 is within 2 ms
  of either cue click. Issue once per last B start, first eligible A2.
- Score the next B start within 5 s after A2. A missing, tied, ambiguous
  (another mark within 2 ms of either target click), or incomplete return
  is unscored. Count every exclusion. These tables cannot establish silence.
- Compare absolute errors in ms. Own forecast H = mean of B's last two
  opening gaps. Shared context C = (2H + previous non-focal opening gap)/3.
  Updated U = (2H + current A gap)/3. A shared tempo or simple averaging
  could explain a gain. Also compare repeating B's most recent gap alone.
- Average within date then equally across dates. Primary gain C minus U.
  Rotate the current gap cyclically within each recording among scored
  rows in time order, including zero, 999 draws (Python Random seed 42).
  Report add-one upper tail, movable counts, date deletions, individual
  errors, and sensitivity removing returns within 100 ms of A2.
- Candidate only if U saves ≥5 ms over C on each collection, beats both
  own forecasts, gain stays positive dropping any day and in the two
  tag/sheet challenges, with S01 rotation tail ≤.05. Nonpositive gain
  fails on that set. Otherwise inconclusive if any condition fails.
  Require at least two dates and 20 scored starts per set for transfer.
  No claim of hearing, intent or generalization to unidentified senders.

Replay from root with Python 3.11+ and xlrd 2.0.2. D is the external input
directory. Independently recount predictions and inspect individual misses.

```sh
python3 -I experiments/next_gap.py "$D" --details
```

If the specific current gap adds little, test synchronization on new paired
tags with independently localized senders and explicitly marked coverage.

## After the frozen run, before sensitivity checks

At b295d7c, C → U saved 11.4721 ms on S01 (215 returns) but lost 7.4496 ms
on May (61). Repeating B alone beat U on both. May sheet 25 rows 52–56
and May 23 sheet 7 rows 21–26 include extreme gaps. As a post hoc
stress test, retain only rows with all five gaps from 15 to 500 ms
(including the target, so diagnostic only). Separately require no other
marked click between the two cue arrivals and no other mark between
the two target arrivals. Exclude sw143a_8 in that stricter assignment
check given the caution in [#3](https://github.com/DenisSergeevitch/whales2human/pull/3).
Recompute on the same fixed windows without reissuing. These steps cannot
rescue a failed forecast. No new holdout or change to the main score.

## Before the revised source check

The [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/5#pullrequestreview-6430844941)
identified two forecasts using conflicting role-1 labels on March 31.
See [#21](https://github.com/DenisSergeevitch/whales2human/pull/21)
and [#66](https://github.com/DenisSergeevitch/whales2human/pull/66).
The original score at 5c3759b selected a view too soon.

On all seven development dates, compare role-1 calls from **different**
tags before choosing a view. Flag both rows for equal click count (at
least two) and every corresponding gap within 2 ms. Use no start offset.
This deliberately overexcludes possible coincidences. Keep the sequence
and the first forecast slot intact. Abstain if either B history is flagged
or if the otherwise scorable B target is flagged. Never substitute another
call. Print every matched pair, lost window and original and revised date
errors, deletions and challenges. Retain all other rules including May,
check that May output is identical and recount independently. Full-call
attribution is retrospective and cannot serve as a live feature. A
surviving label still need not identify the wearer. This checks sensitivity
on used outcomes and cannot restore a failed transfer.
