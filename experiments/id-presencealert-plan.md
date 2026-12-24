# Does a second PCM component improve day-level catalogue alerts?

[#1538](id-verifier-plan.md) and its [transfer test](id-verifier-transfer.md)
scored clips. #2145 required two reference dates. #2144 adjusted for
recording reuse. Here the unit is an enrolled name on a test day, with
no supplied test bundles or test candidate sets. Presence means at
least one annotated clip with that catalogue label on that date.
Absence only means no such label in the selected sample. Known outcomes
on these panels make this exploratory.

## Timing and support first

Use all 231 labelled 2005 clips and #2144 transitive PCM components.
Fit the unchanged #1538 full verifier on all earlier days only, starting
when cross-day pairs of both classes exist. Score all enrolled names
on each of seven days from Feb 1 through Mar 2. Support is 13 positive
and 21 absent name-days. Retain the single-clip last date, also report
without it (12 positives and 17 negatives). Eleven positives have at
least two components carrying that name. Components may contain more
than one label and remain correlated even when PCM does not overlap.
Too little support for calibrated false alarm rates.

## Frozen comparison before day aggregation

Use every test clip without label filtering. A unique top mean verifier
score >=.80 votes for its winner. Count at most one vote per name in
a component. Require votes from >=2 components for a day alert. Compare
any vote, two clips regardless of components and the second component
rule. Show alert precision, recall and false alerts per absent name-day,
per-day and per-name counts, omitted test days without refitting and how
often a present-name alert lacks two correctly labelled supporting
components. Labels enter only this diagnostic and scoring.

At the same daily alert count take names with highest single winning
score (maximum over unique clip wins, zero if never won) or highest
fraction of earlier recording days with a labelled clip of that name.
Split boundary ties fractionally. Require >=5 alerts, >=50% recall,
<=10% false alerts among absent opportunities, and more true alerts
than both daily matched controls overall and omitting each test day.
Keep refusals and report how often matched controls actually differ.

Stress test on #2143 latest galleries only, six days, removing each
test label in turn before fitting. Check votes against #2143. Use
all daily clips for alerts, count absent alerts per mask separately.
Only after scoring isolate the 115 hidden clips to count when the
same wrong winner repeats over >=2 components within a hidden name-day,
including whether that wrong name is present elsewhere among the day's
labels. Report masked denominators separately, never pooled as new days.
No tuning or inference of physical presence.
