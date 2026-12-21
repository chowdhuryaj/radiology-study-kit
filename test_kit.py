"""Offline regression tests. Only synthetic in-memory teaching pages are used."""
import io
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

import pymupdf as pdf

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT/'radiology-study/scripts'))
from cases import pairs, render


class KitTest(unittest.TestCase):
    def test_casebook(self):
        with pdf.open() as doc, tempfile.TemporaryDirectory() as tmp:
            pic = pdf.Pixmap(pdf.csRGB, pdf.IRect(0, 0, 100, 100))
            pic.clear_with(125)
            for title in ['Case 7','Introduction','Case 7','REPORT - test','Case 8','No key']:
                p = doc.new_page(width=300, height=300)
                p.insert_text((20, 22),title)
                if title.startswith('Case'):
                    p.insert_image(pdf.Rect(50, 50, 250, 250), pixmap=pic)
            self.assertEqual(pairs(doc),[dict(case=7,film=3,report=4,figures=1)])
            first = Path(tmp)/'blind.png'
            other = Path(tmp)/'feedback.png'
            render(doc[2],1,first,None)
            with self.assertRaises(FileExistsError):
                render(doc[2],1,first,None)
            with self.assertRaises(ValueError):
                render(doc[2],1,other,[0,0,90,90])
            render(doc[2],1,other,[50,50,20,20])
            self.assertNotEqual(first.read_bytes(),other.read_bytes())
            self.assertTrue(pdf.Pixmap(str(first)).is_unicolor)
            self.assertFalse(pdf.Pixmap(str(other)).is_unicolor)

    def test_distribution(self):
        with ZipFile(ROOT/'Radiology-Study-Kit.zip') as z:
            self.assertIsNone(z.testzip())
            self.assertFalse(any(n.lower().endswith(('.pdf','.png','.jpg','.json')) for n in z.namelist()))
            with ZipFile(io.BytesIO(z.read('Radiology-Study-Kit/radiology-study.zip'))) as small:
                self.assertEqual(set(small.namelist()),{'radiology-study/SKILL.md','radiology-study/scripts/cases.py'})
                for path in small.namelist():
                    self.assertEqual(small.read(path),(ROOT/path).read_bytes())


if __name__=='__main__':
    unittest.main()
