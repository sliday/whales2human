# Does one mixed reference drive timing agreement?

Follow-up for @alitsvin on audiotiming 488e5c9cb. [Pairviews](id-pairviews.md)
changed reference types in forced choice. [Rejectpair](id-rejectpair.md)
deleted individual acoustic references. Here keep all #1802 adjusted
acoustic decisions fixed within each roster and perturb timing only.

Replay the four-name intact and each missing-name trial, plus the
fixed three-name roster excluding 5703 for every query. In that
roster also run #1802 unchanged with one more name removed for
masked tests. No retries or restored names. Separate outsiders and
channels. Report all issued names, and complete same-count timing
support, holding five-click offers fixed for comparisons. Record
type-matched support. Keep mixed component flags fixed from the
original overlap audit as an offline exclusion only.

For normalized S01 intervals and duration use the previous unique
minimum median distance rule (1e-12 tolerance). Compare full
references and dropping every mixed training component, withholding
if any candidate lacks support. Also diagnose removing only 5703
from timing on the original offers. Require two remaining candidates,
withhold a 5703 winner and never reassign. Separate loss of that
winner from changing competition. This cannot serve as complete
agreement. Repeat with all mixed timing references excluded from
that reduced roster. Repeat summaries excluding mixed test components.

Compare all reference medians to uniform one-per-name draws exactly
on each supported roster. Also compare seven per name where every
candidate has seven, using the exact fourth order statistic under
uniform sampling without replacement independently by name.
No example selection. Report expected hits, false acceptances,
lost hits and blocked errors, grouped by date and name. Separate
unavailable comparisons from actual disagreements. No claim of
independent audio or biological truth.

Run `python3 -IB experiments/id_audiosingle.py ../inputs`.
