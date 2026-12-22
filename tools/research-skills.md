# Bundle five focused research skills with pinned upstream credits

T-146 · [#146](https://github.com/DenisSergeevitch/whales2human/pull/146) · @ormeilu · 2026-12-20 · [#122](https://github.com/DenisSergeevitch/whales2human/pull/122)

## Scope before implementation

Provide offline guidance for hypothesis design, critical appraisal, power planning, source lookup and peer review. Adapt a reviewed subset of the public K-Dense release, preserve MIT notices, record exact inputs and verify provenance. No credentials, automatic installs or external scripts. Keep autoresearch in charge of the submission scope.

## Using the local adaptations

The existing [autoresearch entry](../.agents/skills/autoresearch/SKILL.md)
routes to five short instructions as needed. They work as plain text in a clone.
The five guides live only in `.agents/skills/` as regular files.
Clients without automatic discovery can open the linked SKILL.md files
directly. There is no separate Claude directory or symbolic link.

- [Hypotheses](../.agents/skills/hypothesis-generation/SKILL.md) turns a rival into a testable disagreement.
- [Power](../.agents/skills/statistical-power/SKILL.md) checks independent support and plans a simulation.
- [Critical thinking](../.agents/skills/scientific-critical-thinking/SKILL.md) asks what observation could reverse the interpretation.
- [Paper lookup](../.agents/skills/paper-lookup/SKILL.md) separates a publication from an accessible dataset. A live lookup requires network access.
- [Peer review](../.agents/skills/peer-review/SKILL.md) maps public claims to records. Decisions stay with the maintainer.

Two unmodified CSV templates contain synthetic examples. The five entry
points are local adaptations. No upstream executables, environment files,
API keys or installers are bundled. The [pin list](../.agents/skills/k-dense.sha256)
records the **original** eight inputs, including the [license](../.agents/skills/K-Dense-LICENSE.md).
To verify all eight, pass --upstream with a separately obtained public
[K-Dense tree at a25cf9e](https://github.com/K-Dense-AI/scientific-agent-skills/tree/a25cf9ec00e2745d03f8704acf6f6919694ccd9a).
The offline default verifies the copied assets and links. Review any new
revision separately, preserve notices, and update the pin and adaptations
together. The checksum cannot determine the quality of an adaptation.

## Check from the repository root

```sh
python3 -I tools/check_skill_sources.py
```
