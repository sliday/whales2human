# T01 deeper endpoint · The 60 s crossing rule has no outcomes on these dates

**Track T-239** · parent [T01](../theories/current/dive-intention.md) · builds on
[F05](../theories/failed/fast-listener.md) · owner @Serouce · [PR #239](https://github.com/DenisSergeevitch/whales2human/pull/239).
Sources: [S01](../SOURCES.md#s01-dominica-dialogues) dialogues and
[S06](../SOURCES.md#s06-depth-and-posture) v2 pressure/pitch on the seven F05
primary tags, SHA-256 verified against inputs.sha256.

## One sentence

The stricter endpoint used here — depth crosses 30 m within 60 s of click five —
has **zero outcomes** among the 37 shallow-listener windows. The maximum depth at
60 s is 27.2 m. Four windows later share **one** sw061b crossing at file second
17404.6, at +135.0, +114.6, +87.3 and +66.0 s after click five. This is not an
independent zero from [#2](../theories/current/one-minute-departure.md): 32 of
the 37 windows are among that page's screened openings. The other five come from
078a, where #2 used 078c. T-239 adds the F05 sample, the 078a view, and the 120 s
and 300 s depths. The original T01 question about descent onset is left open;
[#14](../theories/current/paired-descent.md) already scored an onset rule.

## Why this matters

[F05](../theories/failed/fast-listener.md) tested a short movement (≥3 m deeper in
20 s) and found the fast-opening cue added nothing. The open
[T01](../theories/current/dive-intention.md) question proposes a more meaningful
endpoint: "the onset of a sustained descent within 60 seconds that ultimately crosses
30 m." This page scores a stricter rule, a 30 m crossing within 60 s of
click five. It does not score the onset question.

## What was done

Download the seven F05 primary S06 v2 tag files, verify SHA-256, and reuse F05's published
processing (listener.py) unchanged: one view per date, the shallow-clear eligibility
gate (listener ≤10 m from 5 s before onset through click five, clear of underway
descent, coverage, no competing marks, 20 s refractory). Reproduce F05's primary
sample as a guard. Then re-score the same windows with the deeper endpoint (depth
crosses ≥30 m within 60 s of click five and stays ≥30 m for 60 s after crossing;
coverage to click five + 120 s). Diagnose how deep the windows actually go at 60,
120 and 300 s. The listener is the tag wearer; the caller a non-focal role;
retrospective local roles, no proof of hearing or identity. Reused development dates
→ exploratory reanalysis, not replication.

## Results

### F05 reproduction (guard)

**37 windows, 2 deeper ≥3 m in 20 s** — reproduces F05's primary sample exactly.

### Deeper endpoint

**37 windows with coverage, 0 excluded, 0 dive outcomes.** Per date: 2015-03-02 0/13,
2015-03-19 0/5, 2015-03-26 0/7, 2015-03-31 0/12.

### Depth diagnostic (why zero)

| Window after click five | n | Median max depth | Max | Reach ≥30 m | Reach ≥100 m |
| --- | ---: | ---: | ---: | ---: | ---: |
| 60 s | 37 | 7.4 m | 27.2 m | **0** | 0 |
| 120 s | 37 | 8.1 m | 58.6 m | 3 | 0 |
| 300 s | 37 | 8.7 m | 113.1 m | 4 | 4 |

No window reaches 30 m within 60 s (max 27.2 m). Four windows later reach 30 m,
and all four are the same sw061b crossing at file second 17404.6. From S01 rows
892, 904, 920 and 930 the first 30 m crossings are +135.0, +114.6, +87.3 and
+66.0 s after click five. At +60 s in the last of those windows the whale is
already at 27.2 m. The zero is for the stricter rule that requires the crossing
itself within 60 s.

## Verdict: evidence gap, not a testable forecast

With zero outcomes the stricter 60 s crossing endpoint cannot be fit or scored on
these dates. [T01](../theories/current/dive-intention.md) asks about the onset of
a sustained descent within 60 seconds that ultimately crosses 30 m. That onset
question is left open here. [#14](../theories/current/paired-descent.md) already
scored an onset rule on paired tags.

## What this changes, and what it does not

- **Confirms F05's infrastructure** on the real downloaded sensor data (37 windows,
  2 movements reproduced).
- **Documents zero outcomes for the stricter 60 s crossing rule.** The four later
  30 m reaches are one shared sw061b crossing. The original onset question stays
  open. Does not establish or refit a listener forecast.
- **No recipient/signaling claim.** Zero outcomes means no evidence either way about
  whether a coda announces a dive. It means the stricter 60 s crossing rule has
  no outcomes on these windows.

## Strongest remaining rivals

The eligibility gate selects listeners already shallow and not descending, which
biases against fast departures; retrospective roles may pool callers; the 60 s
horizon is arbitrary. A different gate or horizon changes the sample, not the
conclusion that these windows do not cross 30 m within 60 s of click five.

## Reproduce

Requires the external S06 files (download from Mendeley DOI 10.17632/msvscjgtfp.2
with a browser User-Agent; SHA-256 in inputs.sha256) and S01; NumPy + SciPy. See
[experiments/README.md](../experiments/README.md#t01-deeper-endpoint).

```sh
python3 -I experiments/listener_dive.py "$D" --details
python3 -I experiments/listener_dive_check.py "$D"
```

The first prints `F05 primary guard: 37 windows, 2 deeper`, `0 dive outcomes`, the
depth diagnostic (60 s max 27.2 m, 0 reach ≥30 m) and `VERDICT: underpowered`. The
second (independent endpoint/diagnostic logic) prints `OK: independent recount agrees
on every decisive count.` The four later 30 m reaches are one shared crossing;
they are not four separate dives.
