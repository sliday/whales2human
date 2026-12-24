"""Offline checks with toy studies and disposable input trees. Run python3 -I tools/test_recheck.py."""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recheck  # noqa: E402

STUDY = """
import sys
from pathlib import Path

path, action, out = sys.argv[1:]
n = int(Path(path).read_text())
if action == 'score':
    print('score', n)
    print('decision', 'pass' if n >= 5 else 'fail')
elif action == 'file':
    print('saved', out)
    Path(out).write_text(str(n))
elif action == 'ambiguous':
    print('decision pass')
    print('decision fail')
elif action == 'unstable' and n == 6:
    print(Path.cwd().name)
elif action == 'error' and n == 6:
    sys.exit(3)
elif action == 'wait':
    import time
    time.sleep(10)
"""
DECISION = r"^decision (\w+)$"


class Recheck(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="recheck test ")
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        self.enterContext(patch.object(recheck, "ROOT", root))
        (root / "experiments").mkdir()
        (root / "experiments/toy.py").write_text(STUDY, encoding="utf-8")
        self.table = root / "commands.csv"
        self.data, self.other = root / "original", root / "other"
        for folder, number in ((self.data, 5), (self.other, 6)):
            folder.mkdir()
            (folder / "value").write_text(str(number))

    def invoke(self, *args):
        out = io.StringIO()
        with patch.object(sys, "argv", ["recheck", str(self.table), *args]), redirect_stdout(out):
            code = recheck.main()
        return code, [json.loads(line) for line in out.getvalue().splitlines()]

    def compare(self, *actions, expected=0):
        rows = [f"experiments/toy.py,$D/value {action} $O/result\n" for action in actions]
        self.table.write_text("program,arguments\n" + "".join(rows))
        ids = [str(i + 1) for i in range(len(actions))]
        code, reports = self.invoke("--data", str(self.data), "--against", str(self.other),
                                    "--verdict", DECISION, "--run", *ids)
        self.assertEqual(code, expected, reports)
        return reports

    def test_score_change_is_separate_from_a_decision_change(self):
        numeric, ambiguous = self.compare("score", "ambiguous")
        self.assertEqual((numeric["status"], numeric["verdict"]), ("differs", "same"))
        self.assertEqual((ambiguous["status"], ambiguous["verdict"]), ("same", "unknown"))
        (self.other / "value").write_text("4")
        flip, = self.compare("score")
        self.assertEqual((flip["verdict"], flip["before"], flip["after"]), ("changed", "pass", "fail"))

    def test_artifact_change_despite_identical_normalized_stdout(self):
        report, = self.compare("file")
        self.assertFalse(report["stdout_changed"])
        self.assertEqual(report["changed_files"], ["result"])
        self.assertEqual((report["status"], report["verdict"]), ("differs", "unknown"))

    def test_incomplete_runs_never_count_as_comparisons(self):
        unstable, error, empty = self.compare("unstable", "error", "empty", expected=1)
        self.assertEqual((unstable["status"], unstable["stage"]), ("unstable", "inputs"))
        self.assertEqual((error["status"], error["exit"]), ("error", 3))
        self.assertEqual(empty["status"], "no output")
        (self.other / "value").unlink()
        missing, = self.compare("score", expected=1)
        self.assertEqual((missing["status"], missing["stage"]), ("missing input", "inputs"))

    def test_preview_and_prerequisites_never_execute(self):
        self.table.write_text("id,program,arguments,first\n0012,experiments/toy.py,$D,0011\n")
        with patch.object(recheck, "once", side_effect=AssertionError):
            code, rows = self.invoke("--match", "toy.py")
            self.assertEqual((code, rows[0]["id"]), (0, "0012"))
            code, rows = self.invoke("--data", str(self.data), "--repair", "depth", "--run", "0012")
            self.assertEqual((code, rows[0]["status"]), (1, "needs prerequisite"))
            with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
                self.invoke("--run", "0012", "0012", "--data", str(self.data), "--repair", "depth")

    def test_timeout_stops_the_first_attempt(self):
        self.table.write_text("program,arguments\nexperiments/toy.py,$D/value wait $O/result\n")
        code, rows = self.invoke("--data", str(self.data), "--against", str(self.other), "--timeout", "1",
                                 "--run", "1")
        self.assertEqual((code, rows[0]["status"], rows[0]["stage"]), (1, "timeout", "raw"))

    def test_ambiguous_command_identity_never_runs(self):
        for header, data in (("id,id,program,arguments", "a,b,experiments/toy.py,$D"),
                             ("id,program,arguments", "a,experiments/toy.py,$D\na,experiments/toy.py,$O")):
            self.table.write_text(header + "\n" + data + "\n")
            with self.assertRaises(ValueError):
                recheck.catalog(self.table)

    def test_published_tables_are_readable_without_running_them(self):
        repo = Path(__file__).resolve().parents[1]
        for audit in ("compass-audit", "fault-audit"):
            table = repo / "experiments" / audit / "commands.csv"
            row = recheck.catalog(table)["0034"]
            self.assertEqual(row["program"], "experiments/behaviour-labels/labels.py")
            self.assertEqual(row["arguments"], "$D/S06 --at sw15_091a 9000")

    def test_a_silent_repair_cannot_confirm_a_verdict(self):
        self.table.write_text("program,arguments\nexperiments/toy.py,$D/value score $O/result\n")
        with patch.object(recheck, "launch", return_value=recheck.launch("raw")):
            code, rows = self.invoke("--data", str(self.data), "--repair", "depth",
                                     "--verdict", DECISION, "--run", "1")
        self.assertEqual((code, rows[0]["status"], rows[0]["verdict"]),
                         (1, "no correction observed", "unknown"))

    def test_unsupported_paths_and_shell_syntax(self):
        self.assertEqual(recheck.arguments("experiments/toy.py", self.data, self.other),
                         [str(recheck.ROOT / "experiments/toy.py")])
        with self.assertRaises(ValueError):
            recheck.program_path("experiments/../tools/recheck.py")
        for text in ("$D/../other", "$O/../result", "$D | cat", "$D/*.mat"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                recheck.arguments(text, self.data, self.other)

    def test_repairs_need_positive_evidence(self):
        log = self.data / "log"
        self.assertEqual(recheck.evidence("depth", log, ""), "unobserved")
        log.write_text("sw15_091a 0\n")
        self.assertEqual(recheck.evidence("depth", log, ""), "no fault")
        log.write_text("sw15_091a 0\nsw14_106b 1\n")
        self.assertEqual(recheck.evidence("depth", log, ""), "applied")
        self.assertEqual(recheck.evidence("compass-mag", log, "repaired sw14_106b\n"), "applied")
        self.assertEqual(recheck.evidence("compass-mag", log, "sw14_106b\n"), "unobserved")
        untouched = "s06.py: sw15_091a: NOT repaired: the record skips 11.23 s"
        self.assertEqual(recheck.evidence("end", log, untouched), "unobserved")
        cut = "s06.py: sw15_091a: ends at 31520 s, where the tag came off; NOT repaired: the record skips"
        self.assertEqual(recheck.evidence("end", log, cut), "end reported")


if __name__ == "__main__":
    unittest.main()
