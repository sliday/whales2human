# Does one January 23 component explain the February 1 loss?

Post hoc after markfit (14 to one correct) and markdrop (7.94
expected after count matching). #2320 removed whole gallery days
or thinned references while keeping the fitted model fixed.
#2207 removed blocks under single-label omissions, highlighting
the loss of one historical 5703 day. Here refit both stages on
natural #2221 histories after a single change on January 23.

- Freeze all 144 queries, original cuts and #2141 components.
  Reproduce full and unique-history fits. For each January 23
  component restore all its excluded clips to the filtered history,
  skipping no-op restorations. Separately remove each whole January
  23 component from full history. Preserve all other days in the
  respective baseline. Recompute weights and refit both stages.
- Primary is the distribution and maximum single-component change
  in forced rerank hits on February 1, plus lost and recovered hits.
  Compare 5560-only, mixed including 5560 and other interventions,
  listing deleted or restored names and dates. Distinguish the
  support of 5560 queries from the other February 1 label, including
  original .80 calls and known versus unavailable errors.
- Check every later test date and the fixed subset whose original
  full-model top two were 5560/5561. Permit candidate pairs to
  change. Count changes to the first two separately. Reweight
  February 1 queries equally by PCM component as a dependence
  check. Flag any loss of day or label support. No addition of
  effects, component selection or claimed physical attribution.
