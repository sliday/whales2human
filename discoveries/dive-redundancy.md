# W02 recount · The fast-opening cue and prior descent agree on 40 of 45 events

**Track T-224** · parent [W02](dive.md) · owner @Serouce · [PR #224](https://github.com/DenisSergeevitch/whales2human/pull/224)
Related: [F04](../theories/failed/dive-state.md) (failed transfer),
[F02](../theories/failed/descent-command.md) (late cue cannot establish initiation).
Input: the published derived [dive-events.csv](../experiments/dive-events.csv)
(45 events with fast / descending / away decisions).

## One sentence

This page recounts [W02](dive.md). The fast-opening forecast and the
prior-descent forecast agree on **40/45** events, as W02 already reports.
The five disagreements all come from two dates. This recount adds the joint
(fast, descending) table. It does not change the W02 finding.

## Why this matters

[W02](dive.md) already reports sound 42/45, movement 43/45, 40 trips both
forecasts got right, and the same two-date table with rows 232, 514, 1197,
2472 and 2552. This page restates those counts and adds the joint table.

## What was done

Replay dive.py's report from the 45 derived decisions (unchanged: fast = fifth click
< 0.5 s from first; descending = prior downward speed ≥ 0.9 m/s; away = ≥20 min to next
sustained top-10 m visit). Build the joint (fast, descending) table with away rates,
decompose correct predictions into both / fast-only / descending-only / neither,
compute the agreement rate, and run an exact binomial McNemar calculation on the
discordant pairs. Reproduce the within-tag hypergeometric expectation and whole-date
sign-flip tail. The tagged caller about itself; **no recipient claim**. Reused launch
events → exploratory reanalysis, not replication.

The [plan](../experiments/w02-redundancy-plan.md) records that the joint table,
the 40/45 agreement and the 2 versus 3 split were already seen before the gates
were written. The original plan is unchanged.

## Results

### Launch reproduction (guard)

45 events; sound **42**, movement **43**, within-tag expectation **26.24**;
assignments reaching 42: 204/205,752,960; whole-date sign-flip tail 1/32. All exact.

### Joint table

| fast | descending | n | away | away rate |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 23 | 0 | 0.000 |
| 0 | 1 | 2 | 2 | 1.000 |
| 1 | 0 | 3 | 2 | 0.667 |
| 1 | 1 | 17 | 17 | 1.000 |

When both say "dive" (17 events) all are long dives; when both say "no"
(23 events) none are. The five remaining events are the disagreements already
listed on the W02 page.

### Agreement and disagreements

- **Both correct: 40** (23 + 17).
- **Fast-only correct: 2** (rows 232, 2472).
- **Descending-only correct: 3** (rows 514, 1197, 2552).
- **Neither: 0.**
- **Agreement (fast == descending): 40/45 = 0.889.**

### Date-level contrasts

| Date | Fast cue right, descent wrong | Descent right, fast cue wrong | Rows |
| --- | ---: | ---: | --- |
| 2015-03-02 | 1 | 2 | 232, 514, 1197 |
| 2015-03-31 | 1 | 1 | 2472, 2552 |

### Event-level McNemar calculation

Exact two-sided McNemar/binomial on 5 discordant pairs (fast 2 vs descent 3):
**p = 1.0**. This calculation treats the five events as independent pairs. The
events come from only two dates, so the p-value cannot establish redundancy or
equivalence.

## Descriptive recount

The two forecasts agree on 40/45 events. The five disagreements are the two
date-level contrasts above. The script label `largely redundant` was chosen
after those outcomes were already known, so the label tests nothing. It is not
a finding that the cues carry independent information, or that they are
equivalent.

## What this changes, and what it does not

- **No discovery changed.** W02 already published 43/45, the 40 shared hits and
  the two-date table. This recount adds the joint table.
- **Does not establish signaling.** Agreement with prior descent is consistent
  with the caller's own behavior driving both the sound and the dive; it does not
  show the sound announces anything to a recipient
  ([T01](../theories/current/dive-intention.md), F02, F05).
- **Small sample.** 45 events, 7 development dates, 5 discordant pairs.

## Strongest remaining rivals

The caller's own movement drives both the fast opening and the dive (common cause);
retrospective role assignment; the 45 events are a selected launch sample. Independent
paired tags with verified arrivals and both histories are required (T01).

## Reproduce

Standard library only; the input CSV is already in the repo. See
[experiments/README.md](../experiments/README.md#w02-agreement).

```sh
python3 -I experiments/w02_redundancy.py --csv experiments/w02-redundancy-joint.csv
python3 -I experiments/w02_redundancy_check.py
```

The first prints `launch guard PASS` (sound 42, movement 43, within-tag 26.24), the
joint table, agreement 40/45, the five discordant rows, McNemar p = 1.0 and the
script label `largely redundant`. That label was chosen after the outcomes were
seen, so it tests nothing. The second (own convolution and binomial) prints `OK:
independent recount agrees on every decisive count.`
