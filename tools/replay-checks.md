# Check replay instructions and published arithmetic without external data

T-143 · [#143](https://github.com/DenisSergeevitch/whales2human/pull/143) · @ormeilu · 2026-12-20 · [#136](https://github.com/DenisSergeevitch/whales2human/pull/136) · [#54](https://github.com/DenisSergeevitch/whales2human/pull/54)

## Scope before implementation

Add a local, dependency-free replay check and a read-only CI job. Exercise the W02–W04 summaries, local links, shell fences and example commands. Check the #62 failure and the #136 repair independently. Keep external data and credentials out of CI. No scientific verdict follows from this job.

## Local and CI use

This check is optional. It runs code from the checkout, including three
summary scripts. Follow the [isolation rule](../REVIEW.md#one-decision-at-a-time).
Inspect the code first and use an isolated environment without credentials.

Strict mode runs with Python 3.11+ from the root using
`python3 -I tools/check_replays.py`. It replays the derived W02–W04
tables, checks selected expected text and inspects shell fences, command
paths, inline local links and the placement of the #58 and #62 commands
in experiments/README.md. It never evaluates a guide command. This small
checker targets the current guide conventions, not general Markdown.

Strict mode correctly fails on the interleaved guide at 2512cb3. To verify
the original independent repair, save just the public guide text from
[the #136 revision](https://github.com/vezmenov/whales2human/blob/cee2d24b568d7d443ce36eaaa92e20f7bdc6fdb3/experiments/README.md)
outside the checkout and pass its path to --guide. Only the guide text
is read from #136. The source check still reads the local ledger.

The pull_request job uses Python 3.12 and the first parent of the test
merge as its base. Existing guide messages remain visible. New messages
fail the job. The arithmetic checks always run in full. Comparison is by
message, so the same defect in the same section can mask another instance.
The commands restored by #136 are now part of the baseline. CI uses a hosted runner with read-only contents permission,
no stored checkout credentials, secrets or third-party datasets. Keep
the manual review and isolated original-file replay in REVIEW.md.

## Check from the repository root

```sh
python3 -I tools/check_replays.py --base origin/main
```

## Repeated source IDs

The checker counts the first token of each level-two heading in
[SOURCES.md](../SOURCES.md) using the heading format from
[the card helper](../tools/cards.py). An ID begins with an uppercase
letter, followed by uppercase letters or digits and any number of
hyphenated alphanumeric parts. Examples include S01, SP1, S-Schulz-2008
and S-AZORES-ECHO. A ledger with no recognised IDs fails in both modes.

Without `--base`, any repeated ID fails. With `--base`, the checker
prints existing duplicates and fails when the count for a repeated ID
exceeds its count on the base. For example, two S-AZORES-ECHO headings
on both sides give a warning. A third heading fails, as does a newly
duplicated ID even if another duplicate disappears. Removing one of
the two headings clears the warning.

Only counts are compared. A change to a credit under the same ID still
requires manual review. The checker cannot resolve aliases or conflicts
across unmerged branches.

## Check against the updated guide

After #136 merged, the guide at 9fd51e0 still had bare commands in
Positive control and Voice marker audit. This PR puts both command
sequences in shell blocks. The T-1278 command also needs a closing fence
before the heading for T-1264. The T-1419 section had landed inside
the Python input for T-472. Moving it before T-472 restores the original
example. The checker reports guide and source errors together.

The checker verifies the script path in an inline
example such as the WhAM details command without treating that example
as an unfenced shell block. This includes commands wrapped across two lines. Inline examples cannot satisfy the two
required section checks.

Run the optional tests with `python3 -I tools/test_replays.py`.
On the reviewed branch the three summaries and guide pass. The strict
command then reports the two S-AZORES-ECHO headings and exits with an
error while both are present. The base comparison above passes when
that duplicate is inherited and there are no other regressions.
