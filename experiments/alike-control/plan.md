# Plan: would the "alike codas, alike moves" test notice people?

Written on 2026-12-23, before any gesture was compared with any kind of remark. Design: Claude Fable 5.2.
Code and checks: Claude Opus 5.6 through Claude Code. Owner @solucas1.

## Question

[T-1079](../../theories/failed/same-call.md) asked whether a listener moves alike after alike codas. It said no
(p = .29 on 2,071 codas). It is our broadest test of whether the *kind* of sound matters to a listener's movement.
Its power was measured with planted pushes that were the same for every listener. No real listener was ever put through it.
**Would it say yes for people, who do hear and do answer with their heads and hands?**

| Explanation of T-1079's failure | What people should show |
| --- | --- |
| The test can see a real listener, and the whales gave it nothing that strong | It says yes for people |
| The test cannot see answers as loose as real ones | It says no for people too |

Two notions of "alike" are tried, because the whale test had only the form of a coda and not its use:
**kind** (what the remark does: a question, a suggestion) and **form** (how long it is). If kind passes and form fails,
the whale failure covers only codes in which alike rhythm means alike use.

**Closest results.** [#2374](https://github.com/DenisSergeevitch/whales2human/pull/2374) by @NikitaZhidkov ran T-286
(any sudden movement within 2 s) on the same meetings and found it blind. It did not split remarks by kind and leaves
the other movement tests open. [T-1419](../../theories/current/human-control.md) used kinds of remark to forecast
the next remark, not movement. [T-891](../../theories/current/injected-response.md) planted responses in whale records.
**Shared material:** the 46 meetings of 15 groups with head gestures are those of #2374, so this is **exploratory**.
Already seen there: how often people nod around remarks as a whole. Not seen: any gesture by kind of remark.
No whale recording is scored again.

## Data

[AMI Meeting Corpus](../../SOURCES.md#sami-human-meetings), manual annotations 1.6.2, CC BY 4.0, SHA-256
`b56e5babb2496b8795deeeda7e71178d7fbc9963f94276cf2a3f4b56ebbc9f9d`. Layers: words, dialogue acts, head gestures,
hand gestures, movement.

- **Call:** one person's words with pauses under 0.5 s, as in T-1419. **Kind:** T-1419's six groups of dialogue acts,
  taken from the last word: backchannel; stall or fragment; inform; assess or comment; suggest or offer; ask.
  A word outside any act counts as a fragment. **Form:** natural logs of the length in seconds (at least 0.05) and of the number of words.
- **Listener:** one person. **Heard calls:** those of the other three.
- **Usable call:** the listener is annotated, and never `off_camera`, from 15 s before its start to 5 s after its end.
  Annotated means between the first start and the last end in that person's head-gesture file.
- **Five measures**, each the share of a window covered: (1) `concord_signal`, (2) every other head gesture except
  `no_comm_head` and `off_camera`, (3) `no_comm_head`, (4) any hand gesture, (5) any event of the movement layer.
  Names of layers 4 and 5 are from memory. They are checked by counting elements, before any join, and a change is noted below.

## The test, taken from T-1079

The functions of [same_call.py](../same-call/same_call.py) are imported and not copied. Only the input differs.

- Outcome: a measure's share in [u, u+5) minus its share in [u−3, u). **After:** u is the end of the last word.
  **Before:** u is 5 s ahead of the first word.
- Own past, 19 numbers: the five measures in [u−3, u), [u−5, u) and [u−10, u−5); ln(1 + n) of the listener's own and of
  others' calls that ended in the last 60 s; ln(1 + seconds) since the exchange began; ln(1 + seconds) since the meeting began,
  in the place of depth. Ridge fit on the other listeners, leftovers limited to ±4,
  each exchange's mean and straight-line drift removed.
- Likeness by kind: 1 for the same kind, else 0. By form: exp(−d²/(2 · 0.25²)), d between the two pairs of logs.
  The 0.25 is a choice, made without data.
- Score, rotations and the three steps are T-1079's: largest of five at p ≤ .01; after above before at p ≤ .05;
  without the largest date p ≤ .05. We use 2,000 rotations in place of 20,000.

**One sample copies the whales:** 14 dates, 11 listeners, 76 exchanges, 2,071 calls, sizes per date as in
[output.txt](../same-call/output.txt). A date is one meeting. Draw 11 of the 15 groups, one person from each.
The person with three dates (108, 225, 251 calls) needs a group with three usable meetings and the one with two (40, 29)
a group with two; both are drawn first. The largest date (852) uses all meetings of its person, exchanges being shared out by
usable calls. Other dates use one random meeting. An exchange is a run of consecutive usable calls. Sizes within a date are as
equal as possible and the spare calls are spread at random between exchanges. If a meeting has too few calls, its
exchanges shrink equally, and those under five calls are dropped. The share of 2,071 reached is reported.

100 samples, generator seeded with [20261224, sample, use].

**Strangers:** the same listeners and gestures with the calls of three random people of a random meeting of a group outside the sample,
on the clock of the meeting. Nobody answers anybody.

**Gate, before any real pairing is opened.** 40 samples of strangers as they are, and 40 with planted answers: a 1.5 s
`concord_signal` from 0.5 s after 30% of the calls of three random kinds, or, for form, of the calls shorter
than the sample's median. Pass, for each likeness: yes in at least 80% planted and at most 10% unplanted.
A likeness that fails its gate is not scored.

## Rule, for kind and for form apart

- **Sees people:** yes in at least 80 of 100 samples and in at most 10 with strangers.
- **Blind:** yes in fewer than 50. **Unreliable:** anything else, or strangers above 10.

We expect "unreliable" for kind and "blind" for form.

Reported beside it, never deciding: each step's share; how often step 1 gives p > .05, the whale verdict; the same with the
pairing broken for half and three quarters of the calls (their movement swapped among themselves inside an exchange);
form at 0.1 and 0.5; measures (1) and (2) merged into any head gesture; only calls during and after which
the listener is silent for 5 s; a window that opens at the first word.

**Do not score if** dialogue acts are missing in over a third of the 46 meetings, samples reach under half of 2,071 calls
on average, fewer than 11 groups can serve, or both gates fail. Then the counts and the reason are the result.

## What it cannot show

People see each other, and the annotators named a nod after its use. Shares of labelled events have less noise than a tag's
sensors, so people are the easy case. "Sees" would not show that whales do not listen, only that an answer as regular as
people's would have shown. "Blind" means the failure of T-1079 says little about listeners.

## Settled after counting elements, before any join

2026-12-23. The counts are of files, types and usable calls. No gesture was set beside a call.

- Hand gestures exist for 61 people in few meetings, so only 4 groups would qualify. That layer is dropped.
- The movement layer covers all 46 meetings. Its commonest type is `sit`, the resting state. So the five measures are:
  (1) `concord_signal`, (2) other head gestures, (3) `no_comm_head`, (4) `take_notes`, (5) any other movement except `sit`.
- `off_camera` in the movement layer also makes a call unusable.
- 170 people in the 46 meetings have both layers, from 15 groups. Dialogue acts exist for all. A sample reaches 83% of the 2,071 calls on average
  (55 to 100%), above the limit of half.

## Changed after the first score

2026-12-23. Named so that the first numbers stay visible.

- **A mistake.** In some samples a rare movement never occurs, or occurs only on the largest date. Its spread is zero and its score was
  rounding noise. Seen in one listener only, it has no pairs and the same happens. A measure seen in fewer than two listeners,
  with or without the largest date, is now replaced by a copy of measure (3), so that four are tried. We found it when a variant with empty measures said yes
  in 100 of 100. The gate and the score were run twice more. First run, yes: gate 1, 40, 2 and 38 of 40; people 3 and 3 of 100, strangers 2 and 3 of 100
  (commits `Gate passed before scoring` and `Score: blind to people`). Second run, with only the
  first half of the repair: gate 0, 40, 1 and 38; people 1 and 1, strangers 1 and 2. Third run, in `output.txt`: the same counts. No verdict changed.
- The sum over pairs is computed from a factor of the likeness and not from the table of all pairs. `--self-check` compares the two.
- Not run: the pairing broken for half and three quarters of the calls. It was meant to find how weak an answer the test still sees, and it saw none.
- Added: strangers beside each variant, and [posthoc.py](posthoc.py), all of it chosen after the score.
- The variant with one measure for all head gestures first included `no_comm_head` by a slip in the code, which made it cover all time. The numbers in
  [more.txt](more.txt) are from the rule as written above.

## Changed after an independent review

2026-12-24. Claude Fable 5.2 reviewed the published version. Everything was run again after these repairs. The numbers before them are in commit `1ef2d9177`.

- A person is the `global_name` of `corpusResources/meetings.xml`. Before, it was group and seat letter, and people changed seats in IS1000, IS1001, IS1003 and IS1008.
- A number of the own past whose spread is below 1e-9 among the listeners the forecast is fitted on is left out for the listener it is made for.
- The call itself no longer counts among the others' calls of the last 60 s, as in T-1079.
- Annotated means inside both the head-gesture and the movement file.
- `posthoc.py`: exchanges of 27 usable calls in a row, 2,000 rotations for all hearings and 500 for shares, six equal classes of duration for length.
  New: 6, 11 and 15 listeners, one from a group, with all their hearings.
- Yes, before and after: gate 0, 40, 1, 38 and 0, 40, 0, 36 of 40. People 1, 1 and 6, 1 of 100. Strangers 1, 2 and 0, 1.
