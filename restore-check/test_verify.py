import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from verify import compare


class RestoreTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.a, self.b = [Path(tmp.name) / key for key in ("a", "b")]
        for root in (self.a, self.b):
            (root / "nested").mkdir(parents=True)
            (root / "nested" / "zero").write_bytes(b"")
            (root / "photo").write_bytes(b"abc")

    def test_match(self):
        self.assertEqual(list(compare(self.a, self.b)), [])

    def test_same_size_corruption(self):
        (self.b / "photo").write_bytes(b"abd")
        self.assertEqual(list(compare(self.a, self.b)), [("sha256", "photo")])

    def test_differences(self):
        (self.b / "photo").write_bytes(b"x")
        (self.b / "nested" / "zero").rename(self.b / "extra")
        self.assertEqual(list(compare(self.a, self.b)), [
            ("extra", "extra"), ("missing", "nested/zero"), ("size", "photo")])

    def test_overlap(self):
        for target in (self.a, self.a / "nested"):
            with self.assertRaises(ValueError):
                list(compare(self.a, target))

    def test_unavailable(self):
        with self.assertRaises(FileNotFoundError):
            list(compare(self.a, self.b / "missing"))
