import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from slash_navigator import Navigator, Listing, ancestor, scan, visible, clip, window_slice


class NavigatorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.start = self.root / 'work' / 'current'
        self.start.mkdir(parents=True)
        for path in ('work/parent', 'work/partner', 'archive', 'work/current/child', 'work/current/chisel', 'work/current/Source Code'):
            (self.root / path).mkdir()
        (self.start / 'file.txt').write_text('fixture')
        self.nav = Navigator(self.start)

    def test_parent(self):
        self.nav.edit('/')
        self.assertEqual(self.nav.ghost(), '')
        self.assertTrue(self.nav.commit())
        self.assertEqual(self.nav.cwd, self.start.parent)

    def test_sibling(self):
        self.nav.edit('/parent')
        self.assertTrue(self.nav.commit())
        self.assertEqual(self.nav.cwd, self.root / 'work/parent')

    def test_ancestor_search(self):
        self.nav.edit('//arc')
        self.assertEqual(self.nav.panes()[0], self.root)
        self.assertTrue(self.nav.commit())
        self.assertEqual(self.nav.cwd, self.root / 'archive')

    def test_child(self):
        self.nav.edit('\\child')
        self.assertTrue(self.nav.commit())
        self.assertEqual(self.nav.cwd, self.start / 'child')

    def test_preview_does_not_move(self):
        self.nav.edit('/par')
        self.assertEqual(self.nav.matches(), ('parent', 'partner'))
        self.assertEqual(self.nav.cwd, self.start)
        self.assertEqual(self.nav.ghost(), 'ent')

    def test_cycle(self):
        self.nav.edit('/par')
        self.nav.complete()
        self.assertEqual(self.nav.command, '/parent')
        self.nav.complete()
        self.assertEqual(self.nav.command, '/partner')
        self.nav.complete(-1)
        self.assertEqual(self.nav.command, '/parent')

    def test_selection_commit(self):
        self.nav.edit('/par')
        self.nav.move(1)
        self.assertTrue(self.nav.commit())
        self.assertEqual(self.nav.cwd, self.root / 'work/partner')

    def test_tab_uses_selection(self):
        self.nav.edit('/par')
        self.nav.move(1)
        self.nav.complete()
        self.assertEqual(self.nav.command, '/partner')

    def test_case_and_space(self):
        self.nav.edit('\\source c')
        self.assertEqual(self.nav.ghost(), 'ode')
        self.nav.complete()
        self.assertEqual(self.nav.command, '\\Source Code')
        self.assertTrue(self.nav.commit())

    def test_missing(self):
        self.nav.edit('\\missing')
        self.assertFalse(self.nav.commit())
        self.assertEqual(self.nav.cwd, self.start)

    def test_stale(self):
        self.nav.edit('\\child')
        (self.start / 'child').rmdir()
        self.assertFalse(self.nav.commit())
        self.assertEqual(self.nav.cwd, self.start)
        self.nav.refresh()
        self.assertEqual(self.nav.matches(), ())

    def test_refresh(self):
        (self.start / 'new').mkdir()
        self.nav.edit('\\new')
        self.assertEqual(self.nav.matches(), ())
        self.nav.refresh()
        self.assertEqual(self.nav.matches(), ('new',))

    def test_inaccessible(self):
        self.nav.edit('\\child')
        with patch('slash_navigator.scan', return_value=Listing(error='denied')):
            self.assertFalse(self.nav.commit())
        self.assertEqual(self.nav.cwd, self.start)
        self.assertEqual(self.nav.status, 'denied')

    def test_files_excluded(self):
        self.assertNotIn('file.txt', scan(self.start).names)

    def test_root_saturation(self):
        root = Path(self.start.anchor)
        self.assertEqual(ancestor(self.start, 999), root)
        self.assertEqual(ancestor(root, 3), root)

    def test_no_process_chdir(self):
        original = Path.cwd()
        self.nav.edit('/')
        self.nav.commit()
        self.assertEqual(Path.cwd(), original)

    def test_input_grammar(self):
        self.nav.append('x')
        self.assertEqual(self.nav.command, '')
        self.nav.append('/')
        self.nav.append('/')
        self.nav.append('a')
        self.nav.append('/')
        self.assertEqual(self.nav.command, '//a')

    def test_display(self):
        self.assertNotIn('\x1b', visible('a\x1bb'))
        self.assertEqual(clip('abc', 2), 'ab')
        self.assertEqual(clip('界a', 2), '界')
        self.assertEqual(window_slice(tuple(range(20)), 19, 4), (16, (16, 17, 18, 19)))


if __name__ == '__main__':
    unittest.main()
