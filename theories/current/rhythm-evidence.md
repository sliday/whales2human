# A rhythm becomes clearer. Could we detect a response?

[T02](shared-rhythm.md) · @ZabelinK with OpenAI Codex · exploratory · [Plan](../../experiments/rhythm-evidence-plan.md)

**Leave the listener question open.** The evolving timing estimate helps classify the opening. Most of the change in evidence in the historical catalogue can be attributed to timing to click five. Even if the remaining evidence really shifted the wearer's odds as proposed, the five later schedules offer at most **15.08% power at 5% false alarms** in this model. We stopped without testing wearer responses.

## What might a listener anticipate?

The first two gaps are longer than either of the next two, with their sum at least 1.4 times the last two together. This is [#204's broad split](../failed/regional-rhythm.md). It takes at least five clicks to confirm. Can rising evidence for that shape predict that a second whale will start calling? Can falling evidence predict the reverse?

[Sharma et al.](https://www.nature.com/articles/s41467-024-47221-8) describe contextual timing. [#611](../failed/dialect-clock.md) forecasts the time left in an incoming series at click three. Here an observer revises a probability for the shape every 50 ms, **including while waiting**. The forecast is issued even when the shape is still uncertain. A change in the anticipated time to the fifth click can look like a response to a distinctive rhythm.

Compare these four-gap openings in milliseconds.

| Gaps | Meets the rule | Time to click five |
| --- | --- | ---: |
| 350, 350, 200, 200 | Yes | 1,100 ms |
| 350, 350, 300, 300 | No | 1,300 ms |
| 350, 350, 350, 50 | No | 1,100 ms |

The first versus second can be distinguished by total duration. The first versus third cannot. A simple check for click four by 900 ms separates the first from both. Even the stronger timing control cannot establish recognition.

In fact for gaps a,b,c,d put m=min(a,b) and s=c+d. The rule is equivalent to s≤(a+b)/1.4 and s+|c−d|<2m. Given a,b,s, the only possible remaining distinction is how evenly the last two gaps divide s. Swapping them never changes the label.

## What the observer learns

Use the [S01](../../SOURCES.md#s01-dominica-dialogues) catalogue of Sharma et al., Project CETI and DSWP. Of 4,116 historical EC1 entries through 2012, 4,109 passed. They span 78 dates and include 2,033 positives. Mark each click through five by the next 50 ms boundary, retaining exact boundaries. Use the original gaps for the label.

For each prefix, including empty bins, find the fraction p of compatible historical calls meeting the rule. Build two rival fractions using the same prefixes but replacing each historical label by its group mean.

- f preserves arrival bins of clicks two and three and whether click five exists.
- g preserves those and the arrival bin of click five. No forecast sees when the current call will end.

When the library runs out of compatible calls, freeze the estimates. Score the actual label at ages 300 through 1,200 ms. Leave one historical date out at a time and weight dates equally. Lower Brier loss is better. The full observer scores **.09360**, against **.11104** for f and **.09525** for g. It beats g on only 41 of 78 dates. This includes ages when click five was already visible. It cannot establish anticipation on its own. With at least seven donors the respective losses are .10039, .11504 and .10225.

For an issue at age j, take the evidence 100 ms earlier minus the evidence 500 ms earlier. Write Δ for this difference. The proposed full score z = Δ(p−f) splits into Δ(g−f) for timing and Δ(p−g) for the residual. Multiply the wearer's conditional odds of starting in the next 50 ms by 2 raised to the score. A one-unit rise in the difference between the two estimates doubles the odds. Most changes are much smaller.

On a uniform draw from the full historical catalogue, timing supplies **84.03% of the expected sum of squared changes** over 40 issues. The [calculation](../../experiments/rhythm-evidence-history.md) gives an exact decomposition on these donors. It need not hold on a new set of incoming calls.

## What the outside streams can test

Use Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) with #1371's clock limits from Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2. Of 838 truncated 061b labels known from prior work, the outside stream needs only 622. Restore them by time and tag from the S01 dialogues on the same recordings. Apply the outside-role filter before using timestamps. Read no movement. Of 1,867 outside starts, 36 fail clock limits and four tie. Follow each remaining start for up to two seconds or through the next competing outside start. A wearer start would terminate its episode, so each count below is an upper opportunity count.

| Reused dates | Episodes | Possible bins | Full squared change | Residual squared change |
| --- | ---: | ---: | ---: | ---: |
| Seven earlier | 1,471 | 52,690 | 266.84 | 19.62 |
| Five later | 269 | 10,052 | 15.16 | 8.33 |
| Separate EC2 date | 87 | 3,414 | 129.50 | .27 |

- **Earlier concentration fails.** One date, 061b, supplies 66.35% of the full and 64.47% of the residual sum of squares. The limit was half. All five later dates have both signs. The largest later shares are 40.10% and 32.48%. The later timing and residual sums of squares, 8.03 and 8.33, add to more than the full 15.16. The cross term is negative. The historical 84% decomposition does not transfer.
- **Later power fails.** A residual update occurs in 1,508 bins across 145 episodes. Even granting a free choice of baseline risks at every step and the best possible test, at 5% false alarms the optimum lies between **15.04% and 15.08%** for the residual and **21.07% and 21.12%** for the full score. Requiring at least seven donors gives ceilings of 15.24% and 20.91%. The target was 80%.
- **Earlier dates, added in review.** Under the same ideal risks at 5% false alarms, the seven earlier dates alone allow **94.56–94.64%** power for the full score and only **24.40–24.47%** beyond fifth-click timing. Across all twelve EC1 dates the corresponding bounds are **95.51–95.58%** and **30.16–30.26%**. The earlier full score fails on concentration. Even pooling all twelve leaves the residual far short of 80%. These are fixed schedules using the primary donor minimum. S19A assigns 090a to unit F on 31 March 2015 and 091a to unit S on 1 April. Calendar proximity alone gives no evidence of a shared encounter. The earlier panel helped develop the test, so pooling provides no fresh validation. No wearer responses enter these calculations. Add `--earlier` to the timeline replay to reproduce the additional bounds.
- **Classification outside the catalogue is uneven.** On the earlier panel p loses to g (.04181 vs .03870). On the later panel p wins (.06380 vs .06869). These are acoustic checks of the completed label after issuing the forecasts. The Brier check continues through 1,200 ms even if a competitor entered earlier. At the two-tick evidence cutoff the later donor set is empty on 333 of 10,052 bins in 13 of 269 episodes. Requiring at least seven donors freezes 745 bins in 34 episodes. On the EC2 date p scores .47124. That date is a poor match to this dictionary.
- **After the screen** we checked concentration within the later panel. One episode supplies 23.81% of the full squared change and at most 1.61% of the residual. Falling evidence accounts for 77.88% and 86.32% respectively. Changes with no new mark in the eight intervening ticks account for only .19% and .36%. At the latest evidence cutoff, click five is already visible for 59.62% of the full and 77.04% of the residual sum of squares. Most of the possible signal therefore comes after the opening is complete. These are shares of squared updates, separate from the counts of positive and negative changes.

## How strong is the stopping decision?

The [optimal power calculation](../../experiments/rhythm-evidence-power.md) accounts for stopping at the first event. A simpler independent check grants every tick. Each change a in log odds contributes at most a²/8 nats of divergence between the two laws. The code checks the full and residual sums of squares against 16 and 9 with rational arithmetic. Since ln 2 < .7, those give less than .98 and .55125 nats. A test with 80% power at 5% size needs at least 1.90644. Even this generous comparison fails.

Working backwards through each episode as planned gives numerical ceilings of .33334 and .17744 nats. If q is the alternative risk and D the allowance after survival, maximize q a + ln(1−q+q exp(−a)) + (1−q)D. Check the endpoints and the interior stationary point. The first two terms are the divergence of the event bit. Only surviving paths receive the remaining allowance. Add the initial allowances across episodes.

This calculation optimizes the test together with a known pair of laws, conditional on the complete fixed outside schedule. If a single test instead had to control size for every unrestricted null hazard, a tilted hazard would itself be one such null and power would be at most 5%. They allow dependence on the past, while requiring that the two laws differ only in the stipulated event odds. They cannot rule out stronger responses, changed outside activity, differences in who was heard, feedback, or other actions. The labels come from retrospective annotations. An empty bin establishes no silence in the water.

Seek independent encounters with localized callers and comparable opening and fifth-click times but different divisions of the last two gaps. Check that the library predicts this distinction before coupling it to a new listener measure. A score built from the full timing history is a deterministic function of that history. It cannot identify what the whale recognized.

[Replay](../../experiments/README.md#evidence-for-a-split-opening) · [Observer](../../experiments/recognition_donors.py) · [Outside timelines](../../experiments/rhythm_evidence.py) · [Synthetic checks](../../experiments/recognition_tests.py)
