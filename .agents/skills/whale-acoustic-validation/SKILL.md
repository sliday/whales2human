---
name: whale-acoustic-validation
description: Check acoustic source assignments, clock bounds and causal order for a whales2human forecast involving two apparent voices.
license: MIT
---

# Whale acoustic validation

## Reconstruct the clock

List the putative sender A, measured animal B, receiver, timestamp convention, sample rate, clock offset and drift with bounds, filtering delay and path assumptions. Record the evidence for direct arrivals, competing peaks, echoes, clipping, masking and same-tag copies. Keep the tag wearer, local role and assigned caller separate.

Require evidence of two sources independent of the tested synchrony. Prefer a second synchronized tag, array delays or multiple independent markers. Similar interpulse intervals can occur in different animals. A repeated role number across deployments cannot identify an animal. Where unresolved, keep an anonymous timing analysis and omit that pair from claims about identified recipients.

## Try to reverse the order

For a proposed cue and action on a common clock, compare the earliest plausible cue arrival at B with the latest plausible action onset. If the latter is earlier, that cue cannot have initiated the action under those assumptions. If bounds overlap, abstain on order. If the cue is earlier, timing alone still leaves shared activity and prior movement open.

For [W03](../../../discoveries/paired-starts.md), the indirect route via B cannot beat direct propagation to the same recorder under the stated direct-path model. A missed direct peak or an echo can invalidate this shortcut. Report the alternate margin as well as the chosen peak.

## Keep the forecast auditable

Freeze features and provisional assignments at decision time. Change all later marks and verify unchanged decisions. Then add the predicted event exactly at the cutoff: its own history must not change ([helper](../../../tools/cutoff-check.md)). Report later exclusions separately by cue class. Inspect B's movement before the first arrival and at decision time. Test clock extremes, pre-cue outcomes and shifts within comparable bouts. Report how many decisions change, which examples reverse and which assumptions are still unverified.
