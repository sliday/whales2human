"""python tools/test_s06.py      needs NumPy and SciPy, no recordings. Made-up records with the known errors go in, clean ones must come out."""
import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import scipy.io

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import s06                                                             # noqa: E402

plain = scipy.io.loadmat


def record(seconds, fs=10.):
    """a made-up whale: smooth depth, posture and heading, a tag fixed at an angle, and what its sensors would read"""
    t = np.arange(int(seconds * fs)) / fs
    p = 400 * np.sin(np.pi * t / 2400) ** 2
    pitch, roll, head = .9 * np.cos(t / 300), .6 * np.sin(t / 170), np.angle(np.exp(1j * (t / 500 + np.sin(t / 90))))
    rx = lambda a: np.stack([np.stack([np.ones_like(a), 0 * a, 0 * a], -1), np.stack([0 * a, np.cos(a), np.sin(a)], -1), np.stack([0 * a, -np.sin(a), np.cos(a)], -1)], -2)
    ry = lambda a: np.stack([np.stack([np.cos(a), 0 * a, np.sin(a)], -1), np.stack([0 * a, np.ones_like(a), 0 * a], -1), np.stack([-np.sin(a), 0 * a, np.cos(a)], -1)], -2)
    rz = lambda a: np.stack([np.stack([np.cos(a), -np.sin(a), 0 * a], -1), np.stack([np.sin(a), np.cos(a), 0 * a], -1), np.stack([0 * a, 0 * a, np.ones_like(a)], -1)], -2)
    world = rx(roll) @ ry(pitch) @ rz(head)
    Aw, Mw = world @ np.array([0, 0, 1.]), 45 * world @ np.array([np.cos(.8), 0, np.sin(.8)])
    turn = (rz(np.array([.7])) @ ry(np.array([.5])))[0]
    column = lambda x: x[:, None]
    return {"p": column(p), "pitch": column(pitch), "roll": column(roll), "head": column(head), "A": Aw @ turn, "M": Mw @ turn, "Aw": Aw, "Mw": Mw, "fs": np.array([[fs]])}


def angles(m):
    """posture and heading as the files hold them, worked out from the turned axes"""
    A = m["Aw"] / np.linalg.norm(m["Aw"], axis=1, keepdims=True)
    pitch, roll = np.arcsin(np.clip(A[:, 0], -1, 1)), np.arctan2(A[:, 1], A[:, 2])
    M = m["Mw"]
    x = M[:, 0] * np.cos(pitch) - M[:, 1] * np.sin(roll) * np.sin(pitch) - M[:, 2] * np.cos(roll) * np.sin(pitch)
    return pitch, roll, np.arctan2(-(M[:, 1] * np.cos(roll) - M[:, 2] * np.sin(roll)), x)


class Repairs(unittest.TestCase):
    def setUp(self):
        self.box = tempfile.TemporaryDirectory()
        self.old = {k: os.environ.pop(k, None) for k in ("S06_REPAIR", "S06_COMPASS")}

    def tearDown(self):
        self.box.cleanup()
        os.environ.update({k: v for k, v in self.old.items() if v is not None})

    def save(self, m, tag, ending="prh10.mat"):
        f = Path(self.box.name) / (tag + ending)
        scipy.io.savemat(f, m)
        return f

    def test_faults_are_bridged_and_nothing_else_moves(self):
        m = record(4200)
        want = m["p"].copy()
        for a, b in s06.FAULTS["sw15_078b"]:
            m["p"][int(a * 10):int(b * 10) + 1] += 900
        got = s06.loadmat(self.save(m, "sw15_078b"))
        self.assertLess(np.abs(got["p"] - want).max(), 2)
        far = np.ones(len(want), bool)
        for a, b in s06.FAULTS["sw15_078b"]:
            far[max(0, int(a * 10) - 11):int(b * 10) + 13] = False
        np.testing.assert_array_equal(got["p"][far], want[far])
        self.assertEqual(got["p"].shape, want.shape)

    def test_the_record_ends_where_the_tag_came_off(self):
        got = s06.loadmat(self.save(record(23000), "sw15_061c"))
        self.assertEqual({len(got[k]) for k in ("p", "pitch", "A", "Mw")}, {218600})
        self.assertEqual(got["fs"].shape, (1, 1))

    def test_a_mirrored_sensor_is_turned_back(self):
        """the errors as #1613 and #2118 describe them, put into a clean record, for either sensor"""
        for blame in ("acc", "mag"):
            good = record(1200)
            np.testing.assert_allclose(np.concatenate(angles(good)[:2]), np.concatenate([good["pitch"], good["roll"]]).ravel(), atol=1e-6)
            m, mirror = {k: v.copy() for k, v in good.items()}, np.array([-1, 1, 1.])
            turn = m["Aw"].T @ m["A"] @ np.linalg.inv(m["A"].T @ m["A"])
            if blame == "mag":                                         # one axis of the magnetometer
                m["M"] = m["M"] * mirror
                m["Mw"] = m["M"] @ turn.T
            else:                                                      # one axis of the accelerometer, and the frame that was fitted to it
                m["A"] = m["A"] * mirror
                wrong = np.diag([1, -1, 1]) @ turn @ np.diag(mirror)
                m["Aw"], m["Mw"] = m["A"] @ wrong.T, m["M"] @ wrong.T
            m["pitch"], m["roll"], m["head"] = (x[:, None] for x in angles(m))
            f = self.save(m, "sw14_119b")
            self.assertGreater(np.abs(np.angle(np.exp(1j * (plain(f)["head"] - angles(good)[2][:, None])))).max(), .5)
            got = s06.loadmat(f, blame=blame)
            for k in ("A", "M", "Aw", "Mw"):
                np.testing.assert_allclose(got[k], good[k], atol=1e-6, err_msg=f"{k}, {blame}")
            for k, want in zip(("pitch", "roll", "head"), angles(good)):
                np.testing.assert_allclose(np.exp(1j * got[k][:, 0]), np.exp(1j * want), atol=1e-6, err_msg=f"{k}, {blame}")
            again = s06.loadmat(self.save(got, "sw14_119b"), blame=blame)
            np.testing.assert_array_equal(again["head"], got["head"])

    def test_only_what_was_asked_for_comes_back(self):
        f = self.save(record(1200), "sw14_106b")
        self.assertEqual({k for k in s06.loadmat(f, variable_names=["head", "fs"]) if k[:2] != "__"}, {"head", "fs"})
        self.assertEqual(s06.loadmat(f, variable_names="p", squeeze_me=True)["p"].shape, (12000,))

    def test_other_files_and_none_stay_as_they_are(self):
        m = record(1200)
        for name, choice in (("sw17_001a", None), ("sw14_106b", ())):
            got = s06.loadmat(self.save(m, name), repair=choice)
            for k in m:
                np.testing.assert_array_equal(got[k], m[k])
        self.assertIsNone(s06.tag_of("other.mat"))

    def test_what_is_not_repaired_is_said(self):
        self.assertIn("NOT repaired", " ".join(s06.notes(s06.loadmat(self.save(record(1200), "sw16_133b", "prh13.mat")))))

    def test_a_wrong_choice_is_refused(self):
        for bad in ({"S06_REPAIR": "fault"}, {"S06_COMPASS": "both"}):
            os.environ.update(bad)
            with self.assertRaises(ValueError):
                s06.loadmat(self.save(record(300), "sw14_106b"))
            for k in bad:
                del os.environ[k]

    def test_an_old_program_reads_repaired_records(self):
        f = self.save(record(23000), "sw15_061c")
        for i, line in enumerate(("from scipy.io import loadmat", "import scipy.io; loadmat = scipy.io.loadmat")):
            old = Path(self.box.name) / f"old{i}.py"
            old.write_text(line + "\nimport sys; print(len(loadmat(sys.argv[1])['p']))\n")
            path = {"PYTHONPATH": str(HERE / "s06_path")}
            for command, more in (([str(HERE / "s06.py"), "run", str(old)], {}), (["-I", str(HERE / "s06.py"), "run", str(old)], {}), ([str(old)], path)):
                out = subprocess.run([sys.executable, *command, str(f)], capture_output=True, text=True, env={**os.environ, **more})
                self.assertEqual(out.stdout.strip(), "218600", out.stderr)
                self.assertIn("s06.py: sw15_061c: ", out.stderr)
            out = subprocess.run([sys.executable, "-I", str(old), str(f)], capture_output=True, text=True, env={**os.environ, **path})
            self.assertNotIn("s06.py", out.stderr)                       # -I ignores PYTHONPATH: not repaired, and no line says it was
            self.assertNotEqual(out.stdout.strip(), "218600")

    def test_the_check_finds_a_missing_error(self):
        self.save(record(4200), "sw15_078b")
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(s06.check(self.box.name), 2)
        self.assertIn("NOT SEEN", said.getvalue())


if __name__ == "__main__":
    unittest.main()
