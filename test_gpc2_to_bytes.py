import tempfile
import unittest
from pathlib import Path
from gpc2 import GPC2


class ToBytesTests(unittest.TestCase):
    def test_to_bytes_matches_save(self):
        original = Path('/mnt/data/tdata.gp2')
        if not original.exists():
            self.skipTest('tdata.gp2 unavailable')
        archive = GPC2.open(original)
        member = archive.list()[0]
        archive.replace(member, archive.files[member] + b'!')
        output = archive.to_bytes()
        self.assertIsInstance(output, bytes)
        self.assertEqual(GPC2(output).files, archive.files)
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / 'out.gp2'
            archive.save(target)
            self.assertEqual(target.read_bytes(), output)

    def test_to_bytes_unchanged(self):
        original = Path('/mnt/data/tdata.gp2')
        if not original.exists():
            self.skipTest('tdata.gp2 unavailable')
        archive = GPC2.open(original)
        self.assertEqual(GPC2(archive.to_bytes()).files, archive.files)


if __name__ == '__main__':
    unittest.main()
