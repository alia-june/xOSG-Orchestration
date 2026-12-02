"""Fault injection for the supervisor; uses only bounded synthetic children."""
import os,sys,tempfile,unittest,json
from pathlib import Path
import run_hammer as h

class SupervisorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): h.subreaper()
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.root=Path(t.name)
        for d in ('home','tmp'): (self.root/d).mkdir()
    def run_code(self,code,timeout=3):
        result=h.supervise([sys.executable,'-B','-c',code],self.root,h.environment(self.root,1),self.root/'out.log',timeout)
        self.assertTrue(result['cleanup_complete']); self.assertFalse(h.descendants()); return result
    def test_success(self):
        r=self.run_code('print("ok")'); self.assertEqual((r['cause'],r['returncode']),('exit',0))
    def test_nonzero(self):
        r=self.run_code('raise SystemExit(7)'); self.assertEqual(r['returncode'],7)
    def test_timeout(self):
        r=self.run_code('import time; time.sleep(30)',.3); self.assertEqual(r['cause'],'timeout'); self.assertLess(r['elapsed_s'],3)
    def test_detached_timeout(self):
        r=self.run_code('import subprocess,sys,time; subprocess.Popen([sys.executable,"-c","import time; time.sleep(30)"],start_new_session=True); print("child started",flush=True); time.sleep(30)',2.5); self.assertEqual(r['cause'],'timeout'); self.assertIn('child started',(self.root/'out.log').read_text()); self.assertGreaterEqual(len(r['descendants']),2)
    def test_detached_leak_after_success(self):
        r=self.run_code('import subprocess,sys; subprocess.Popen([sys.executable,"-c","import time; time.sleep(30)"],start_new_session=True)'); self.assertEqual(r['cause'],'descendant_leak'); self.assertEqual(r['returncode'],0)
    def test_output_limit(self):
        r=self.run_code('import os; data=b"x"*65536\nwhile True: os.write(1,data)'); self.assertEqual(r['cause'],'output_limit'); self.assertEqual(r['log_bytes'],h.LIMIT)
    def test_inventory(self):
        good=dict(count=2,passed=['a','b'],skipped=0,errors=0,failures=0)
        self.assertTrue(h.validate(good,['a','b']))
        for change in [dict(count=0),dict(passed=['a']),dict(passed=['a','a']),dict(passed=['a','c']),dict(skipped=1),dict(errors=1),dict(failures=1)]:
            self.assertFalse(h.validate({**good,**change},['a','b']))
    def test_environment(self):
        os.environ['HAMMER_TEST_SECRET']='dummy-secret'
        try: self.assertNotIn('HAMMER_TEST_SECRET',h.environment(self.root,1))
        finally: del os.environ['HAMMER_TEST_SECRET']
    def test_hash_change(self):
        for n in h.INPUTS: (self.root/n).write_text(n)
        before=h.hashes(self.root); (self.root/h.INPUTS[0]).write_text('changed'); self.assertNotEqual(before,h.hashes(self.root))

if __name__=='__main__': unittest.main(verbosity=2)
