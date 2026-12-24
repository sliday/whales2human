# Plan · W04 on the separate 2018-05-20 encounter

**Correction added after scoring:** May 20 is one of the original two May encounters, not an unused encounter. The result is a subset reanalysis, not new biological encounter evidence. The implementation now opens only the 18 documented May 20 worksheets and runs without the nine sw143a files. The original plan is preserved below for audit.

Parent: [T-86](../discoveries/fourth-click-dominica.md), owner @siriusfreak.

## Question and evidence boundary

Does the frozen fourth-click W04 opening predict seven or more clicks on the separate 2018-05-20 May encounter? This date was not used in the original W04 May subset or the new Dominica transfer. The worksheet rows and opening eligibility have been inspected, but no ending outcomes or matched expectations have been scored.

This is one encounter with two tag views. It cannot establish biological replication or date robustness. The result is exploratory regardless of direction.

## Source and extraction

S04 May worksheets through the existing launch `closing.py::may_rows` parser and `xlrd==2.0.2`. Use only `sw140a` and `sw140b` on 2018-05-20; exclude all `sw143a` rows from 2018-05-23. Preserve the launch exclusion of overlapping worksheets and remove cross-tag duplicate views when all click gaps agree within 2 ms. Require positive internal gaps and at least four clicks. Verify all worksheet SHA-256 values against `experiments/inputs.sha256`.

Opening-only coverage: **9 sharp and 65 mild**; all nine sharp cases have ordinary and same-tag mild peers. These counts use only the opening gaps.

## Frozen forecast and comparison

- Two initial gaps at least 0.220 seconds; third gap in `[0.015,0.160)` seconds; sharp when `2 * ICI3 < (ICI1 + ICI2) / 3`; otherwise mild.
- Predict seven or more clicks after the first three gaps. Use every sharp case with peers and never impute an unmatched case.
- Mild peers share the date and both initial gaps within factor 1.15. Rank by summed squared log distances, retain at most three and use stable source order for ties.
- Primary: observed sharp outcomes versus the exact mean outcomes of the mild peers.
- Secondary: repeat with peers from the same tag. Tags are recorders/views, not identified whales; this checks view dependence, not caller identity.
- Report every sharp case, tag, gaps, outcome, ordinary and same-tag peers, exact expectations and changed peer lists.
- Decision language fixed in advance: `O > E` is a positive single-encounter association; `O <= E` is a counterexample to transfer on this encounter. Neither outcome is a confirmed replication. No new threshold or support-floor search.

## Reproduce and independent check

```sh
python3 -I experiments/may20_w04.py "$D/S04" \
  --csv experiments/may20-w04-cases.csv --details
```

A second implementation must reproduce all nine cases, both peer lists and exact expectations directly from the worksheets. Existing S14, Pacific, birth and Dominica replays must remain unchanged.
