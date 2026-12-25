import unittest
from orbit_session import arguments

class Sessions(unittest.TestCase):
    def test_demo_isolated(self):
        args=arguments('demo','anything','delete')
        self.assertIn('--fake',args)
        self.assertNotIn('delete',args)
        self.assertIn('dry-run',args)

    def test_private(self):
        for mode in ('guide','dry-run','background'):
            args=arguments(mode,'notepad','show help')
            self.assertEqual(args[args.index('--private')+1],'notepad')
            self.assertNotIn('--yes',args)
            self.assertNotIn('--fake',args)

    def test_refusals(self):
        for values in [('drive','notepad','go'),('background','','go'),('guide','--yes','go'),
                       ('guide','notepad',''),('background','WindowsTerminal','go')]:
            with self.assertRaises(ValueError):arguments(*values)

if __name__=='__main__':unittest.main()
