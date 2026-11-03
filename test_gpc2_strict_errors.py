"""Strict malformed-input and safe-save regressions."""
import struct
import tempfile
import unittest
from pathlib import Path
from gpc2 import GPC2, decode_region, rle_decode

ROOT=Path(__file__).parent

class StrictErrors(unittest.TestCase):
    def test_stored_truncation(self):
        for size in (3, 5, 200):
            with self.subTest(size=size), self.assertRaisesRegex(ValueError, 'Truncated stored'):
                decode_region(struct.pack('<I',size<<3)+b'AB')

    def test_rle_output_overrun(self):
        for data,size in [(b'\x80Z',2),(b'\x02ABC',2)]:
            with self.subTest(data=data),self.assertRaisesRegex(ValueError,'exceed.*declared size'):
                rle_decode(data,size)

    def test_zero_members_rejected(self):
        raw=bytearray((ROOT/'sklname.gp2').read_bytes())
        raw[4]=0;raw[5]&=0xf0
        with self.assertRaisesRegex(ValueError,'Invalid member count'):
            GPC2(raw)

    def test_empty_archive_save_rejected_without_output(self):
        a=GPC2.open(ROOT/'sklname.gp2')
        for name in list(a.files):a.remove(name)
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/'out.gp2'
            with self.assertRaisesRegex(ValueError,'between 1 and 4095'):
                a.save(target)
            self.assertFalse(target.exists())

    def test_unsafe_name_rejected(self):
        a=GPC2.open(ROOT/'sklname.gp2')
        for name in ('../bad','/absolute','a//b','a\\b','a\x00b','é'):
            with self.subTest(name=name),self.assertRaises((ValueError,UnicodeError)):
                a.add(name,b'hi')

    def test_bad_codec_no_output(self):
        a=GPC2.open(ROOT/'sklname.gp2')
        with self.assertRaisesRegex(ValueError,'codec'):
            a.add('test.bin',b'hi',codec=9)

if __name__=='__main__':unittest.main()
