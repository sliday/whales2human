# Exploratory plan · IDcall W04 within broad repertoire groups

Parent: [T-72](../discoveries/fourth-click-idcall.md), owner @siriusfreak.

## Question and prior exposure

Does the historical IDcall W04 comparison remain when sharp and mild cases share the source's broad `grpvar` label? The original score **3/9 versus 1/3** and its underpowered verdict are public. This is a sensitivity analysis of the same encounters, not a new replication. No same-group outcomes have been scored.

## Source and frozen rule

S19 `IDcallR_SpermWhaleCodas.csv`, SHA-256 `9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4`. Preserve the CAR/year≤1995 filter, duplicate rejection, positive internal intervals, W04 opening and existing two-gap matching exactly.

- Ordinary opening coverage: 10 sharp, 253 mild, nine matched cases.
- Same-`grpvar` coverage: nine matched cases.
- For the group comparison, require `peer.grpvar == sharp.grpvar` in addition to the existing date filter. Both first ICI ratios must remain within 1.15; rank by summed squared log distances and retain at most three peers.
- `grpvar` is a broad source label, not a proven individual, clan or exact coda type.
- The outcome remains seven or more clicks. Report observed and exact expectation, per-date values, abstentions and changed peer lists. Publish all ten sharp rows.
- The formal verdict remains **underpowered** regardless of direction because n<10. Do not reinterpret this sensitivity as a new transfer.

## Reproduce and check

```sh
python3 -I experiments/idcall_w04.py "$D/IDcallR_SpermWhaleCodas.csv" \
  --group --csv experiments/idcall-w04-group-cases.csv --details
```

An independent implementation must reproduce all ten cases, group-restricted peers, outcomes and exact expectations. The existing ordinary replay must remain unchanged.
