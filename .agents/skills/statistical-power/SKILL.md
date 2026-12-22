---
name: statistical-power
description: Plan sensitivity for clustered whale observations, rare events and abstentions before spending a reserved sample.
license: MIT
---

# Statistical power

Define the minimum useful effect in observable units. Specify the exact decision rule and check structural limits first. For example, four independent non-tied signs give a smallest one-sided all-positive probability of 1/16. One day containing all events can leave a training fold with no positives.

Simulate whole encounters across a range of numbers of days. Draw shared daily conditions, repeated animals and bouts, cue prevalence, rate of prior movement, sensor loss and missing follow-up from development information or declared scenarios. Include zero effect, the smallest useful effect and plausible alternatives. Simulate detection and eligibility before scoring when those steps are part of the target.

Run the frozen pipeline inside each replicate, including date splitting, fitting, negative controls and rejection rules. Record seed, versions, replicate count, false detections under the null, detections at each effect, unsupported samples and numerical failures. Report counts over all replicates and a binomial Monte Carlo interval. A zero count still has a nonzero upper bound. Vary dominant-day assumptions and clock error.

State precisely what was simplified. A toy detector cannot certify a different analysis. Keep the held-out outcomes sealed while planning.

Adapted from [K-Dense](https://github.com/K-Dense-AI/scientific-agent-skills/tree/a25cf9ec00e2745d03f8704acf6f6919694ccd9a/skills/statistical-power) · [MIT notice](../K-Dense-LICENSE.md).
