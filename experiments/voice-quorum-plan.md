# Plan · Do several voices before a dive predict the listener leaving?

Frozen before any departure was computed against voices. Owner: @siriusfreak. Agent: Claude Opus 5.5. Track: [T01](../theories/current/dive-intention.md). Stacked on #71 (voices), #76 and #106 (stroke detector, matched design).

## Idea and explanations

Meerkat groups move off once about three individuals have given move calls (Bousquet, Sumpter & Manser 2011, [doi:10.1098/rspb.2010.1739](https://doi.org/10.1098/rspb.2010.1739)). Sperm whales call in surface groups before dives. Whitehead & Weilgart (1991) proposed that codas restore cohesion.

- **A · Quorum.** Hearing at least two *distinct* other voices recently raises the chance that a listener at the surface starts a deep dive soon.
- **B · Shared surface clock.** Calling and diving both rise with time at the surface and with the listener's own state. Once those are matched, voices add nothing. The same excess also appears when the voices were heard earlier but not recently.

## Data

- [S22](../SOURCES.md#s22-dswp-retagged-table) codas, focal labels and IPIs. [S06](../SOURCES.md#s06-depth-and-posture) depth, pitch and acceleration at 10 Hz for every S22 tag that has a 10 Hz `prh10.mat` file and focal labels: sw061b, sw078a/b/c, sw085a, sw090a/b, sw091a/b, sw097a, sw100a/b, sw103a, sw106a/b, sw114a/b, sw115b, sw119a/b and sw133a. sw134a (12.5 Hz) and sw133b (no focal labels) are excluded. 15 of the 27 S06 files are used here for the first time; the [checksums](inputs.sha256) are those listed by Mendeley.
- **Quality rule.** Exclude a tag if more than 1 % of its usable samples have depth below −5 m (corrupt pressure).
- **Usable record and stroking.** As in #76 (amended release rule) and #106.

## Definitions

- **Other voices.** Non-focal codas whose IPI lies more than 0.10 ms from the wearer's single-credit signature (#71). The others could be the wearer and are not counted. Distinct voices among the codas starting in a window: sort their IPIs, and start a new voice whenever an IPI exceeds the current voice's first IPI by more than 0.10 ms.
- **Surface interval.** A maximal run of usable samples at ≤ 10 m depth lasting at least 60 s.
- **Candidate moment.** Every 10 s inside a surface interval, with all of:
  - depth ≤ 10 m;
  - pitch > −20°;
  - depth change over the previous 10 s ≤ +3 m;
  - the next 120 s usable.
- **Quorum moment (Q).** At least 2 distinct other voices among codas starting in the previous 120 s.
- **Cue.** The first Q moment in each surface interval. Unit: one cue per surface interval.
- **Outcome.** Depth ≥ 30 m within the next 120 s.
- **Stratum:**
  - time since the surface interval began: 0–2, 2–5, 5–10 or more than 10 min;
  - any wearer coda in the previous 120 s;
  - stroking in the previous 10 s.
- **Expected.** The mean outcome over candidate moments on the same tag, in the same stratum, with **at most 1** other voice in the previous 120 s. At least 20 are required; otherwise abstain.
- **Score.** X = Σ (y − E) over cues. **Null:** replace each cue's y with a random draw from its references; 10,000 draws, seed 0. One-sided p = share of null X ≥ observed X.
- **Placebo for B.** A cue whose two or more distinct voices all came 120–240 s earlier, with at most 1 voice in the last 120 s (first such moment per interval). Scored the same way, seed 1.

## Decision

- **Support for A:** p < 0.05, X > 0 on at least 60 % of dates with ≥ 3 cues, and placebo p ≥ 0.2.
- **B (shared timing):** both the cue and the placebo p < 0.05.
- **Fail:** cue p ≥ 0.05 with at least 10 cues. In #106 the matched design detected a known response in every 10-cue subset.
- **Inconclusive:** anything else, including fewer than 10 cues.

Also report:

- results per tag and per date;
- the result without the tag with the most cues;
- every abstention by reason;
- the number of surface intervals with no voices at all.

## Already seen

- W02 (caller dives on the seven development dates), F02 (two listener descents) and F04.
- #75 and other T01 PRs (descents on paired tags).
- #76 and #106 for stroking on three days.
- No outcome has been computed with a voice count as predictor.

Because the dates are examined, this is exploratory for those encounters. The 2016 tags and sw097a, sw100a/b and sw114a/b have not been used for a movement outcome in this repository's merged results.
