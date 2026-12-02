"""Deterministic interlock tests: mutations occur only after a checkpoint ACK."""
import os, subprocess, sys, tempfile, threading, unittest
from pathlib import Path
from unittest.mock import patch
from race_gate import Gate
import slash_navigator as sn

STAGES=('selected','base_acquired','target_acquired','target_scanned','before_validate')

class RaceTests(unittest.TestCase):
    def fixture(self, root):
        start=root/'current'; start.mkdir(); target=start/'child'; target.mkdir(); other=root/'other'; other.mkdir()
        return start,target,other

    def at_gate(self, nav, gate, operation):
        result=[]; errors=[]
        def work():
            try: result.append(nav.commit())
            except BaseException as exc: errors.append(exc)
        worker=threading.Thread(target=work,daemon=True); worker.start()
        try:
            gate.wait()
            self.assertTrue(worker.is_alive())
            operation()
        finally:
            gate.release(); worker.join(8)
        self.assertFalse(worker.is_alive(),'worker did not terminate')
        self.assertFalse(errors,repr(errors)); self.assertEqual(len(result),1)
        return result[0]

    def matrix(self, mutation, *, alias=False):
        for stage in STAGES:
            with self.subTest(stage=stage), tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp); start,target,other=self.fixture(root)
                link=start/'alias'
                if alias: link.symlink_to(target)
                gate=Gate(stage); nav=sn.Navigator(start,checkpoint=gate.checkpoint,timeout=10)
                nav.edit('\\alias' if alias else '\\child')
                self.assertFalse(self.at_gate(nav,gate,lambda: mutation(root,start,target,other,link)))
                self.assertEqual(nav.cwd,start); self.assertTrue(nav.needs_refresh)
                self.assertNotEqual(nav.sentinel,'SENTINEL_COMMITTED')
                self.assertFalse(nav.commit(),'retry must require explicit refresh')
        print(f'RACE_MATRIX {mutation.__name__}: {len(STAGES)} checkpoints',flush=True)

    def test_replace_at_every_boundary(self):
        def replace(root,start,target,other,link): target.rename(root/'old'); target.mkdir()
        self.matrix(replace)
    def test_disappear_at_every_boundary(self):
        def disappear(root,start,target,other,link): target.rmdir()
        self.matrix(disappear)
    def test_file_at_every_boundary(self):
        def file(root,start,target,other,link): target.rename(root/'old'); target.write_text('fixture')
        self.matrix(file)
    def test_retarget_at_every_boundary(self):
        def retarget(root,start,target,other,link): link.unlink(); link.symlink_to(other)
        self.matrix(retarget,alias=True)
    def test_current_at_every_boundary(self):
        def current(root,start,target,other,link): start.rename(root/'old'); start.mkdir(); (start/'child').mkdir()
        self.matrix(current)
    def test_target_contents_at_every_boundary(self):
        def contents(root,start,target,other,link): (target/'new').mkdir()
        self.matrix(contents)
    def test_no_mutation_every_boundary(self):
        for stage in STAGES:
            with self.subTest(stage=stage), tempfile.TemporaryDirectory() as tmp:
                start,target,_=self.fixture(Path(tmp)); gate=Gate(stage); nav=sn.Navigator(start,checkpoint=gate.checkpoint,timeout=10); nav.edit('\\child')
                self.assertTrue(self.at_gate(nav,gate,lambda: None)); self.assertEqual(nav.cwd,target); self.assertEqual(nav.sentinel,'SENTINEL_COMMITTED')
    def test_external_process_substitution(self):
        with tempfile.TemporaryDirectory() as tmp:
            start,target,_=self.fixture(Path(tmp)); gate=Gate('target_acquired'); nav=sn.Navigator(start,checkpoint=gate.checkpoint,timeout=10); nav.edit('\\child')
            def mutate(): subprocess.run([sys.executable,'-B','-c','import pathlib,sys; p=pathlib.Path(sys.argv[1]); p.rename(p.parent/"old"); p.mkdir()',str(target)],check=True,timeout=3)
            self.assertFalse(self.at_gate(nav,gate,mutate)); self.assertEqual(nav.cwd,start)
    def test_generation_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            start,target,_=self.fixture(Path(tmp)); nav=sn.Navigator(start); nav.edit('\\child')
            def hook(stage):
                if stage=='target_acquired': nav.edit('\\other')
            nav.checkpoint=hook; self.assertFalse(nav.commit()); self.assertEqual(nav.sentinel,'SENTINEL_GENERATION_MISMATCH'); self.assertEqual(nav.command,'\\other'); self.assertEqual(nav.cwd,start)
    def test_overlap_and_reentrant(self):
        with tempfile.TemporaryDirectory() as tmp:
            start,target,_=self.fixture(Path(tmp)); gate=Gate('selected'); nav=sn.Navigator(start,checkpoint=gate.checkpoint); nav.edit('\\child')
            self.assertTrue(self.at_gate(nav,gate,lambda: self.assertFalse(nav.commit()))); self.assertEqual(nav.cwd,target)
            nav.checkpoint=None; nav.edit('/'); seen=[]
            def hook(stage):
                if stage=='selected': seen.append(nav.commit())
            nav.checkpoint=hook; self.assertTrue(nav.commit()); self.assertEqual(seen,[False])
    def test_deadline(self):
        with tempfile.TemporaryDirectory() as tmp:
            start,target,_=self.fixture(Path(tmp)); nav=sn.Navigator(start,timeout=1); nav.edit('\\child'); clock=[0.0]
            def hook(stage):
                if stage=='target_acquired': clock[0]=2.0
            nav.checkpoint=hook
            with patch.object(sn.time,'monotonic',side_effect=lambda:clock[0]): self.assertFalse(nav.commit())
            self.assertEqual(nav.sentinel,'SENTINEL_TIMEOUT'); self.assertEqual(nav.cwd,start)
    def test_explicit_refresh_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            start,target,_=self.fixture(Path(tmp)); nav=sn.Navigator(start); nav.edit('\\child'); target.rename(start/'old'); target.mkdir()
            self.assertFalse(nav.commit()); self.assertFalse(nav.commit()); nav.refresh(); self.assertTrue(nav.commit()); self.assertEqual(nav.cwd,target)
    def test_descriptor_cleanup(self):
        with tempfile.TemporaryDirectory() as tmp:
            start,target,_=self.fixture(Path(tmp)); nav=sn.Navigator(start); before=set(os.listdir('/proc/self/fd'))
            for i in range(100):
                nav.edit('\\child'); self.assertTrue(nav.commit()); nav.edit('/'); self.assertTrue(nav.commit())
                nav.edit('\\child')
                def hook(stage):
                    if stage=='target_acquired': raise RuntimeError('injected checkpoint fault')
                nav.checkpoint=hook; self.assertFalse(nav.commit()); nav.checkpoint=None; nav.refresh()
            self.assertEqual(set(os.listdir('/proc/self/fd')),before)
    def test_unsupported_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            start,target,_=self.fixture(Path(tmp)); nav=sn.Navigator(start); nav.edit('\\child')
            with patch.object(sn,'HAS_DESCRIPTOR_SUPPORT',False): self.assertFalse(nav.commit())
            self.assertEqual(nav.sentinel,'SENTINEL_UNSUPPORTED'); self.assertEqual(nav.cwd,start)
    def test_refresh_does_not_rebind_replaced_current(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); start,target,_=self.fixture(root); nav=sn.Navigator(start); start.rename(root/'old'); start.mkdir(); (start/'child').mkdir(); nav.refresh(); nav.edit('\\child'); self.assertFalse(nav.commit()); self.assertTrue(nav.needs_refresh)

    def test_exit_path_replacement(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); start,target,_=self.fixture(root); nav=sn.Navigator(start); nav.edit('\\child'); self.assertTrue(nav.commit()); self.assertEqual(nav.export_path(),target)
            target.rename(root/'old'); target.mkdir()
            with self.assertRaises(sn.InterlockError): nav.export_path()
    def test_exit_path_disappeared(self):
        with tempfile.TemporaryDirectory() as tmp:
            start,target,_=self.fixture(Path(tmp)); nav=sn.Navigator(start); nav.edit('\\child'); self.assertTrue(nav.commit()); target.rmdir()
            with self.assertRaises(FileNotFoundError): nav.export_path()
    def test_cleanup_failure_after_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            start,target,_=self.fixture(Path(tmp)); nav=sn.Navigator(start); nav.edit('\\child'); close=os.close
            def injected(fd):
                close(fd)
                if nav.sentinel=='SENTINEL_COMMITTED': raise OSError('injected close error after close')
            with patch.object(sn.os,'close',side_effect=injected): self.assertTrue(nav.commit())
            self.assertEqual(nav.cwd,target); self.assertEqual(nav.sentinel,'SENTINEL_CLEANUP_FAILED'); self.assertTrue(nav.needs_refresh)
    def test_ancestor_substitution(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); parent=root/'upper'; parent.mkdir(); start=parent/'current'; start.mkdir(); gate=Gate('base_acquired'); nav=sn.Navigator(start,checkpoint=gate.checkpoint); nav.edit('/')
            def mutate(): parent.rename(root/'old'); parent.mkdir(); (parent/'current').mkdir()
            self.assertFalse(self.at_gate(nav,gate,mutate)); self.assertEqual(nav.cwd,start)

if __name__=='__main__': unittest.main(verbosity=2)
