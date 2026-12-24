# Does a second voice predict the position of the middle click?

2026-12-22 · @Dmitlaw with OpenAI Codex · [T02](../../theories/current/shared-rhythm.md) · Exploratory, before scoring

[T-1542](../../theories/failed/pace-bracket.md) tried to pick a first gap on
the same Dominica dates. [T-355](../../theories/current/dialogue-return.md)
used shape to choose a speed, [T-473](../../theories/failed/rubato-pull.md)
tested duration and [T-1443](../../theories/failed/wearer-heard-type.md)
tested type. On those reused 2014–16 encounters we ask whether moving the
**fraction of time up to click three in the first five** toward the other
voice beats moving it just as far proportionally toward an older call of
the returning voice. Doubling every gap leaves this quantity unchanged.
[T-817](../../theories/current/coda-817.md) compared the two halves within
calls in different catalogues. We forecast across calls.

## What we know and what we will use

I read the above results, other aggregate scores, source documentation,
reader code, the CSV header and inventories. I checked the file hashes.
I have not scored this contrast or inspected raw target sequences. Every
date has been used here before. No fitting, reserved group or new animals
claimed. Keep tags, excerpts, S01/S06 and reannotations together according
to the [register](../../tools/encounters.csv). Repeated animals and social
units can connect groups. Restrict conclusions to these recordings.

* Verify [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV SHA-256
  `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
  Primary dates and single included tags as in T-1542, year then month/day
  and tag suffix after sw. 2014 04/16 106a, 04/24 114b, 04/29 119a.
  2015 03/02 061b, 03/19 078a, 03/26 085a, 03/31 090a.
  Later check, unchanged rule, 2015 04/07 097a, 04/10 100a,
  2016 04/12 103a, 04/24 115b, 05/12 133a, 05/13 134a.
  Exclude 2015-04-01 (091a/b) as potentially continuous with March.
  Use the register by tag, no partial dates. Following
  [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654),
  join dates up to three days apart, so April 7/10, May 12/13 and the
  following May pair each count as one group.
* Separate field check on [S04](../../SOURCES.md#s04-may-recordings),
  2018 May 20/23. Verify the 27 workbook hashes in
  [inputs.sha256](../inputs.sha256), which omit three duplicate views.
  Take the [#33 primary panel](../next_role_transfer.py), sw140b Coda
  11, 12, 13, 14, 25 and sw143a Coda 1–7 and 9. This omits the alternate
  tag, eight sheets with blank roles and two disputed sheets. Read Sheet1,
  ignoring header and empty rows. Use column A count, B role and the
  indicated number of arrival times in seconds starting at E.
* Keep all views for the double-credit check only. In S19A use TsTo in
  seconds and add ICI1 onward through nClicks minus one. Round each source
  time or gap separately to integer microseconds, nearest with ties to
  even, before adding or differencing. Stop for non-increasing clicks
  or missing marks within declared counts on selected views. Within each
  tag and exact REC (S04 workbook stem) start afresh. Order by start then
  source line, header = 1. No links across a gap over 30 s between starts,
  including breaks of hundreds of seconds in truncated
  [sw061b00](../../theories/current/quiet-recruit.md).
  Focal 1 is B and 0 is A, pooling other voices. Ignore unlabelled rows.
  These are provisional annotation roles on one recorder. No conclusion
  about attachment, identities, sound paths or what reached a listener.

## Issue the forecast before measuring the answer

Use only the first five marks of each series. Define s as 100 times
(click 3 − click 1) / (click 5 − click 1), in percentage points.
At each B start X assume its role and first mark are given. Take the
last two strictly earlier B starts Q then P, both within 30 s. Each
must already have five marks strictly before X. Take the latest A start
strictly between P and X. Its fifth mark must arrive on this recorder
at least 100 ms before X. Never skip a short or late row to find a
better one. Abstain on tied starts involving Q, P, A or X in this record.
No information about X after its first click enters this decision.

Forecast s(X) three ways, writing letters for their s values.

1. Repeat P.
2. Smooth toward B's older Q with (3P + Q)/4.
3. Predict a pull toward A with (3P + A)/4.

The quarter step tests partial adjustment, holding the weight on P
fixed against smoothing. For example P = 60, Q = 56, A = 64 gives 60,
59 and 61. The rival is return to B's local rhythm and a common bout
state. Use any series with five marks by X + 2 s inclusive, even if it
continues. Censor shorter or later targets separately by A above, below
or equal to P. A missing mark cannot show silence.

After issuing, exclude cases where Q, P or X has a disputed focal credit
by the [T-896 screen](../omnibus_form.py), another Focal 1 on a different
tag that day with equal count and every gap differing by strictly less
than 2 ms. Then exclude if any first-five mark of any of Q, P, A, X lies
within 2 ms inclusive of a mark in a different row in the same record.
Report both losses separately by cue direction. This retrospective screen
cannot rule out echoes or wrong assignments and can select on the answer.
Show the unscreened score too. Change all future marks after X to check
the forecast is unchanged.

## Comparison and stopping rule

For each panel average absolute error within date, then dates within
group, then nonempty groups equally. Report wins, ties and misses versus
both alternatives, date scores and leave-one-group-out gains. Score a
control by cyclically shifting the A shares among scored cases within each
tag, record and continuous run (break at start gaps over 30 s), ordered
by X then line. Keep all other terms. Draw 1,999 shifts, using Python
Random(817), reset per panel, one randrange(n) per sorted (date, tag,
record, run number from 1) block including singletons per draw. Use A
at index (i + shift) modulo n. Report movable counts, mean null loss
and (1 + number with error no larger than observed)/2000. This preserves
local repertoire, with no assumption that a long run is stationary.

Require ≥30 scored starts on ≥4 primary dates, else inconclusive.
With that support retire the quarter step if it saves less than 0.25
points against either alternative, about 2.5 ms over a one-second span.
Otherwise require positive savings against both after every group
deletion, shift tail ≤.05 and positive savings against both on ≥10 later
starts spanning ≥2 groups in aggregate. Missing guards leave it open.
May is reported separately regardless of the result. One group cannot
establish transfer.

Check whether P was already closer to A than Q was, and repeat the
comparison where P's fifth mark strictly preceded A's first. Also bound
what any single pull weight in [0,1] could save over P in hindsight.
Minimize the same absolute loss at the endpoints and at every in-range
(X − P)/(A − P) with A different from P, separately by panel. This gives
an optimistic bound, never a replacement rule. Rebuild cases and errors
independently. Keep all misses in the replay and document examples.

Run with Python 3.12 and xlrd 2.0.2, keeping both inputs outside the tree.

```sh
python3 -I experiments/coda-midpoint/score.py "$D/retagged.csv" "$D/S04" --cases
python3 -I experiments/coda-midpoint/check.py "$D/retagged.csv" "$D/S04"
```

## 2026-12-22 input stop, before forming any cases

The completeness check stopped on 14 S19A rows (12 on selected tags).
A direct column scan also stopped at absent ICI41 for line 396, whose
declared count is 54. First nonpositive or unavailable gaps occur on
CSV lines 110, 156, 182, 396, 465, 555, 1637, 1644, 1645, 1802, 2860,
3313, 3368 and 3641. No forecasts, outcomes or pairings inspected.
S04 passed. The initial all-complete reading cannot run on this input.

Adopt the [prefix convention](../wearer-join-plan.md) for S19A. Stop
accumulating at the first nonpositive or absent gap. Keep each start in
order and every known mark for collision checks. Require the original
five marks for forecasts and follow-up. For the screened score, after
follow-up and before checking dual credits, drop any quartet with an
incomplete row anywhere among its four series, even beyond click five.
Only complete rows can establish matching full gap trains. Give a
sensitivity excluding any run containing any incomplete row. Use source
decimal strings for the CSV and shortest round-trip decimal strings
for numeric sheet cells. Validate labels, headers and the 14 line numbers.
The screens never alter which earlier starts were used.

For reproducible reporting test exclusions in order of missing history,
incomplete earlier five, no intervening A, late or short A, then ties.
Score the first five by the 2 s limit only on X. A pre-existing move
is counted if P is strictly nearer A than Q is. Use the same convention
for wins against both baselines individually. For the shift tail treat
losses within 1e-12 points as equal. Report the smallest minimizing
weight in the hindsight check. No change to panels, forecast or verdict.

## 2026-12-22 precision check, before seeing scores

The first run stopped at the line-number assertion. The checker built
a candidate set in memory but stopped at the same assertion before
reporting any count, locator or score. Fourteen rows fail on raw fields.
At the planned microsecond precision, five additional rows (106, 1843,
3137, 3165, 3462) have a positive gap that rounds to zero. On 555,
1644 and 2860 truncation moves earlier. Validate all 19 truncated rows
on this grid. The original accumulation rule and all gates stand.

Since tiny intervals can distort the share even when positive, also
report a diagnostic dropping screened quartets where any of the first
four gaps of any series is under 15 ms, the floor used by
[T-817](../../theories/current/coda-817.md). It cannot rescue the test.
