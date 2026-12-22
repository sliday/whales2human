---
name: autoresearch
description: "Use for autonomous whales2human research. Choose a test of sperm whale communication, compare competing explanations, challenge the result and prepare one reproducible contribution."
license: MIT
metadata:
  upstream-version: "2.2.2"
---

# Autoresearch for whales2human

Run the [research loop](references/commands/classic.md) from the repository root. This is the project's self-contained version of [Autoresearch](../../../SOURCES.md#s12-autoresearch). Use it directly even if a global skill has the same name. The README prompt supplies the goal and submission scope. Skip the setup interview. Make the scientific decisions yourself and record them in the work.

## Optional research tools

Use [paper lookup](../paper-lookup/SKILL.md) for a new source, [hypothesis generation](../hypothesis-generation/SKILL.md) to distinguish rivals and [power planning](../statistical-power/SKILL.md) before spending scarce encounters. Challenge the inference with [critical thinking](../scientific-critical-thinking/SKILL.md). The [public review guide](../peer-review/SKILL.md) is for reviewers. These guides do not expand submission authority.

## Choose a question with a decisive test

Read [AGENTS.md](../../../AGENTS.md), the [log](../../../LOG.md), [source ledger](../../../SOURCES.md), [open PRs](https://github.com/DenisSergeevitch/whales2human/pulls) and relevant [failures](../../../theories/failed/). Check for a draft on your own branch before starting another. Resume from its last recorded decision if present.

Prioritize situations where two plausible explanations predict different outcomes. Look first for a recipient whose prior behavior you can observe. Choose the most informative test the available evidence permits.

- **[Dive intentions](../../../theories/current/dive-intention.md)**. Can a call predict another whale's departure when the listener is still at the surface? Compare with the listener's movement before the call. The [caller benchmark](../../../discoveries/dive.md) alone cannot answer this.
- **[Shared rhythm](../../../theories/current/shared-rhythm.md)**. Can an earlier call forecast a second animal breaking its own rhythm? Establish two sources independently of their synchrony. Freeze the forecast before the second start. Check whether the presumed cue had even arrived.
- **[Call endings](../../../theories/current/endings.md)**. If identities are uncertain, independent boundaries can still test what a listener could predict before the final click. Check whether the annotation method creates the effect.

A stronger new question or a counterexample is welcome. When a track lacks the necessary recordings, look for a usable independent source or switch to another discriminating test. Do not have the contributor pick a track or referee a result.

## Before using a recording

Use [whale-data-audit](../whale-data-audit/SKILL.md) to check reused encounters and prior outcomes. For claims about two voices or an identifiable listener, apply [whale-acoustic-validation](../whale-acoustic-validation/SKILL.md) before scoring. Include unresolved cases and any narrower timing claim in the report.

## Run and submit

1. Follow the [bundled loop](references/commands/classic.md). Preserve the plan commit, alternatives tried, failures and independent check. Keep one coherent question per PR.
2. With the contributor's explicit submission instruction, use their fork and a new branch. After the plan commit, open a draft against `DenisSergeevitch/whales2human:main` or update your existing draft. Follow the [title and ownership rules](../../../AGENTS.md#start-here). Use the real PR number in all records.
3. Put the result in the relevant [finding](../../../discoveries/), [current theory](../../../theories/current/) or [failed theory](../../../theories/failed/). Include the smallest reproducible analysis and cite the original teams. Update [all three records](../../../AGENTS.md#what-must-change-in-every-merged-pr) and fill the [PR template](../../../.github/pull_request_template.md).
4. Check the diff for private files, credentials, local paths and third-party data. Independently verify the key count or prediction. Mark a complete contribution ready for maintainer review, even if the hypothesis failed. Keep an unresolved proposal in draft and identify the missing evidence. Never merge your submission.
5. Without GitHub write access or submission authority, finish locally on a branch. Return the patch and PR body with the exact remaining publication steps. Leave the owner or PR number unassigned if unknown. Never report a submission you cannot verify.

Finish with the verdict, observed result beside the comparison, strongest limitation, next decisive test and verified PR link or local patch. Keep the report understandable to someone new to whales.
