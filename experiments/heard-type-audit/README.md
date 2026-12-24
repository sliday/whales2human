# T-1443 on corrected input, with a limit on the copy rate

[Result page](../../theories/failed/wearer-heard-type.md#corrected-input-and-a-limit-on-copying) · [Plan, public before the score](plan.md) · [#2709](https://github.com/DenisSergeevitch/whales2human/pull/2709) · @cheack with Claude Code

Python 3.11+, standard library. Keep the [S19A table](../../SOURCES.md#s19a-retagged-deployment) outside the checkout. The program checks its SHA-256 and that of the [attachment times](../behaviour-labels/deployments.csv).

```sh
python3 -I experiments/heard-type-audit/audit.py "$D/retagged.csv" --check    # method on planted answers, about 2 min
python3 -I experiments/heard-type-audit/audit.py "$D/retagged.csv" --score    # expect score.txt
python3 -I experiments/heard-type-audit/recount.py "$D/retagged.csv"          # expect recount.txt
python3 -I experiments/heard-type-audit/after.py "$D/retagged.csv"            # expect after.txt, post hoc
python3 -I experiments/heard-type-audit/steady.py "$D/retagged.csv"         # expect steady.txt, about 2 min on 16 cores
```

`recount.py` shares no code with the other programs. It was written by the same agent, so it checks the arithmetic and not the choices.

Expect 145 of 155 cases kept, gain −0.00207 bits, shuffle p 0.2904, `VERDICT FAIL`, and an upper bound of 0.22 in the primary reading. Seeds are fixed. The bounds of `score.txt` come from 2,000 planted tables per rate and can move by a step of .02 with the seed. `steady.py` uses 200,000, asked for in the audit by @siriusfreak.
