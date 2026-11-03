"""End-to-end CLI tests. Run: python -m unittest test_gpc2_cli -v"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from gpc2 import GPC2

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / 'gpc2.py'
SOURCE = HERE / 'sklname.gp2'


class CLITests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def run_cli(self, *args, ok=True):
        p = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                           text=True, capture_output=True)
        self.assertEqual(p.returncode == 0, ok, p.stdout + p.stderr)
        return p

    def test_list_json_and_verify(self):
        data = json.loads(self.run_cli('list', SOURCE, '--json').stdout)
        self.assertEqual(data['members'], 5)
        self.assertTrue(any(x['name'] == 'sklname_en.bin' for x in data['files']))
        self.assertIn('OK:', self.run_cli('verify', SOURCE).stdout)

    def test_extract_pack_and_overwrite_guard(self):
        folder = self.root / 'extract'
        self.run_cli('extract', SOURCE, folder)
        self.run_cli('extract', SOURCE, folder, ok=False)
        self.run_cli('extract', SOURCE, folder, '--force')
        dest = self.root / 'packed.gp2'
        self.run_cli('pack', SOURCE, folder, dest)
        self.assertEqual(GPC2.open(dest).files, GPC2.open(SOURCE).files)
        (folder / 'sklname_en.bin').write_bytes(b'New text data')
        dest2 = self.root / 'modified.gp2'
        self.run_cli('pack', SOURCE, folder, dest2)
        self.assertEqual(GPC2.open(dest2).files['sklname_en.bin'], b'New text data')

    def test_replace_add_remove_and_rebuild(self):
        data = self.root / 'member.bin'; data.write_bytes(b'ABC' * 32)
        modified = self.root / 'replace.gp2'
        self.run_cli('replace', SOURCE, 'sklname_en.bin', data, modified)
        self.assertEqual(GPC2.open(modified).files['sklname_en.bin'], data.read_bytes())
        added = self.root / 'added.gp2'
        self.run_cli('add', modified, 'new_member.bin', data, added, '--codec', 'lz77')
        self.assertEqual(GPC2.open(added).files['new_member.bin'], data.read_bytes())
        removed = self.root / 'removed.gp2'
        self.run_cli('remove', added, removed, 'new_member.bin')
        self.assertNotIn('new_member.bin', GPC2.open(removed).files)
        self.run_cli('rebuild', SOURCE, self.root / 'rebuild.gp2')
        self.assertEqual(GPC2.open(self.root / 'rebuild.gp2').files, GPC2.open(SOURCE).files)

    def test_errors_do_not_write_output(self):
        out = self.root / 'bad.gp2'
        self.assertIn('error:', self.run_cli('replace', SOURCE, 'missing', SOURCE, out, ok=False).stderr)
        self.assertFalse(out.exists())
        self.run_cli('rebuild', SOURCE, SOURCE, ok=False)
        self.run_cli('pack', SOURCE, self.root, out, ok=False)
        self.assertFalse(out.exists())

    def test_pack_sync(self):
        folder = self.root / 'extract'
        self.run_cli('extract', SOURCE, folder)
        (folder / 'sklname_fr.bin').unlink()
        (folder / 'new.bin').write_bytes(b'new!')
        out = self.root / 'sync.gp2'
        self.run_cli('pack', SOURCE, folder, out, ok=False)
        self.run_cli('pack', SOURCE, folder, out, '--sync', '--codec', 'stored')
        files = GPC2.open(out).files
        self.assertNotIn('sklname_fr.bin', files)
        self.assertEqual(files['new.bin'], b'new!')


if __name__ == '__main__':
    unittest.main()
