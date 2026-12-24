# T-211 · Five clicks when the movement vote is close

**Only three of 34 excursions had a close movement vote.** The sound update
reduced Brier loss from **0.183673 to 0.169587**, but strengthening the same
vote from movement alone reduced it to **0.074380**. On the only excursion
where the updates differed, the sound changed a correct stay forecast into
an incorrect return forecast. Fast openings and returns each appeared on
just one date, below the planned floor of two apiece. The earlier motion majority was correct on all 34/34 trips, as reported in the
[long-return result](../theories/failed/long-return.md). The confidence rival
strengthens that majority, so it also moves in the correct direction on every
row. Because tempo applies the same odds step at click five, it could only tie
or lose to that rival on this table; a win was impossible here. New records
must include trips where the motion majority is wrong to test whether tempo
adds value.

## Three forecasts

[The plan](stay-close-vote-plan.md) selected the primary excursions from
the [#211 manifest](long-return.csv) with a 2–3 or 3–2 vote among five
movement neighbors from other dates. The movement features end one second
before the first click. The acoustic update becomes available at click five,
while the measured whale is below 10 m. It doubles stay odds after a fast
opening (<500 ms) and halves them after a slower one. The confidence control
uses the same odds-doubling step toward the motion majority, applied at the
pre-call movement vote. Tempo uses that same step at click five, so the
adjustment is identical but registration occurs at different times. A stay means at least
20 more minutes before a sustained five-second visit to the top 10 m.

| Date | S01 row | W02 row on same excursion | Votes for stay | Opening | Outcome | Motion | Confidence | Sound |
| --- | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: |
| 2014-04-16 | 3132 | 3130 | 3 | Fast | Stay | 4/7 | 8/11 | 8/11 |
| 2014-04-24 | 3307 | 3306 | 2 | Slow | Return | 3/7 | 3/11 | 3/11 |
| 2015-03-02 | 224 | — | 3 | Slow | Stay | 4/7 | 8/11 | 2/5 |

The three scored excursions have one row each. Thirty of the other 31 primary excursions had unanimous votes and
one had a 4–1 vote.
Across all 34, #211 had identified 25 W02 excursion links. Two of the
three scored cases have such a link. At a probability threshold of
one half, only sound misses, on row 224. The parent study reports that
the wearer was already descending at 1.53 m/s and pitched 61° down
before the cue on that excursion.

| Sample | Motion Brier | Confidence Brier | Sound Brier | Sound gain vs motion | Sound gain vs confidence |
| --- | ---: | ---: | ---: | ---: | ---: |
| All three dates | 0.183673 | 0.074380 | 0.169587 | +0.014087 | −0.095207 |
| Omit April 16, 2014 | 0.183673 | 0.074380 | 0.217190 | −0.033517 | −0.142810 |
| Omit April 24, 2014 | 0.183673 | 0.074380 | 0.217190 | −0.033517 | −0.142810 |
| Omit March 2, 2015 | 0.183673 | 0.074380 | 0.074380 | +0.109293 | 0.000000 |
| Remove W02 excursion links | 0.183673 | 0.074380 | 0.360000 | −0.176327 | −0.285620 |

Scores average losses within date and then give each date equal weight.
Removing dates changes only which fixed predictions are scored. The
published manifest lacks the neighbor features needed to refit them.
Whole-date sign flips match or exceed the gains in 4/8 arrangements
against raw motion and 8/8 against confidence. At three dates these counts
describe sensitivity to the signs.

## Input and rules

Use rows with `sample=primary` from `long-return.csv` and take their published
`fast` and `away` flags as the timing and outcome decisions. The primary
sample has one tag per date and one selected prefix per excursion. It
inherits #211's non-wearer role, near-click and copy screens, its trailing
five-sample pressure median at 10 Hz, a prior shallow visit, depth >10 m
at click five and the 1,205 s follow-up gate. The original screen uses
the earliest qualifying fifth click per excursion. The result recovers
neither rejected prefixes nor unannotated clicks. The [parent plan](long-return-plan.md)
and [its implementation notes](long-return-checks.md) record the exact
call, tag attachment and follow-up decisions.

In [#211's code](long_return.py), `pre_votes` is the number of stays
among the five closest primary trips from other dates with valid
pre-call features. Distance sums squared differences in speed, depth,
pitch and elapsed time since the end of the last completed shallow visit,
scaled by 0.5 m/s, 30 m, 15° and 120 s. Ties are ordered by tag and source
row. On the 10 Hz grid speed uses the five seconds ending approximately
one second before click one. Depth and time since the last shallow
visit use that endpoint and pitch averages the ten samples through it.
For the close-vote readout, retain only `pre_votes=2` or `pre_votes=3`
and treat other or missing counts as abstentions. One virtual stay
and one virtual return give the motion probability `(pre_votes + 1)/7`.
For the confidence update, multiply its odds by 2 if the vote favors a
stay and divide by 2 otherwise. For sound, apply the same changes when
`fast=1` and `fast=0`, respectively. Convert back to probability and
square its error against `away`. The reuse check excludes rows with a
nonempty `w02_row`. Dates with no retained cases contribute no average.
For each contrast, count every assignment of a plus or minus sign to
the date gains whose mean is at least the observed mean, including ties.

## Evidence and replay

The [existing #211 results](../theories/failed/long-return.md) stay in
place. This is an exploratory comparison using their spent data and
roles. A non-focal annotation on the wearer's tag leaves sender identity
and hearing unresolved. The table cannot locate the cue's arrival at a
second animal or separate the cue from shared dive activity. A decisive
follow-up needs both tempos and outcomes on multiple new paired dates
with closely matched movement in both animals and bounded sound arrival.

Run from the repository root with Python 3.11 and its standard library.

```sh
python -I experiments/stay_close_vote.py
```

The script checks the manifest SHA-256 in the plan and prints the three
scored rows, every forecast miss, date sensitivities and support counts.
An independent recount used direct integer odds and squared errors from
the same pinned manifest. These are derived decisions from the Dominica
Sperm Whale Project recordings, the dialogue coding of [Sharma et al.
(S01)](../SOURCES.md#s01-dominica-dialogues), and [Jacobs et al.'s v2 tag
data (S06, CC BY 4.0)](../SOURCES.md#s06-depth-and-posture). [Assayag et al.'s
reannotations (S19A)](../SOURCES.md#s19a-retagged-deployment) informed #211's
source checks. No external input was read. See the linked ledger for terms.

@SeiOkami · [#1696](https://github.com/DenisSergeevitch/whales2human/pull/1696)
