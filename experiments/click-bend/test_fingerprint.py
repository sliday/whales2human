import runpy
import unittest
from pathlib import Path

f = runpy.run_path(str(Path(__file__).with_name("fingerprint.py")))


class Tests(unittest.TestCase):
    def test_offset(self):
        raw = b"".join(k.to_bytes(4, "little") for k in range(9000))
        self.assertEqual(f["align"](raw[:24000], raw[4800:], 1202, 4), 1200)
        self.assertIsNone(f["align"](raw[:24000], raw[4800:], 1801, 4))
        self.assertIsNone(
            f["align"](raw[:24000], raw[4800:18000] + b"1234" + raw[18004:], 1200, 4)
        )
        self.assertIsNone(f["align"](bytes(24000), bytes(24000), 1200, 4))
        self.assertIsNone(f["align"](raw, raw[-4796:], 7801, 4))
        self.assertEqual(f["align"](raw, raw[-4800:], 7800, 4), 7800)

    def test_samples(self):
        v = {"ICI1": "0.1234567", "ICI2": "0.1234567", "IPI1": "0", "IPI2": "3.1"}
        self.assertEqual(f["sample"](v, 1), 60000)
        self.assertEqual(f["sample"](v, 3), 89630)
        self.assertEqual(f["ipi"](v, 1), None)
        self.assertEqual(f["ipi"](v, 3), None)

    def test_bins(self):
        self.assertEqual(
            [f["band"](x) for x in [0, 9, 10, 99, 100, 1000, 1999, 2000, 9999]],
            [0, 0, 1, 1, 2, 3, 3, 4, 4],
        )


if __name__ == "__main__":
    unittest.main()
