# Per-PR ledger fragment pilot, PR audit, and read-only conflict preflight

T-1292 · [#1292](https://github.com/DenisSergeevitch/whales2human/pull/1292) · T-1379 · [#1379](https://github.com/DenisSergeevitch/whales2human/pull/1379) · Addresses [#434](https://github.com/DenisSergeevitch/whales2human/issues/434) · @lebedevilya with Antigravity · 2026-12-22

## Problem

Every research PR currently appends to `DISCOVERY_REVIEWS.md`, `LOG.md`, `SOURCES.md`, and index files (`theories/failed/README.md`, `experiments/README.md`). With 200+ concurrent open PRs, unrelated contributions repeatedly conflict on these shared append-only files even when their analysis files are byte-identical (documented in [#434](https://github.com/DenisSergeevitch/whales2human/issues/434)).

## Pilot design (opt-in, zero breaking changes)

`tools/ledger_pilot.py` uses Python 3.11+ standard library only and provides three workflows:

1. **One file per PR (`records/{reviews,log,sources,failed,experiments}/<PR>.md`) + deterministic rebuild (`build`):**
   - `validate` checks filename (`<PR>.md`), `YYYY-MM-DD` date, matching `#<PR>` / `/pull/<PR>` link, `@owner` handle, `## ` section heading for `experiments`, and exact table column counts (**8 columns** for `LOG.md` `## Contributions`, **4 columns** for `SOURCES.md` `## Use log`, **3 columns** for `theories/failed/README.md`).
   - `build` deterministically compiles fragments in ascending PR-number order into self-contained GFM blocks (`<!-- ledger-pilot:<kind>:start --> ... <!-- ledger-pilot:<kind>:end -->`) with their own table headers, placing `sources` inside `## Use log` (before `## Which recordings overlap`), `failed` before `[Live questions](../current/)`, `log` at the end of `## Contributions`, `reviews` at the end of `DISCOVERY_REVIEWS.md`, and `experiments` at the end of `experiments/README.md`. Existing historical entries stay untouched.
   - `build --check` verifies the combined files are in sync without modifying them.
2. **Read-only merge-conflict preflight (`preflight`):**
   - Uses `git merge-tree --write-tree --name-only <base> <head>` without mutating the working tree or index. Note: a local `.gitattributes` `merge=union` rule can silently auto-merge append-only ledgers and hide conflicts from `preflight`; keep default merge drivers when auditing conflicts.
   - Classifies conflicts into `shared_ledgers` vs `research_files`.
   - With `--prior-head <sha>`, compares only the **branch's own non-ledger files** since each commit's merge-base with `<base>` (`git merge-base <base> <prior_head>` vs `git merge-base <base> <head>`), so unrelated files merged into `main` never trigger false alarms while any edit to the branch's own analysis files is caught as `RECONCILIATION DRIFT`.
3. **Read-only PR hygiene audit (`audit --pr <N> [--base main]`):**
   - Usable immediately on the current workflow. Verifies that PR `#<N>` has exactly one entry in `DISCOVERY_REVIEWS.md`, one 8-column row in `LOG.md` `## Contributions`, and one 4-column row in `SOURCES.md` `## Use log` (before `## Which recordings overlap`), plus 4-column validity for any `LOG.md` `## Open tracks` row matching the PR.
   - Also walks up each matched row's contiguous pipe block in `LOG.md` and `SOURCES.md`, and (with `--base`) validates **every** pipe block and data row in any modified index table (`theories/failed/README.md` 3 columns, `theories/current/README.md` 2 columns, `discoveries/README.md` 4 columns) to confirm expected column counts and a valid GFM header + `---` separator (catching both malformed edits and blank lines inserted above unchanged rows).
   - With `--base <ref>`, also verifies every relative local Markdown link in non-ledger `.md` files changed by the branch.

## Who runs `build` and when (and current status)

- **Contributors never run `build` or commit compiled ledger outputs on PR branches.** Committing compiled outputs on PR branches would reintroduce the exact same append-only merge conflicts. Under the pilot, a contributor would only add/update `records/{reviews,log,sources,failed,experiments}/<PR>.md` and run `validate` (plus `preflight`).
- **The maintainer (or a post-merge workflow on `main`) runs `build` on `main` after merging a PR**, committing the regenerated combined blocks once on `main` so readers always have a single authoritative combined history.
- **Current status:** Until the maintainer updates `AGENTS.md` to adopt this pilot, a fragment file alone does **not** meet the current three-record merge requirement in `AGENTS.md`. Meanwhile, both `preflight` and `audit` work immediately as read-only checks on the current workflow.

## Check from the repository root

```sh
python3 -I tools/test_ledger_pilot.py
python3 -I tools/ledger_pilot.py preflight --base main --head HEAD
python3 -I tools/ledger_pilot.py audit --pr 1290
```
