import unittest
from unittest.mock import Mock
from flight import Navigator,navigation,Navigation,Halt

class Tests(unittest.TestCase):
    def setUp(self):
        self.d=Mock()
        self.d.position.return_value=(20,20)
        self.d.move.return_value=(20,20)
        self.stop=Mock()
        self.stop.is_set.return_value=False
        self.stop.wait.return_value=False
        self.scope=navigation('Find complete using next or view.')
        self.scan=Mock()
        self.nav=Navigator(self.d,Mock(),self.stop,self.scan)
        self.a=[('Next',10,10)]
        self.b=[('View',50,50)]
        self.c=[('Complete',10,10)]
    def test_adaptive(self):
        self.scan.side_effect=[self.a]*3+[[],self.a]+[self.b]*3+[self.c]*2
        self.assertEqual(self.nav.navigate(self.scope),2)
        self.assertEqual(self.d.click.call_count,2)
    def test_done(self):
        self.scan.return_value=self.c
        self.assertEqual(self.nav.navigate(self.scope),0)
        self.d.click.assert_not_called()
    def test_stuck(self):
        self.scan.return_value=self.a
        self.assertRaises(Halt,self.nav.navigate,self.scope)
        self.d.click.assert_called_once()
    def test_cycle(self):
        self.scan.side_effect=[self.a]*3+[self.b]*3+[self.a]*2
        self.assertRaises(Halt,self.nav.navigate,self.scope)
        self.assertEqual(self.d.click.call_count,2)
    def test_no_click(self):
        for view in [self.a*2, self.a+[('Payment',1,1)],[('Delete',10,10)],[],[('Back',3,4)]]:
            self.scan.return_value=view
            self.assertRaises(Halt,self.nav.navigate,self.scope)
        self.d.click.assert_not_called()
    def test_recheck(self):
        self.scan.side_effect=[self.a,self.a,[('next',11,10)]]
        self.assertRaises(Halt,self.nav.navigate,self.scope)
        self.d.click.assert_not_called()
    def test_cancel(self):
        self.scan.return_value=self.a
        self.d.move.side_effect=lambda p:setattr(self.stop.is_set,'return_value',True)
        self.assertRaises(Halt,self.nav.navigate,self.scope)
        self.d.click.assert_not_called()
    def test_limit(self):
        self.scan.side_effect=[self.a]*3+[self.b]*2
        self.assertRaises(Halt,self.nav.navigate,Navigation('complete',('next','view'),1))
        self.d.click.assert_called_once()
    def test_invalid(self):
        for s in ['find x using next or delete','find x via submit','find x using next or next','find x via click next','find x using next then type hello']:
            self.assertRaises(ValueError,navigation,s)

if __name__=='__main__':unittest.main()
