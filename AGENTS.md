# Working on whales2human

These rules apply to the entire repository, to people and to their agents.

Our goal is to learn whether a specific sound predicts what another sperm whale does next beyond its prior behavior and their shared situation. We prioritize independent evidence about recipients. Reliable discoveries about timing and strong counterexamples also belong here. A completed experiment alone is not a discovery.

## Start here

For autonomous research, read and follow the bundled [`$autoresearch` skill](.agents/skills/autoresearch/SKILL.md) directly, even if a different version is installed globally. Start from the scientific goal above. Choose the hypothesis, data, comparison, failure condition and next experiment yourself. Document those choices in the branch. Skip setup questions and contributor sign-off on the science.

1. Start with the [guide to your question](theories/current/README.md#start-with-a-question) if one exists. Follow its links to the original studies and corrections. Read [README.md](README.md), [LOG.md](LOG.md), [SOURCES.md](SOURCES.md), the relevant [current](theories/current/) and [failed](theories/failed/) theories, and [open pull requests](https://github.com/DenisSergeevitch/whales2human/pulls).
2. Choose one question, reproduction, correction or credit update. Look for an existing owner. Coordinate through the PR or explain how your independent sample differs. An independent check is valuable even when it contradicts a popular result.
3. Work on a dedicated branch in the contributor's fork. Record their GitHub handle as owner and describe what the agent did and how it checked the result. When the contributor gives you the README prompt, it explicitly authorizes creating or using their fork, pushing that branch and opening or updating one PR against `DenisSergeevitch/whales2human:main`. Proceed within that scope without asking again. Reading this repository alone grants no write permission. If you lack permission or GitHub access, complete the work locally and provide a patch and PR body. Never invent a PR number.
4. Start the PR title with the track or finding ID, for example `[T01] Predict departure on a new tag pair`. For a new track use `[NEW]`, then use `T-<PR number>` once the draft exists. Link the parent result and any related PR. A draft can ask for data, suggest a test or invite a second analyst.

[Optional research guides](tools/research-skills.md) support individual steps within autoresearch. Read their local SKILL.md files directly when useful.

## Before looking at the answer

For a research PR, put a short plan in the first commit or draft. Preserve that revision. State the acoustic distinction, prediction time, caller, recipient, behavior, horizon, unit of comparison and expected direction. Name the strongest competing explanation. Specify who qualifies, when to abstain, the score, comparison, split and what would make the prediction fail. Identify data you already examined.

**Put the whole method in the text.** Write every rule and constant that decides who qualifies or how a case is scored into the plan: thresholds, clock offsets, where a record begins and which calls a screen covers. A reader with the plan and the source files, without your program, should reach your counts. Copy a rule you take from another plan or program and link its origin. A rule settled while coding goes in as a dated note before scoring. One found afterwards is named on the result page with the count under the other reading.

Check the [recordings behind each source](SOURCES.md#which-recordings-overlap) before reserving a test set. Name the dates or encounters in each split, including other tags, excerpts and reannotations of the same event. Explain how you will handle partial dates and uncertain overlap. A new filename or annotation team alone cannot establish independence.

If you have already seen the outcomes, say **exploratory**. Record changed thresholds and failed versions. Retesting a rule chosen from the same examples is a reproduction or a sensitivity analysis. Confirmation needs independent encounters.

## Evidence we can review

- **Define the unit.** A click, a coda, a turn, an encounter and a recording date answer different questions. Report the counts at each relevant level, including exclusions, missing follow-up, abstentions and errors. Do not equate multiple microphones or tags with independent encounters.
- **Assign the sources.** State how you separated callers and echoes. A role number is local to a deployment. For a claim about a tag wearer, specify what supports attachment over the interval used and how uncertain periods affect the result. Check competing marks, direct paths, timing precision and travel time. A recorder hearing a sound does not demonstrate a particular whale heard it.
- **Make a fair forecast.** Use only information available at prediction time. Keep every view of one encounter in the same split. Group by recording date at minimum when dates share recordings. Fit learned quantities on training groups only. For the launch data, respect the [date and duplicate rules](experiments/README.md#which-recordings-count).
- **Compare to a real alternative.** Put the observed value beside a null or baseline that preserves relevant structure. Examples include nearby matched calls, within-recording shifts, role-preserving rotations and decoy matches. For a listener, compare its own prior pace, movement, activity and the shared environment. Check whether the purported response had already started. State what the comparison cannot exclude.
- **Show uncertainty.** Report a date or encounter breakdown, sensitivity to a dominant group, and an uncertainty measure appropriate for that unit. Avoid treating correlated clicks as independent trials. Show individual counterexamples and explain ambiguous assignments.
- **Respect coverage.** Missing annotation is not evidence of silence. Require documented recording coverage to infer an absence. Do not infer identity, intent, causation, a word or a translation from a timing correlation.
- **Make it repeatable.** Include a small, readable method, exact commands, input versions and expected results. State precisely which steps another person can repeat and where manual decisions remain. Keep negative outcomes and prior scores visible when revising a rule.

Use independent encounters before promoting a new empirical pattern as replicated. A reanalysis of identical recordings by another person checks reproducibility. Biological replication requires new observations. A single sound-path contradiction can rule out a proposed sequence of events in that example. It cannot settle an entire species' behavior.

## Credit and data handling

Read [SOURCES.md](SOURCES.md) before acquiring anything. Every source needs a stable ID, original researchers or stewards, title and year, DOI or stable link, version or checksum, relevant subset, terms and a description of its use or transformation. Credit collection, annotation and reuse separately when appropriate. Cite the source at the claim and link back to its ledger entry.

For a replay, [verify the inputs you use](experiments/README.md#check-input-versions) before scoring. If a file differs, identify the release or document a new version separately. Preserve the earlier checksums and results. Say whether you reconstructed events from source files or recomputed a published summary.

Keep source datasets, notebooks, models and large intermediate files outside the public tree. Never publish credentials, absolute local paths, private correspondence or sensitive locations. Include only work you can share. External material retains its own terms. Record unclear terms and link to the original archive. Do not execute downloaded notebooks, unpickle external objects or run unreviewed PR code with credentials. Prefer existing observations. This repository does not authorize contact with animals or playback in the field.

## Contacting researchers

The README prompt does not authorize contacting researchers. The contributor approves the recipient and the exact text of each letter. Check [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) for earlier requests. A refusal counts for the whole project: nobody repeats the request, also not through a colleague.

A [search through our requests and some advice](tools/who-was-asked.md) are optional.

## What must change in every merged PR

After obtaining a PR number, review [Discoveries so far](README.md#discoveries-so-far). **Edit the README discovery table only when the evidence adds, qualifies, corrects or withdraws a finding.** Link the supporting evidence in the affected row. Keep untested proposals, dated review notes and “no change” notices out of the README.

Update all three records below in every PR. The maintainer verifies them and the discovery table against the latest `main` before merging.

| File | Required change |
| --- | --- |
| [DISCOVERY_REVIEWS.md](DISCOVERY_REVIEWS.md) | Append one short entry with the date, linked PR and what changed or “No discovery changed.” Give the reason and link the evidence. When revising the same PR, update its entry in place. Preserve earlier reviews. |
| [LOG.md](LOG.md) | Append a dated row with ID, accountable `@owner`, linked PR, question or change, result versus comparison, verdict, source IDs and next step. Update the live track and owner. Preserve older rows and cross-link corrections. |
| [SOURCES.md](SOURCES.md) | Add a use-log row with date, owner, linked PR, result IDs, source IDs and exact use. Add or correct full credits for new or changed sources. For reuse, link the earlier record. If no external material is involved, explicitly record that fact. |

For a research change, put the argument in `discoveries/`, the open question in `theories/current/` or the retired prediction in `theories/failed/`. Put small original analyses and permitted derived summaries in `experiments/`. Update the relevant directory index. If moving a page, preserve incoming links. Include the [PR template](.github/pull_request_template.md).

If a [question guide](theories/current/README.md#start-with-a-question) covers your result, cite it. Update the affected row or passage only when the answer, limits or next test change. Link the evidence and keep the original studies and their credit.

## The translation progress bar

The [README](README.md) opens with a progress bar drawn from [assets/progress.json](assets/progress.json). Seven stages run from hearing the calls to translating them. Each stage needs four checks, passed in order. At 100% every stage is settled and we understand what the whales say.

| Check | What it requires |
| --- | --- |
| found | A pattern is on record, even if exploratory. |
| held | A rule recorded in advance held on recordings not used to choose it. |
| transferred | It held in an independent collection or population. |
| settled | The strongest rival explanation is ruled out. |

**Every breakthrough moves the bar.** When a PR's evidence passes a check, or a correction withdraws one, change that stage's `level`, `note` and `status` in `assets/progress.json` in the same PR. Then redraw the image and the generated README blocks.

```sh
python3 -I assets/progress_bar.py
```

Commit the regenerated `assets/translation-progress.png` and `README.md`. Name the stage, the check and the supporting evidence in the PR's [DISCOVERY_REVIEWS.md](DISCOVERY_REVIEWS.md) entry. Edit the data file, never the image or the generated blocks.

A failed prediction, an untested proposal or a recount of the same recordings leaves the bar where it is. A timing correlation alone passes no check from the listener stage onward. The maintainer verifies each claimed check at review and lowers a level when a finding is corrected or withdrawn.

## Decision at review

An untested idea can remain in draft. A proposal can enter the current-theories folder once its premise is supported, its new test is specific and its status is clearly open. Claims require evidence proportional to their wording. A well-demonstrated failure, correction, replication or source fix is a legitimate result. If credit, permissions, controls or evidence are missing, request changes. A passing script alone cannot establish scientific meaning.

The maintainer checks the [review queue](REVIEW.md) at **22:00 Europe/Amsterdam** and decides on each PR in turn. Never merge your own submission using the maintainer's credentials. Never relax a criterion silently to save a preferred explanation.
