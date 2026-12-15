import os, sys, tempfile, sqlite3, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import invoice_logic

class InvoiceExtractionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.mktemp(suffix='.db')
        with sqlite3.connect(self.tmp) as c:
            c.execute('''CREATE TABLE invoices(id INTEGER PRIMARY KEY, vendor TEXT, invoice_number TEXT, total REAL, file_hash TEXT UNIQUE, status TEXT)''')
    def tearDown(self):
        if os.path.exists(self.tmp): os.remove(self.tmp)
    def test_regular_invoice(self):
        text='''Northstar Office Supplies Ltd\nINVOICE NUMBER: NS-10482\nInvoice Date: 12/11/2026\nDue Date: 12/12/2026\nPaper A4 10 4.00 40.00\nSubtotal: 40.00\nVAT 20%: 8.00\nTotal Due: ₹48.00'''
        d=invoice_logic.rule_extract(text)
        self.assertEqual(d['invoice_number'],'NS-10482')
        self.assertEqual(d['total'],48.0)
        self.assertEqual(d['line_items'][0]['line_total'],40.0)
    def test_missing_invoice_number_is_not_invented(self):
        d=invoice_logic.rule_extract('Civic Cleaning\nInvoice Date: 2026-11-12\nTotal Due: ₹120.00')
        self.assertIsNone(d['invoice_number'])
    def test_arithmetic_mismatch_flags_review(self):
        d={'vendor':'Acme','invoice_number':'A-100','invoice_date':'2026-11-01','currency':'INR','subtotal':100,'tax':20,'total':125,'line_items':[]}
        verdict=invoice_logic.verify(d,'a'*64,self.tmp)
        self.assertEqual(verdict['status'],'REVIEW REQUIRED')
        self.assertTrue(any('Arithmetic mismatch' in w for w in verdict['warnings']))
    def test_duplicate_invoice_number_is_flagged(self):
        with sqlite3.connect(self.tmp) as c:
            c.execute("INSERT INTO invoices(vendor,invoice_number,total,file_hash,status) VALUES('Northstar','NS-7',50,?,'REVIEW REQUIRED')",('b'*64,))
        d={'vendor':'Northstar','invoice_number':'NS-7','invoice_date':'2026-11-01','currency':'INR','subtotal':50,'tax':0,'total':50,'line_items':[{'description':'Item','quantity':1,'unit_price':50,'line_total':50}]}
        verdict=invoice_logic.verify(d,'c'*64,self.tmp)
        self.assertIsNotNone(verdict['duplicate'])
        self.assertTrue(any('duplicate' in w.lower() for w in verdict['warnings']))
    def test_line_item_calculation_mismatch(self):
        d={'vendor':'Acme','invoice_number':'A-2','invoice_date':'2026-11-01','currency':'INR','subtotal':30,'tax':0,'total':30,'line_items':[{'description':'Pens','quantity':2,'unit_price':10,'line_total':25}]}
        verdict=invoice_logic.verify(d,'d'*64,self.tmp)
        self.assertTrue(any('Line item calculation mismatch' in w for w in verdict['warnings']))

if __name__=='__main__': unittest.main()


