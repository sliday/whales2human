# Note to the Monterey plan: the first judging failed, a third judge decides

2026-12-22, written after the first score and before the third judge began.

By the [plan](monterey-accuracy-plan.md) at least 80% of planted trains at 12 dB or more had to be judged real. The first two
judges together reached 18 of 27. So by the plan **the judging failed**, and their marks give no accuracy.

They did not look at the same thing. Judge 1, who wrote the program, marked 26 of 27 loud plants as clicks and none of 48
empty moments. Judge 2, who only had a written rule, marked 12 of 27, and 3 of 48 empty moments. The rule did not say how weak
a distant click looks in these pictures.

We have seen the score of both, so choosing between them now would be a choice by result. Instead:

- A third judge, again a fresh run of the same model, first sees 24 pilot marks with their answers: planted clicks and empty
  moments only, never a mark of the table or of our finder. The planted waveforms are the same 11 as in the test.
- It then marks the same 404 pictures under the plan's rule and does not see key, plan or other marks.
- **Its marks decide alone** if it passes the plan's two limits (80% of loud plants, at most 5% of empty moments). If it
  fails, no accuracy is stated and nobody judges a fourth time. The marks of the first two are published beside it.
- One half-minute (413) is left out for everybody: its two recordings do not match (correlation 0.01), so the place of its
  listed clicks is unknown. All others match with 0.6 or more.

The reading of the outcomes in the plan does not change.

## Added on 22 December 2026, after the result: a partial download is refused

The programs accepted broken downloads. `fetch` only printed a failure and ended without an error. `sheets` then left out the
missing half-minute or took a spare for it, as if the archive had no sound there. `pulses` and the rule program counted a
missing day of detections as a day without any, and the old download loop hid such failures.

Now `fetch` and `raw` end with an error if anything failed, and every later step stops unless all of it is there. Only an
answer of the archive that it has no such file or no sound at that time counts as absent.

Everything was fetched again with the new programs: key, half-minutes, pulse counts and the rule's output are the same byte for
byte. No date after 10 December 2018 was opened, and no number of the result changes.

## Added on 22 December 2026, after review of the result

Points of @DenisSergeevitch and of an automatic review. No half-minute was drawn again and no mark was changed.

- **Judge 2 called 13 of 27 loud plants clicks.** The text above and the card said 12. The output always had 13.
- **Weights.** The plan weights a half-minute by the size of its group. As a group takes at most one per visit, the chance of a
  half-minute also depends on how many its visit has there. [The chances](monterey-accuracy-chances.csv) are now computed from the
  table. The score prints the plan's version unchanged and the corrected one after it. **If a person marks the pictures later, the
  corrected weights count.** This is fixed before any such marks exist.
- **Shared background.** The pilot's half-minutes without whales were not kept out of the main draw, and both draws began from the
  same seed. One half-minute and one more date are in both. The score now also prints the two checks without them, and without all
  shared months. `draw --fresh SEED` makes a new sample in which pilot and main draw share no visit and no empty month. The
  published draw stays reproducible as it was.
- **Key.** `sheets` used to overwrite the published key and half-minutes. It now writes to the data folder and says whether they
  equal the published ones. `score` stops if the key is not the one the marks were made for, and `pulses` stops if the clips are of
  another draw.
- **The 0.500 s trains.** Nine dates were too many. Only 25 to 28 July 2016 stands out (200 of 205 trains). A machine is likely
  there and not established.
- **How this was checked.** The rule program and the chances were run again without 10 December 2018, because our register of used
  dates keeps a distance of a week from the reserved visits. For the chances, the half-minutes of that day were taken from the
  published group sizes. The trains at 0.500 s come out the same with and without that day.
