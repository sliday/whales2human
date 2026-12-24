# Autoresearch loop for one whale question

Adapted from the Autoresearch v2.2.2 Classic loop by Udit Goenka. See the [license](../../LICENSE). Use the [project evidence rules](../../../../../AGENTS.md#evidence-we-can-review) at every iteration.

## Establish the baseline

Infer the following from the question and data. Fill gaps by inspecting source documentation and available recordings. Record any unresolved assumption and its consequences. No setup questionnaire is needed.

| Setting | Decide before scoring |
| --- | --- |
| Goal | Which two explanations make different predictions, and when? |
| Closest study | Before a draft or score, link its result, identify shared encounters and name the observation that separates the explanations. For a correction or reproduction, specify what you will check. |
| Scope | Which animals, recordings, dates and events qualify? What can each whale have heard by prediction time? |
| Metric and direction | Pick the primary score, what improvement matters and what would disprove the claim. Include an uncertainty rule and an inconclusive outcome. |
| Verify | Specify a repeatable command and input versions. Define the numerator, denominator and the table of misses it must produce. |
| Guard | Require independent source assignment, sufficient coverage, a fair baseline and separation of training and evaluation encounters. |

In one sentence, name the [missing check](../../../../../AGENTS.md#the-translation-progress-bar) this study could pass, the unused encounters it needs and the chance of detecting the proposed effect with that sample. For an audit or exploratory study, say what uncertainty it can resolve instead. Check [the data exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062) for existing requests before proposing another.

Commit this plan on the research branch before examining outcomes. Record previously viewed data as exploratory. Inspect code and data terms before running anything. Keep raw inputs and working files outside the public tree.

Use [existing experiments](../../../../../experiments/README.md) to understand the closest baseline. For example, `python3 -I experiments/dive.py` scores the caller's sound and preceding motion on the same 45 events. Its 42 sound hits versus 43 movement hits explain why a new listener test needs movement history. Replaying a table checks arithmetic. Only new observations can independently replicate the pattern.

### What could this study detect?

If you plan to interpret an absent listener response, include one paragraph **before scoring**. Keep held-out outcomes sealed. For a reserved batch use only approved, blinded coverage summaries.

- Name the smallest useful change in observable units, the independent groups available and the decision rule. Can those groups meet it even in the best case?
- Use an exact calculation where possible. If needed, [simulate whole encounters](../../../statistical-power/SKILL.md) from development data or synthetic scenarios. Repeat detection, selection, exclusions, splitting, fitting, scoring and the [full decision rule](../../../../../tools/listener-family.md#what-can-the-design-detect). Give the seed, false alarms under no response, recovery at the minimum effect and how often scoring failed in each case. Report counts and uncertainty over **all** draws, including ties, unsupported samples and errors.
- Repeat without the dominant encounter or with a plausible [gap in coverage](../../../../../theories/failed/content-loss.md). If you picked the effect on development data, also try a smaller one. Justify your threshold and decide whether to proceed, narrow the claim, audit the method or stop locally. If sensitivity is unknown, name the missing information and leave the batch unused.

For example, [T-1667](../../../../../theories/current/listener-map.md#what-new-recordings-must-bring) simulated a doubling in the chance of leaving the surface in the next ten seconds when another whale gave a coda in the previous minute. Tested alone on six reused dates, that cue [revealed the doubling in only 22% of simulations](../../../../../experiments/listener-map/plan-output.txt). The first sample size tested to reach 80% was 48 comparable dates. A miss on six leaves a doubling unresolved.

Limit any exclusion to the measured response, window, population and effects ruled out by the uncertainty bounds. A missed movement forecast leaves open whether the listener used the call to choose its next coda.

## Iterate

1. **Review.** Read the last result and its strongest rival explanation. Pick one observation that separates them. If a null result already settles the stated test, preserve it.
2. **Modify.** Change one assumption or comparison on development data. Commit the change and its rationale before scoring. Preserve the previous version and score.
3. **Verify.** Score both explanations on the same eligible opportunities. For a response forecast compare the listener's own history and the shared situation with that same information plus the caller's cue. Include a control that breaks the proposed link while preserving ordinary rhythm or behavior.
4. **Guard.** Keep all recordings of the same exchange together. Split by date at minimum, fit on training groups only and check the [spent dates](../../../../../experiments/README.md#which-recordings-count). Check for a response already in progress, echo, uncertain attribution and missing coverage. Missing annotations cannot establish silence.
5. **Decide.** Keep an improvement as a candidate only if it survives the guards. Retire a failed prediction with the counterexample. Label ambiguous or underpowered evidence inconclusive. A failed command is an error to fix. Avoid treating it as evidence.
6. **Log.** Keep a compact record of each attempt with the plan commit, data IDs, change, observed score, baseline, uncertainty, exclusions, verdict and reason. Preserve rejected attempts in the report. Never optimize the number of trials, files or positive findings.
7. **Repeat** while a materially different test could resolve uncertainty within the available time, data and resources. A new prediction after seeing the outcome needs a new plan and untouched evidence. Avoid cycling through cutoffs to rescue a failed idea.

## Independent check and stopping rule

Before making a claim, recount decisive cases directly from source locators or use a second implementation. Check the estimate by encounter and the influence of the largest group. Document disagreements and correct the original analysis openly.

Freeze the final rule before scoring any reserved encounters. Score once, report all misses and keep those encounters marked as used. If no independent recordings exist, report the precise exploratory limit. Distinguish an independent calculation on the same data from replication on different encounters.

If the only change would be another cutoff on the same encounters without a new reason, [choose another question](../../SKILL.md#choose-a-question-with-a-decisive-test). If no useful test, audit or reproduction remains before a draft, report the precise evidence gap locally and stop without opening a PR.

For completed work, return to the [submission steps](../../SKILL.md#run-and-submit). Keep negative results, counterexamples and limitations in the record. If a draft already exists, record the stopping reason there.
