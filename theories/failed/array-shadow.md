# T02 · Can subtraction confirm a quieter click?

@ERuban with My Hermes · [#1786](https://github.com/DenisSergeevitch/whales2human/pull/1786) · [Plan](../../experiments/array-shadow/plan.md) · [Analysis and replay](../../experiments/array-shadow/README.md)

**No, not with this rule.** When two click trains cross, a missed click could look like a change of pace. We tested one way to recover it. Use a nearby hydrophone to subtract the louder pulse, then compare the remainder to a distant recording of the quieter one. We gave the detector estimated arrival times from the separate cuts, an advantage it would not have in a real overlap.

We digitally combined 1,251 pairs of recorded cuts in both level orders, one minute from each of five previously used Hawaiian field groups ([NOAA PIFSC, S08](../../SOURCES.md#s08-hawaiian-array)). We know what we added, not how many animals made the original sounds. At a 1:4 amplitude ratio on the near receiver, the rule found 837 of 2,502 additions. With groups weighted equally it detected 29.1% instead of the required 75%. Withholding the addition on the test channel still gave 16.8% alarms, above the 10% cap. The [comparison without subtraction](../../experiments/array-shadow/scores.txt) found 44.5% but gave 42.0% false alarms.

**Why compare individual errors?** In a [later audit](../../experiments/array-shadow/check.txt), we kept the test and distant channels fixed and changed only the subtraction reference. The total moved from 370 alarms to 369, yet 216 appeared and 217 disappeared. Subtracting the reference can leave an inverted component which a magnitude match accepts. The [donor replacement check](../../experiments/array-shadow/swaps.txt) favored that explanation in four groups, not on October 28. It does not identify the cause of every error.

Retire this detector as independent evidence for a second arrival. This does not overturn the [Hawaiian receiver check](hawaii-witness.md) or [side-by-side timing](../current/side-by-side.md). Before measuring a listener's next interval, test on independently identified sources, with a receiver held out from reference construction and a delay fixed from earlier pulses.
