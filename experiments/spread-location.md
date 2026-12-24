# Before scoring · T-736 geometry and falsification

Keep [the original test](spread-plan.md). A sparse result could reflect
failure to detect even a single train consistently. Check every regular
four-pulse B history (same end cut) for a unique Rec-A match and
compare all 119 whole-second circular shifts. Count distinct support
after greedily dropping histories sharing peaks. This is a diagnostic
using the same files, with no minimum for a timing verdict changed.

For pairs passing Rec-A, fit A's last pulse and B's return separately
to their own four arrival times, never fitting to the inter-train lead.
Use the [#608](https://github.com/DenisSergeevitch/whales2human/pull/608)
straight-line model, depths 20, 100 and 250 m and speeds 1450 and
1500 m/s. Keep fits within 5 ms per relative delay. Test whether any
fitted pair allows A to reach B before emission of the return and
whether any allows the reverse. This is a search for counterexamples,
not exhaustive bounds or on-animal verification. Use one common
buoy frame within each pair, ignoring drift over those seconds.
No locations published.

Before opening scores, add one separately reported positive control.
Replay the identical rule at seconds 600–719 on Dec 15, the file with
32 supported histories in #608. Check recovery of those 32 and show
the new forecast on that known material. Never pool this with new
windows or count it as an independent encounter.

## After scoring · attempt to disprove the apparent late arrivals

Four returns had only late arrivals among the optimizer's fits at
both speeds. Keep these scores. A minimum-residual solution may
miss admissible alternatives. At the same three depths and speeds
search a 5 m horizontal grid across ±4 km. Keep every node with
all three residuals within 5 ms. Seek even one early example for
each of those four. Failure to find one cannot prove impossibility.
Also check whether merely reducing the transfer weight can fix
the primary error by computing the right derivative at zero.
