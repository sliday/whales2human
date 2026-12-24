"""Exercise the T-1045 input checks with synthetic file bytes and no recordings."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import missed_inputs as m


class InputTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        sample = "missed-click-sample.txt"
        text = (m.HERE/sample).read_text(encoding="ascii")
        (self.root/sample).write_text(text, encoding="ascii")
        self.names = [*m.DEV, *m.OLD, *text.split()]
        self.lines = [f"{sha256(n.encode()).hexdigest()}  {n}\n" for n in self.names]
        self.pins = self.root/"missed-click.sha256"
        self.pins.write_text("".join(self.lines))
        self.name = self.names[-1]
        (self.root/self.name).write_bytes(self.name.encode())
        (self.root/"channels.yaml").write_bytes(b"layout")

    def selected(self):
        with patch.object(m, "LAYOUT", sha256(b"layout").hexdigest()):
            return m.inputs(self.root, [self.name], here=self.root)

    def test_even_one_file_needs_the_complete_manifest(self):
        self.assertEqual(list(self.selected()), [self.name])
        self.pins.unlink()
        with self.assertRaises(FileNotFoundError):
            self.selected()
        lines = self.lines
        for bad in (lines[:-1], lines[1:], lines+[lines[0]],
                    ["wrong  "+self.names[0]+"\n"]+lines[1:],
                    [lines[0].replace(self.names[0], "other.flac")]+lines[1:]):
            self.pins.write_text("".join(bad))
            with self.assertRaises(ValueError):
                self.selected()

    def test_audio_and_sample_changes(self):
        (self.root/self.name).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Wrong version"):
            self.selected()
        (self.root/"missed-click-sample.txt").write_text(self.name)
        with self.assertRaisesRegex(ValueError, "86 filenames"):
            self.selected()

    def test_wrong_view_or_hash(self):
        out = self.root/"checks"
        out.mkdir()
        digest = self.selected()[self.name]
        path = out/(self.name+".A.json")
        data = dict(side="A", file=self.name, sha256=digest, start=0)
        path.write_text(json.dumps(data))
        self.assertEqual(m.report(self.root, self.name, digest, "A"), data)
        for edit in (dict(side="B"), dict(sha256="0"*64), dict(file="other"), dict(start=300)):
            path.write_text(json.dumps(data | edit))
            with self.assertRaises(ValueError):
                m.report(self.root, self.name, digest, "A")


if __name__ == "__main__":
    unittest.main()
