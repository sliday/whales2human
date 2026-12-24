"""Run with python3 -I tools/test_replays.py."""

import runpy
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

checker = runpy.run_path(str(Path(__file__).with_name("check_replays.py")))
guide_errors = checker["guide_errors"]
source_errors = checker["source_errors"]
GUIDE = """## Spectral entry test
```sh
python3 -I experiments/spectral_entry.py
```
## Paired opening test
~~~bash
python3 -I experiments/paired_opening.py
~~~
"""
FILES = {
    "experiments/spectral_entry.py",
    "experiments/paired_opening.py",
    "experiments/waveforms.py",
}


class TestSources(unittest.TestCase):
    ledger = "## S-AZORES-ECHO Surface returns\n## S-AZORES-ECHO Foraging clicks\n"

    def test_strict_reports_duplicate_with_multiple_hyphens(self):
        self.assertIn("S-AZORES-ECHO", " ".join(source_errors(self.ledger)))

    def test_base_allows_existing_count_but_not_another_copy(self):
        with redirect_stdout(StringIO()) as output:
            self.assertFalse(source_errors(self.ledger, self.ledger))
        self.assertIn("S-AZORES-ECHO", output.getvalue())
        errors = source_errors(self.ledger + "## S-AZORES-ECHO\n", self.ledger)
        self.assertIn("S-AZORES-ECHO", " ".join(errors))
        self.assertFalse(source_errors("## S-AZORES-ECHO\n", self.ledger))

    def test_fixing_one_duplicate_cannot_hide_a_different_one(self):
        for key in ("S01", "SP1", "S-LR", "S-Schulz-2008"):
            with self.subTest(key=key):
                errors = source_errors(f"## {key} First\n## {key}\n", self.ledger)
                self.assertIn(key, " ".join(errors))

    def test_missing_ids_fail_even_with_base(self):
        errors = source_errors("## Use log\n## Adding credit\n", self.ledger)
        self.assertIn("Missing", " ".join(errors))


class TestGuide(unittest.TestCase):
    def test_section_inserted_in_shell_example(self):
        text = GUIDE + "```sh\n## Human control\n```sh\n```\n"
        self.assertIn(
            "Heading inside shell block: Human control", guide_errors(text, FILES)
        )

    def test_inline_paths(self):
        text = (
            GUIDE + "For details use `python3 -I experiments/waveforms.py --details`."
        )
        self.assertEqual(guide_errors(text, FILES), set())
        self.assertEqual(
            guide_errors(text, FILES - {"experiments/waveforms.py"}),
            {"Unfenced or missing command: waveforms.py"},
        )

    def test_wrapped_inline_command(self):
        text = GUIDE + "Use `python3 -I experiments/waveforms.py\n--details` here."
        self.assertEqual(guide_errors(text, FILES), set())
        self.assertIn(
            "Unfenced or missing command: waveforms.py",
            guide_errors(text, FILES - {"experiments/waveforms.py"}),
        )

    def test_bare_command_next_to_example(self):
        text = GUIDE + "Try `--details`. python3 -I experiments/waveforms.py"
        self.assertEqual(
            guide_errors(text, FILES), {"Unfenced or missing command: waveforms.py"}
        )

    def test_inline_is_not_a_replay_block(self):
        text = GUIDE.replace(
            "```sh\npython3 -I experiments/spectral_entry.py\n```",
            "`python3 -I experiments/spectral_entry.py`",
        )
        self.assertEqual(
            guide_errors(text, FILES), {"Missing command under Spectral entry test"}
        )


if __name__ == "__main__":
    unittest.main()
