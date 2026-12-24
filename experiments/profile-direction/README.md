# Which voice gained in resemblance?

[Result](../../theories/failed/profile-direction.md) · [original plan](plan.md) ·
[post hoc checks](notes.md). Run from the repository root with a working
directory for data outside this repository. The scorer and synthetic tests
use only the Python standard library. The second calculation used Python
3.12.13 with NumPy 2.5.5, pandas 3.1.2 and SciPy 1.18.1.

```sh
curl -fL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o /tmp/DominicaCodas.csv
python3 -IB experiments/profile-direction/test_direction.py
python3 -IB experiments/profile-direction/score.py /tmp/DominicaCodas.csv > /tmp/voices.json
python3 -IB experiments/profile-direction/check.py /tmp/DominicaCodas.csv /tmp/voices.json
```

Both programs check the [S01](../../SOURCES.md#s01-dominica-dialogues)
digest. Shane Gero and the Dominica Sperm Whale Project collected and
annotated the recordings. Sharma et al. curated and released the data with
Project CETI. Separate CSV terms unclear. Download from the source and keep
the CSV and local output private. No manual joins or media needed.

Expect four tests, 288 retained calls, seven pair-days, shape .8650164,
duration .3946269, six third-voice rows and robustness .4639375.
The JSON includes call counts, missed ID pairs, full and deleted scores
(null means too little history), individual omissions and examples of flips.
The check uses the older [known filter](../contact_signals.py), a fresh
grouping, squared costs for both assignments and two graph calculations.
It checks each pair score, the dropped-date scores and all triple totals.
It shares the source labels and is a calculation check only. In its output
each bounds row gives A, missing date, flipped contrasts and the single-date
lower bound. All those lower bounds are zero. The union bound of 14 in
the final triple is checked separately. Retaining four pair-days on the
history screen gives .935705 vs .358805.

## Reusing the guard before scoring movement

For verified consecutive same-form five-click calls, pass two dictionaries
to `reference_axes(left, right)` in [score.py](score.py). Each maps earlier
ISO dates to call IDs to feature tuples for just one known candidate.
Use four natural log gap fractions and log duration in seconds as in
`read`. Do not include the prediction day. Pass current and preceding A
tuples to `decide(current, previous, axes)`. The first return value is +1
for B, −1 for C or None on a tie, lost support or disagreement. The second
gives every supported vote. The duration coordinate is ignored here.
Abstentions stay in the denominator. This checks only stability to deleting
a date. Other forms, including Mauritian eight-click calls, need their own
features and calibration before use.
