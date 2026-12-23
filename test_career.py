import unittest
from career import *

class Cases(unittest.TestCase):
    def test_match(self):
        entry=dict(resume='BCA Python JavaSQL JavaScript',listing='BCA 2027 Bengaluru Python 5–7 LPA')
        result=evaluate({**entry,**extract(entry)})
        self.assertTrue(result['candidate'])
        self.assertEqual(result['matched'],['Python'])
        for suffix in [' BCA not eligible',' 4 LPA',' up to']:
            self.assertFalse(evaluate({**entry,**extract(entry),'listing':entry['listing']+suffix})['candidate'])
        self.assertFalse(evaluate({**entry,**extract(entry),'minimum':6})['candidate'])
    def test_receipt(self):
        self.assertIn('Confirmation text',contact_status('Your application has been received'))
        self.assertIn('Possible failure',contact_status('not submitted. Thank you for applying'))
        self.assertIn('Unconfirmed',contact_status('Click Submit to continue'))
    def test_graph(self):
        try:import langgraph
        except ImportError:self.skipTest('optional LangGraph')
        self.assertTrue(workflow().invoke(dict(resume='Python',listing='BCA 2027 Bangalore Python 5 LPA'))['candidate'])
if __name__=='__main__':unittest.main()
