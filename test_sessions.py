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

    def test_full_desktop(self):
        from vaaniqora import command
        for live in (False,True):
            args=command('voice','',live,'test.toml','tmp')
            self.assertIn('--live' if live else '--dry-run',args)
            self.assertIn('--voice',args)
            self.assertNotIn('--yes-live',args)
            self.assertNotIn('--no-confirm',args)
        with self.assertRaises(ValueError):command('text','',True,'config','tmp')
    def test_queue_and_languages(self):
        from vaaniqora import command
        args=command('text','Open editor\nType hello',False,'conf','tmp')
        self.assertEqual(args[-2:],['--text=Open editor','--text=Type hello'])
        self.assertIn('--dry-run',args)
        for lang in ['auto','en','te','hi']:
            self.assertEqual(command('voice','',False,'conf','tmp',lang)[-1],lang)
        with self.assertRaises(ValueError):
            command('text','a\n'*6,True,'conf','tmp')
if __name__=='__main__':unittest.main()
