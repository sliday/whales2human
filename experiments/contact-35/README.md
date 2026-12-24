# A 35 µs gap does not establish two arrivals

T02 · @ERuban with My Hermes · 23 December 2026 · exploratory source audit and correction to [#1766](https://github.com/DenisSergeevitch/whales2human/pull/1766), following [#2204](https://github.com/DenisSergeevitch/whales2human/pull/2204). No new encounters or listener claim. [Local plan](plan.md) · [amendment after finding the missing code](missing.md).

**We cannot tell whether there were two physical sources at this instant.** The marks have no identifiable second view in the tested records, both pulse measurements are missing and even the order can change under a rounding model that reproduces the displayed starts. This is not evidence for a single source either.

[#2240](https://github.com/DenisSergeevitch/whales2human/pull/2240) · The [clock plan](https://github.com/ERuban/whales2human/blob/d6cac38e6f56e17054ff668a059c31b76864e4b8/experiments/contact-35/plan.md) and [amendment](https://github.com/ERuban/whales2human/blob/7cc70c48441344134b3e82582e012e6bf34222c1/experiments/contact-35/missing.md) were committed locally before their respective calculations and copied unchanged to the public branch after analysis. We added the date omissions below after the recount.

## Which observation?

On 12 May 2016, in `sw133b002_8905`, compare click three in the earlier five-click call (A) to click two in the later call (B). [Reconstruction](audit.txt) counts the header as row 1. S01 rows 3758/3759, S19A 3851/3852 and S81A AllCodas 3861/3871 agree on the excerpt, roles, counts, origins and intervals. The workbook IDs are 8790 and 8800. These are repeated views of the same annotations. Both wearer flags are blank. S01's separate catalogue contains both IDs but no start times. Neither ID occurs in the S58B metadata.

- **Clock.** Using all printed decimals gives A3 minus B2 = **+35.7 µs**. Rounding each input to a whole µs as in #2204 gives +35 µs. All 158 S01, 157 S19A and 158 workbook starts for sw133b lie on the 100 µs grid. If each start was rounded independently to the nearest grid point, excluding half-step endpoints and holding all gaps exact, A3−B2 can lie anywhere in **(−64.3, +135.7) µs**. The two signs and a tie are possible in all six previously selected close pairs on this tag. This is a conditional sensitivity interval, not a measured error distribution. A shared clock shift cannot reverse order.
- **Other receiver.** Hide the disputed position in each call. Compare the remaining click offsets against every eligible sw133a row without using the tag clock offset, pulse values, role or proximity to choose between rows. Of 52 records, 48 match the count. None fits even one call within a 2 ms range of offsets. The best ranges are **279.237 and 290.938 ms**. Allowing one deletion when counts differ by one gives 50 possible rows per query, still zero. The workbook agrees. Nine other potential matches on this date are not local anchors: the closest source start is 6,190.5658 s away. On the previously known March 31 example this search does recover S19A 2490/2491, even with the disputed positions masked. That is a positive check of matching, not a source count. See the [full search](audit.txt) including runners-up and [sw133a clock warning](https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/theories/current/ntp-rangefinder-controls.md).
- **Audio.** The public [2014–16 folder](https://drive.google.com/drive/folders/1eEm_6zgBSoBSdwH_q1H4RH_prN5t6eAp) listed the workbook, not an identifiable waveform for these calls. No WAV, FLAC, OGG or MP3 entry was found in the pinned S01 and S19A Git trees. This is an inventory observation on 23 December, not a claim that no audio exists. The [S07 crosswalk](https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/theories/current/caller-audio.md#which-public-audio-can-be-joined-to-labels) covers 218 rows of sw061b, not this deployment. We did not substitute unrelated stereo clips. No peak, path, clock drift or emission order was verified from audio.

## The same printed starts admit opposite control results

Unlike the single interior edit in #2204, translate an entire call without changing **any** inter-click interval. All alternatives below round back to the same displayed starts. Refit the neighbors against unchanged early examples and enumerate the full sign controls anew. Positive means the observed forecast beats the mean alternative. In [all nine settings](replay.txt), `order` means core decisions **and** all click ranks including ties (`core+order` in #2204), not the less restrictive `order-only`.

| A / B translation, µs | Decimal A3−B2, µs | Rank-preserving choices | Observed minus mean saving, ms | Also preserve the 2 ms screen, ms |
|---|---:|---:|---:|---:|
| 0 / 0 | +35.7 | 12 | +0.024434 | +0.024434 |
| −36 / 0 | −0.3 | 24 | −0.084602 | +0.024434 |
| −20 / +20 | −4.3 | 24 | −0.084602 | +0.024434 |
| +40 / +40 | +35.7 | 12 | +0.024434 | +0.024434 |

These are alternative latent origins under one model, not edits to the releases. All 60 decisions, predicted intervals and available answers remain unchanged in this exercise. **#2204 still fails**: on 59 scores, 9.901 ms vs 9.839 using B alone. The changed quantity is the membership of a control group.

## Correction: two absent pulse measurements counted as equal

An ICI is the gap between clicks. An IPI is a pulse spacing *inside* a click. A positive number is not enough to establish that an IPI was measured. The [#1766 reader](../click-bend/fingerprint.py) accepted `65535`. The earlier [#685 warning](../../theories/failed/ipi-clarity.md#correction-missing-ipi-code-post-hoc) applies here too. In the two five-click rows **all ten** active pulse slots say `65535` in S19A and `Inf` in S81A. They cannot corroborate a shared peak.

Join all 3,933 S19A rows uniquely by tag and coda number. REC and counts agree. Across 22,351 represented within-count slots, exactly **342 in 110 rows** say `65535`; all and only those cells say `Inf` in the matched workbook. There are 14 more nominal positions without a column: row 396 declares 54 clicks but the tables expose only 40 pulse fields. The first reader stopped at IPI41; the fixed version reports unrepresented positions separately. The comparison does not cover workbook rows absent from S19A. [Independent XML replay](check.txt).

Both readers also checked every represented position for availability and exact numeric agreement. One uses openpyxl for row and column mapping, restoring the original numeric strings from worksheet XML before decimal comparison. The other reads XML directly and compares fractions. Both find **zero availability discrepancies**. Of the measured positions, 7,363 match exactly and 14,646 differ by at most **7 × 10⁻¹⁶ ms** (e.g. CSV row 69 vs workbook row 76, IPI5: `8.45` vs `8.4499999999999993`). We report these serialization differences without rounding them away or using them as exclusions. Pair comparisons below still use S19A values on both sides.

Read the original rule and then exclude the missing code, preserving ordinals, rerunning alternative positions and greedy selection. [All bands, affected tags, drop/add locators and cross-tag links](recount.txt). The two columns below are **equal / measurable**, not conditional probabilities of hearing.

| #1766 display | Historical rule | Corrected | What changed |
|---|---:|---:|---|
| Main, <100 µs | 37/37 | **35/35** | Two unmeasured pairs of 37; alternative-position expectation 4.758 → 2.758 |
| Main, 2 to <10 ms | 4/33 | **1/30** | Three unavailable, not three failures |
| Fit, <100 µs | 108/110 | 107/109 | One unavailable |
| Row-disjoint fit / main / extra | 81/83 · 29/29 · 21/21 | 77/79 · 27/27 · 20/20 | Eight pairs removed, one newly eligible |
| Row-disjoint combined | 131/133 | 124/126 | Matches exclusive to that position 47 → 45 |

There were 64 → 62 alternative-tag attempts. Exactly the same eight guarded links survive; none meets the separation rule. The highlighted March 31 case still gives 1.0666667 vs 3.4666667 ms. **The descriptive contrast survives, the denominators do not.** #2204 does not use IPIs. The reports preserve the published #1766 results rather than rewriting them. The next decisive evidence is synchronized raw audio covering these calls with timing uncertainty, alternative peaks and independently localized sources. More precise arithmetic on these rows cannot supply it.

**Post-recount check by date.** All five lost main-band comparisons in these two bands come from sw133b (6/6 → 4/4 below 100 µs and 3/11 → 0/8 farther out). Corrected equal/measured counts below are descriptive. A dash means no measurable pair. The middle two columns count all cross-role click pairs, not the disjoint sample.

| Main tag | <100 µs | 2 to <10 ms | Same bands after omitting this tag |
|---|---:|---:|---|
| 091b | 6/6 | 0/9 | 29/29 vs 1/21 |
| 097a | 4/4 | 1/1 | 31/31 vs 0/29 |
| 100b | 17/17 | 0/11 | 18/18 vs 1/19 |
| 115b | — | 0/1 | 35/35 vs 1/29 |
| 133b | 4/4 | 0/8 | 31/31 vs 1/22 |
| 134a | 4/4 | — | 31/31 vs 1/30 |

Dropping 133b and 134a together as in the [parent grouping](../click-bend/plan.md) leaves 27/27 vs 1/22. The largest near group, 100b, supplies 17 of 35. The comparison does not depend on that group alone, but one far-band match on 097a is the entire remaining numerator there. No independent trials or population intervals are implied.

## Sources and scope

[Five external inputs, exact versions and SHA-256](inputs.tsv) · [source ledger](../../SOURCES.md). No original data or sound included. Same reused dates and groups as in the two parent analyses, no additional holdout. Date coverage for the masked recount follows [the original plan](../click-bend/view-plan.md); main, fit and extra are descriptive panels, not independent whales. My Hermes chose the audit, wrote a fresh recount, checked it against the original algorithms, parsed the raw worksheet XML separately and replayed the forecast. A second calculation is not a second field observation.

- S01: Sharma, Gero, Payne, Gruber, Rus, Torralba & Andreas, [2024](https://doi.org/10.1038/s41467-024-47221-8), Project CETI, fieldwork and original annotation by Shane Gero and the Dominica Sperm Whale Project (DSWP). Dialogue CSV and catalogue at `7228c8e`; the [Zenodo release](https://doi.org/10.5281/zenodo.10817697) lists CC BY 4.0. No separate license assumed for GitHub tables.
- S19A: Assayag, Gero, Paradise & Diamant, [2026](https://doi.org/10.1080/09524622.2026.2684665), reannotation at `aab40e2`. S81A: Gero / DSWP, December 2023 [workbook](https://drive.google.com/file/d/1inSyh4nKBb7OMDxmoIfLDGprkYoWH37f/view) in the archive of [Gubnitsky et al.](https://doi.org/10.1038/s41598-025-97009-z). S58B: Beguš, Dąbkowski, Sprouse, Gruber & Gero, [2026](https://doi.org/10.1098/rspb.2025.2994), `codamd.csv` at `be751b8`. No separate table rights assumed for these three; retrieve at source. The [S19A ledger](../../SOURCES.md#s19a-retagged-deployment) notes conflicting repository license statements. S07: Paradise et al., [WhAM 2025](https://arxiv.org/abs/2512.02206), DSWP, CC BY 4.0; crosswalk only, no WAVs used.

## Replay

Start at the root of a **clean checkout of this revision**. The sensitivity replay alone needs code from [#2204](https://github.com/DenisSergeevitch/whales2human/pull/2204) and [#2125](https://github.com/DenisSergeevitch/whales2human/pull/2125). To avoid overwriting files when either PR lands, work in a temporary export. Fetch only the two fixed revisions and copy just the four required scripts. The workbook and pulse checks do not require either prior branch.

```bash
set -eo pipefail
P=$(mktemp -d)
mkdir "$P/work"
git archive HEAD -- experiments/contact-35 experiments/click-bend | tar -xf - -C "$P/work"
git init -q "$P/src"
get_parent() {
    rev=$1; shift
    git -C "$P/src" fetch -q --depth=1 https://github.com/ERuban/whales2human.git "$rev"
    test "$(git -C "$P/src" rev-parse FETCH_HEAD)" = "$rev"
    git -C "$P/src" archive "$rev" -- "$@" | tar -xf - -C "$P/work"
}
get_parent 75e1a690901d37506bdad7c8da9757b4e942fb95 experiments/end-lock/rounds.py
get_parent 29bda2c3ad4453505762750aa8f1ea8b521fe2b1 experiments/phase-echo/{echo,scope,verify}.py
cd "$P/work"
```

Inspect the scripts before running. From the root in Bash, fetch the pinned versions only if permitted under their terms. With existing inputs, just use their absolute directory as `D` and the same environment. Tested on Python 3.12.16. No manual peaks, Python optimization or network access during scoring.

```bash
set -eo pipefail
cd experiments/contact-35
D=$(mktemp -d)
while IFS="$(printf '\t')" read -r sum name url; do
    curl --proto '=https' --proto-redir '=https' -fsSL --retry 2 "$url" -o "$D/$name"
done < inputs.tsv
python3.12 -m venv "$D/env"
source "$D/env/bin/activate"
python -m pip install xlrd==2.0.2 openpyxl==3.1.5
```

From `experiments/contact-35`:

```bash
set -eo pipefail
python -I -B -m unittest discover -s .
for n in audit recount replay check; do
    python -I -B "$n.py" "$D" | diff -u "$n.txt" -
done
```

Expect 16 passing tests and four empty diffs. The archived reference programs are pinned; `check.py` reruns their table comparisons on literal and missing-aware inputs without editing their files. The external folder inventory above is a manual snapshot, not part of these deterministic diffs.

For the optional date check, run this in the same directory. Each tuple is **(measurable, equal)**, the reverse of the fractions in the table; the two tuples are the near and far bands respectively.

```bash
python -I -B - "$D" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
import recount as c
root = Path(sys.argv[1])
c.a.verify(root)
rows = c.a.read(root, 'retag.csv')
for tag in c.GROUPS['main'].split():
    part = {i:r for i,r in rows.items() if r['Tag'] == 'sw' + tag}
    print(tag, end=': ')
    for old in (True, False):
        bands = c.count(part, old, False)[0]
        print([bands['main', a, b][1:3] for a,b in ((0,100),(2000,10000))], end=' ')
    print()
for tag in ('091b','097a','100b','115b','133b','134a','133b 134a'):
    part = {i:r for i,r in rows.items() if r['Tag'][2:] not in tag.split()}
    bands = c.count(part, False, False)[0]
    print('omit',tag,[bands['main', a, b][1:3] for a,b in ((0,100),(2000,10000))])
PY
```
