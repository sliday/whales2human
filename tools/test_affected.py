"""Offline tests of tools/affected.py: python3 -I tools/test_affected.py"""
import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from affected import candidates, has, judge, load_correction, use_log  # noqa: E402

PILOT = ROOT / "experiments" / "affected-uses"
C = load_correction(PILOT / "compass.json")


def table(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


NOTES = table(PILOT / "notes.csv")
HEAD = "| Date | Owner and PR | Work | Sources and use |\n| --- | --- | --- | --- |\n"


def row(pr, text):
    return f"| 2026-12-22 | @a · [#{pr}](https://github.com/x/y/pull/{pr}) | W | {text} |\n"


def note(recordings, fields):
    return judge({"recordings": recordings, "fields": fields}, C)[0]


class Judge(unittest.TestCase):
    def test_turns_on_a_wrong_tag(self):
        self.assertEqual(note("sw14_119b", "p head"), "AFFECTED")
        self.assertEqual(note("119b and-others", "head and-others"), "AFFECTED")

    def test_a_quantity_derived_from_a_wrong_field(self):
        for word in ("turn", "turns", "course", "rotation", "heading"):
            self.assertEqual(note("sw14_119b", f"{word} p fs"), "AFFECTED", word)

    def test_only_fields_listed_as_sound_clear_a_note(self):
        for fields in ("roll p", "A", "M", "turning p fs"):
            self.assertEqual(note("sw14_119b", fields), "UNKNOWN", fields)
        old = {k: v for k, v in C.items() if k not in ("derived_fields", "sound_fields")}
        self.assertEqual(judge({"recordings": "sw14_119b", "fields": "p"}, old)[0], "UNKNOWN")

    def test_other_spellings_of_a_wrong_tag(self):
        for tag in ("sw14_106b", "sw14_114b", "sw14_119b"):
            for tape in (tag, tag[2:], "sw" + tag[5:], tag[5:], tag.upper().replace("_", "-"), tag + "prh10.mat", tag[2:] + "prh10.mat", "S06/" + tag + "prh10.mat"):
                self.assertEqual(note(tape, "head p fs"), "AFFECTED", tape)
                self.assertEqual(note("sw14_119a " + tape, "head"), "AFFECTED", tape)

    def test_only_recordings_listed_as_sound_clear_a_note(self):
        for tapes in ("all", "S06", "sw14_119", "14_119", "sw14_119ab", "sw14_119a/b", "sw15_119b", "sw14_119a all", "-"):
            self.assertEqual(note(tapes, "head"), "UNKNOWN", tapes)
            self.assertEqual(note(tapes, "p fs"), "NOT AFFECTED", tapes)
        old = {k: v for k, v in C.items() if k != "sound_recordings"}
        self.assertEqual(judge({"recordings": "sw14_119a", "fields": "head"}, old)[0], "UNKNOWN")

    def test_a_recording_with_another_fault_is_not_cleared(self):
        status, reason = judge({"recordings": "sw16_133b", "fields": "head"}, C)
        self.assertEqual(status, "UNKNOWN")
        self.assertIn("sw16_133b", reason)

    def test_the_correction_names_each_checked_recording_once(self):
        checked = [line.split()[0] for line in (ROOT / "experiments/compass-repair/check.txt").read_text(encoding="utf-8").splitlines() if line.startswith("sw")]
        self.assertEqual(sorted([*C["recordings"], *C["sound_recordings"], "sw16_133b"]), sorted(checked))
        for tag, others in [*C["recordings"].items(), *C["sound_recordings"].items()]:
            self.assertEqual(others, [tag[2:], "sw" + tag[5:], tag[5:]])

    def test_a_recording_cannot_be_wrong_and_sound(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "c.json"
            path.write_text(json.dumps({**C, "sound_recordings": {"119b": []}}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_correction(path)

    def test_depth_only_on_a_wrong_tag(self):
        self.assertEqual(note("sw14_119b", "p pitch fs"), "NOT AFFECTED")

    def test_turns_on_sound_tags(self):
        for tapes in ("sw14_119a sw15_078a", "14_119a 078a", "sw14_119aprh10.mat"):
            self.assertEqual(note(tapes, "head"), "NOT AFFECTED", tapes)

    def test_open_or_missing_lists_stay_unknown(self):
        for tapes, fields in (("", ""), ("", "head"), ("sw14_119b", ""), ("sw14_119a and-others", "head"), ("sw14_119b", "p and-others")):
            self.assertEqual(note(tapes, fields), "UNKNOWN", (tapes, fields))


class Log(unittest.TestCase):
    def test_a_row_without_a_note_is_never_cleared(self):
        log = use_log(HEAD + row(1, "[S06](#s06)") + row(2, "[S06](#s06) depth only of sw119b") + row(3, "[S01](#s01)") + "\n" + row(4, "S06"))
        self.assertEqual({r[1]: r[0] for r in candidates(C, log, [])}, {1: "UNKNOWN", 2: "UNKNOWN"})

    def test_a_note_does_not_clear_the_rest_of_its_pull_request(self):
        got = candidates(C, use_log(HEAD + row(1937, "S06")), NOTES)
        self.assertEqual([r[0] for r in got if r[1] == 1937], ["UNKNOWN", "NOT AFFECTED"])

    def test_rows_without_a_pull_request_stay_apart(self):
        log = use_log(HEAD + "| d | @a | W | S06 turns |\n| d | @b | W | S06 |\n")
        self.assertEqual(len(candidates(C, log, [])), 2)

    def test_whole_words(self):
        self.assertTrue(has("S06", "[S06](#x)"))
        self.assertFalse(has("S06", "S060 and T-S06"))
        self.assertFalse(has("119b", "sw119b"))

    def test_bad_log(self):
        with self.assertRaises(ValueError):
            use_log("no table")


class Pilot(unittest.TestCase):
    def test_known_cases(self):
        got = [(r[1], r[0], r[5]["verdict"]) for r in candidates(C, [], NOTES)]
        self.assertEqual(got, [(429, "AFFECTED", "held -> inconclusive"), (429, "AFFECTED", "unchanged"),
                               (454, "AFFECTED", "unchanged"), (1937, "NOT AFFECTED", "")])

    def test_notes_agree_with_the_replay_table(self):
        known = {(r["original_files"], r["magnetometer_turned"], r["verdict"]) for r in table(ROOT / "experiments/compass-repair/replays.csv")}
        for n in NOTES:
            if n["verdict"]:
                self.assertIn((n["original"], n["rerun"], n["verdict"]), known)

    def test_the_real_log_is_readable(self):
        log = use_log((ROOT / "SOURCES.md").read_text(encoding="utf-8"))
        self.assertGreater(len({r[1] for r in candidates(C, log, [])}), 100)


if __name__ == "__main__":
    unittest.main()
