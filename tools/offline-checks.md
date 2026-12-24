# Unified offline repository check runner

T-1557 · [#1557](https://github.com/DenisSergeevitch/whales2human/pull/1557) · @lebedevilya with Antigravity · 2026-12-22

## Purpose and scope

`tools/run_checks.py` runs a **partial curated list** of nine standard-library checks from the repository root. These nine checks themselves need no network access, external datasets, or third-party packages.

> **Security boundary:** `tools/run_checks.py` starts ordinary subprocesses with `python3 -I`. `-I` isolates Python's import path only—it does **not** block network access, protect files, or act as a sandbox. Run this tool **only on reviewed code**.

## Selection rule (partial list)

The nine entries below cover the core repository-level tooling checks under `tools/` plus the two launch-level offline tests under `experiments/` (`test_inputs.py`, `test_dive_equal_date.py`). It is **not** full coverage of all offline test scripts in the repository (for example, experiment-specific tests such as `experiments/test_alternating_voices.py`, `experiments/test_join_order.py`, and `experiments/test_pause_floor.py` are not included).

- `tools/check_whale_guides.py`
- `tools/check_skill_sources.py`
- `tools/test_cards.py`
- `tools/test_ledger_pilot.py`
- `tools/test_pr_hygiene.py`
- `tools/test_corpus_hygiene.py`
- `tools/test_replays.py`
- `experiments/test_inputs.py`
- `experiments/test_dive_equal_date.py`

## Check from the repository root

```sh
python3 -I tools/run_checks.py
python3 -I tools/test_run_checks.py
```
