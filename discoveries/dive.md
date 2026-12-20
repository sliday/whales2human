# W02 · Five clicks and a long dive

**The first five clicks gave a useful clue to how long the caller would stay down.** That clue might be available to another whale. We have yet to show that a listener uses it.

For each of 45 excursions off Dominica, take the first eligible call assigned to the whale wearing the tag. When its fifth click arrived, the tag had to be deeper than 10 m. Start the clock there. A return means spending five continuous seconds at 10 m or shallower.

| First to fifth click | Away at least 20 min | Back sooner | Median time to return |
| --- | ---: | ---: | ---: |
| Under 0.5 s | **19** | 1 | 46.1 min |
| At least 0.5 s | **2** | 23 | 2.3 min |

## The five trips that matter most

A simple forecast gets **42 of 45** right. Exchanging fast and slow labels among excursions recorded by the same instrument gives **26.24** correct on average. The calls come from 12 instruments over seven dates. Five dates have a nonzero advantage over the exchange baseline. All five favor the sound forecast. Flipping whole date effects gives one equally favorable arrangement in 32.

A second forecast asks only whether the tag was already descending at least 0.9 m/s before the call. It gets **43 of 45** right. Both forecasts were right on 40 trips. Their five disagreements all come from two days.

| Date | Sound alone right | Movement alone right | Rows in the dialogue CSV |
| --- | ---: | ---: | --- |
| 2 March 2015 | 1 | 2 | 232, 514, 1197 |
| 31 March 2015 | 1 | 1 | 2472, 2552 |

These are the trips a critic should examine first. A large raw association leaves little information about whether the sound adds anything once the animal's motion is known.

## How we read the tag

- Use the development dates and usable tag-wearer assignments with at least five clicks. Exclude ambiguous duplicate assignments and conflicting click times. An excursion runs between sustained visits to the shallow band. Require at least 20 minutes plus five seconds of future coverage.
- Use the trailing median of five 10 Hz pressure samples. Estimate descent speed from the change between six seconds and one second before the first click. Pressure increases with depth.
- The [event manifest](../experiments/dive-events.csv) fixes the 45 selected calls. Row numbers include the header as row one. The [replay](../experiments/README.md#dive-forecasts) reconstructs all three decisions on these rows. It leaves the original call selection fixed.

The half-second rule and the 20-minute horizon were specified after earlier explorations of these dates. The longest short trip had 13.43 minutes remaining and the shortest long trip 36.44 minutes. A wide range of cutoffs would separate them. There is no basis for a precise time message. Repeated tags may capture the same exchange, and a tag label can misidentify the caller.

## Hold earlier movement fixed

We reconstructed all 45 decisions from the source files. In an exploratory
[second comparison](../experiments/dive_conditional.py), we exchanged fast
labels within each tag **and** prior descent class. Expected sound hits
rose from 26.24 to **40.80**. Of 80 possible assignments, 32 gave the
observed 42 hits and 48 gave 40.

Only five trips on one tag could change that score. On `sw061b`, rows
232, 459, 514, 800 and 942 fell below the speed threshold. Two openings
were fast. Only row 232 preceded a long absence. Four of ten ways to
place the two fast labels include that trip. The comparison assumes
exchangeable trips within each group. It leaves continuous speed and
shared activity unresolved.

Even with all outcomes visible, the best of 16 binary rules on the two
flags scored 44 against 43 for descent. Removing March 31 erased the gain.
We fitted cell majorities on six dates and tested on the seventh in turn.
Both methods scored 43/45. Movement missed rows 232 and 2472.
The joint rule missed 514 and 2472.

With equal weight per date, the joint probability forecast reduced mean
squared error from 0.03190 to 0.01761. The same 32 assignments matched
that improvement. Removing rows 2100 and 2152 after the
[voice challenge](https://github.com/DenisSergeevitch/whales2human/pull/71)
left both methods at 41/43 and the same 32/80 comparison.

We cannot separate an added effect of sound from prior descent with
these two flags. The [departure check](../theories/failed/fast-departure.md)
starts from all qualifying trips on these tags, including those without a call.

[Sharma et al. dialogue records](../SOURCES.md#s01-dominica-dialogues) · [Jacobs et al. sensor data](../SOURCES.md#s06-depth-and-posture) · [The posture counterexample](../theories/failed/descent-command.md) · [How to test for a listener response](../theories/current/dive-intention.md)
