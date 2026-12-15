import sqlite3, tempfile, os, unittest
from pathlib import Path
import fitz
from invoice_logic import rule_extract, verify
ROOT=Path(__file__).resolve().parents[1]
FIX=ROOT/'sample_invoices'

class SamplePdfTests(unittest.TestCase):
    def setUp(self):
        self.db=tempfile.mktemp(suffix='.db')
        with sqlite3.connect(self.db) as c:
            c.execute('CREATE TABLE invoices(id INTEGER PRIMARY KEY, vendor TEXT, invoice_number TEXT, total REAL, file_hash TEXT UNIQUE, status TEXT)')
    def tearDown(self):
        if os.path.exists(self.db): os.remove(self.db)
    def read(self,name):
        doc=fitz.open(FIX/name)
        return '\n'.join(page.get_text() for page in doc)
    def test_clean_pdf(self):
        d=rule_extract(self.read('01_clean_northstar.pdf'))
        self.assertEqual(d['invoice_number'],'NS-10482'); self.assertEqual(d['total'],48.0); self.assertEqual(d['currency'],'INR')
        self.assertEqual(len(d['line_items']),1)
    def test_missing_number_pdf(self):
        d=rule_extract(self.read('02_missing_invoice_number.pdf'))
        self.assertIsNone(d['invoice_number'])
        self.assertTrue(any('invoice number' in x.lower() for x in verify(d,'2'*64,self.db)['warnings']))
    def test_mismatch_pdf(self):
        d=rule_extract(self.read('03_arithmetic_mismatch.pdf'))
        v=verify(d,'3'*64,self.db)
        self.assertTrue(any('Arithmetic mismatch' in x for x in v['warnings']))
    def test_duplicate_candidate_pdf(self):
        first=rule_extract(self.read('01_clean_northstar.pdf'))
        with sqlite3.connect(self.db) as c:
            c.execute('INSERT INTO invoices(vendor,invoice_number,total,file_hash,status) VALUES(?,?,?,?,?)',(first['vendor'],first['invoice_number'],first['total'],'1'*64,'REVIEW REQUIRED'))
        second=rule_extract(self.read('04_duplicate_candidate.pdf'))
        self.assertIsNotNone(verify(second,'4'*64,self.db)['duplicate'])
    def test_messy_layout_pdf(self):
        d=rule_extract(self.read('05_messy_layout.pdf'))
        self.assertEqual(d['total'],93.0)
        self.assertEqual(len(d['line_items']),0)  # Known limitation: column layout is not reconstructed.
        self.assertTrue(any('line items' in x.lower() for x in verify(d,'5'*64,self.db)['warnings']))

if __name__=='__main__': unittest.main()


