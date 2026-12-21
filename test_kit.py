"""Offline regression tests. Only synthetic in-memory teaching pages are used."""
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import pymupdf as pdf

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT/'radiology-study/scripts'))
from cases import pairs, render, figures
from library import search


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

            again = Path(tmp)/'again.png'
            detail = Path(tmp)/'detail.png'
            render(doc[2],1,again,None)
            self.assertEqual(first.read_bytes(), again.read_bytes())
            render(doc[2],1,detail,[50,50,20,20],detail=True)
            closeup = pdf.Pixmap(str(detail))
            self.assertLess(closeup.width, pdf.Pixmap(str(first)).width)
            self.assertFalse(closeup.is_unicolor)
            with self.assertRaises(ValueError):
                render(doc[2],1,detail,None,detail=True)

    def test_ranking(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'intro.md').write_text('CT example of a case')
            (root/'target.txt').write_text('pulmonary infarction')
            (root/'notes.md').write_text('infarcts')
            (root/'false.md').write_text('CTA')
            hits = search(root,'CT example of pulmonary infarction')['hits']
            self.assertEqual([h['path'] for h in hits], ['target.txt','intro.md'])
            variants = search(root,'infarct')['hits']
            self.assertEqual(len(variants),2)
            self.assertTrue(all(h['prefix_matches']==['infarct'] for h in variants))
            with self.assertRaises(ValueError):
                search(root,'show me an example')
            with self.assertRaises(ValueError):
                search('', 'CT')
            (root/'teaching.pdf').write_bytes(b'')
            with patch('library.pymupdf',None):
                result = search(root,'teaching')
                self.assertFalse(result['pdf_search_available'])
                self.assertEqual(result['hits'][0]['match'],'filename only')

    def test_library(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root/'Teaching'
            folder.mkdir()
            with pdf.open() as doc:
                doc.new_page()
                p = doc.new_page()
                p.insert_text((20,30),'shared signal')
                pix = pdf.Pixmap(pdf.csRGB, pdf.IRect(0,0,30,30))
                pix.clear_with(99)
                p.insert_image(pdf.Rect(30,60,140,170),pixmap=pix)
                self.assertFalse(figures(p))
                self.assertEqual(len(figures(p, .012)),1)
                doc.save(folder/'book.pdf')
            (folder/'note.md').write_text('signal')
            (folder/'.hidden.md').write_text('shared signal')
            (root/'outside.txt').write_text('shared signal')
            (folder/'external.txt').symlink_to(root/'outside.txt')
            (folder/'alias').symlink_to(root, target_is_directory=True)
            first=search(folder,'shared signal',budget=1)
            self.assertEqual(first['counts']['pages_without_text'],1)
            second=search(folder,'shared signal',offset=first['next_offset'])
            self.assertEqual([(x['path'],x['page']) for x in second['hits']],
                             [('book.pdf',2),('note.md',None)])
            self.assertIsNone(second['next_offset'])
            with self.assertRaises(ValueError):
                search(Path.home(),'signal')

    def test_distribution(self):
        with ZipFile(ROOT/'Radiology-Study-Kit.zip') as z:
            self.assertIsNone(z.testzip())
            self.assertFalse(any(n.lower().endswith(('.pdf','.png','.jpg','.json')) for n in z.namelist()))
            with ZipFile(io.BytesIO(z.read('Radiology-Study-Kit/radiology-study.zip'))) as small:
                self.assertEqual(set(small.namelist()),{'radiology-study/SKILL.md','radiology-study/scripts/cases.py','radiology-study/scripts/library.py'})
                for path in small.namelist():
                    self.assertEqual(small.read(path),(ROOT/path).read_bytes())


if __name__=='__main__':
    unittest.main()
