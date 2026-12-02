"""Common behavioral probes: run unchanged against R4 and R5."""
import tempfile, unittest
from pathlib import Path
import slash_navigator as sn
class RaceBaseline(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.root=Path(t.name).resolve(); self.start=self.root/'current'; self.start.mkdir(); self.target=self.start/'child'; self.target.mkdir()
    def test_directory_substitution(self):
        n=sn.Navigator(self.start); n.edit('\\child'); self.target.rename(self.start/'old'); self.target.mkdir(); self.assertFalse(n.commit()); self.assertEqual(n.cwd,self.start)
    def test_symlink_retarget(self):
        b=self.root/'other'; b.mkdir(); link=self.start/'alias'; link.symlink_to(self.target); n=sn.Navigator(self.start); n.edit('\\alias'); link.unlink(); link.symlink_to(b); self.assertFalse(n.commit()); self.assertEqual(n.cwd,self.start)
    def test_current_replacement(self):
        n=sn.Navigator(self.start); n.edit('\\child'); self.start.rename(self.root/'old-current'); self.start.mkdir(); (self.start/'child').mkdir(); self.assertFalse(n.commit()); self.assertEqual(n.cwd,self.start)
    def test_parent_replacement(self):
        a=self.root/'upper'; a.mkdir(); start=a/'current'; start.mkdir(); (a/'peer').mkdir(); n=sn.Navigator(start); n.edit('/peer'); a.rename(self.root/'old-upper'); a.mkdir(); (a/'current').mkdir(); (a/'peer').mkdir(); self.assertFalse(n.commit()); self.assertEqual(n.cwd,start)
if __name__=='__main__': unittest.main(verbosity=2)
