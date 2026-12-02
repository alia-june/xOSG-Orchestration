"""R6 mandatory fault injection. External mutations confined to temp fixtures."""
import os, subprocess, sys, tempfile, threading, unittest
from pathlib import Path
from unittest.mock import patch
import slash_navigator as sn
from witness_audit import inspect_rows, inspect_file

class TransactionTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(prefix='slash-r6-'); self.addCleanup(t.cleanup)
        self.root=Path(t.name).resolve(); self.start=self.root/'start'; self.start.mkdir()
        self.child=self.start/'child'; self.child.mkdir(); self.other=self.start/'other'; self.other.mkdir()
        self.db=self.root/'witness.db'
    def nav(self,hook=None,persist=False):
        n=sn.Navigator(self.start,transaction_hook=hook,journal_path=self.db if persist else None)
        self.addCleanup(n.journal.close); n.edit('\\child'); return n
    def check(self,n,commits=0,pending=False):
        audit=inspect_rows(n.journal.rows()); self.assertEqual(audit['commits'],commits); self.assertEqual(audit['pending'],pending)
        self.assertEqual(audit['state'],n.journal.state); self.assertEqual(audit['head'],n.journal.head)
        self.assertEqual(n.cwd,self.child if commits else self.start)
    def interrupt(self,stage):
        def hook(point,j):
            if point==stage: raise RuntimeError('injected '+stage)
        n=self.nav(hook); self.assertFalse(n.commit()); self.check(n)
        self.assertTrue(n.needs_refresh)
    def test_interrupt_before_intent(self): self.interrupt('before_intent')
    def test_interrupt_during_construction(self): self.interrupt('during_construct')
    def test_interrupt_after_validation(self): self.interrupt('after_validation')
    def test_interrupt_during_synchronization(self): self.interrupt('sync_inflight')
    def test_interrupt_before_lockin(self): self.interrupt('before_lockin')
    def test_interrupt_after_lockin(self):
        def hook(stage,j):
            if stage=='after_lockin': raise RuntimeError('lost completion')
        n=self.nav(hook); self.assertTrue(n.commit()); self.check(n,1); self.assertIn('acknowledgment interrupted',n.status)
    def test_modify_candidate_after_validation(self):
        def hook(stage,j):
            if stage=='after_validation':
                seq,body,h=j.rows()[-1]; ev=sn.json.loads(body); candidate=sn.json.loads(ev['data']['candidate']); candidate['state']['path']=str(self.other)
                ev['data']['candidate']=sn.canonical(candidate); ev['data']['digest']=sn.digest(ev['data']['candidate']); body=sn.canonical(ev)
                # Even recalculating the modified record hash cannot match the sealed proposal.
                j.db.execute('UPDATE events SET body=?,hash=? WHERE seq=?',(body,sn.digest(body),seq))
        n=self.nav(hook); self.assertFalse(n.commit()); self.assertEqual(n.cwd,self.start); self.assertTrue(n.journal.blocked)
    def test_obsolete_ack(self):
        n=self.nav(); self.assertTrue(n.commit()); old_ack=[h for _,b,h in n.journal.rows() if sn.json.loads(b)['kind']=='SYNC'][-1]; n.edit('/')
        original=n.journal._append
        def fake(kind,tx,data):
            result=original(kind,tx,data); return old_ack if kind=='SYNC' else result
        with patch.object(n.journal,'_append',side_effect=fake): self.assertFalse(n.commit())
        self.check(n,1,True); self.assertTrue(n.journal.blocked)
    def test_competing_candidates(self):
        reached=threading.Event(); release=threading.Event(); results=[]
        def hook(stage,j):
            if stage=='after_validation':
                reached.set()
                if not release.wait(3): raise RuntimeError('missing release')
        n=self.nav(hook); thread=threading.Thread(target=lambda:results.append(n.commit()),daemon=True); thread.start()
        try:
            self.assertTrue(reached.wait(2)); self.assertFalse(n.commit())
            with self.assertRaises(sn.JournalError): n.journal.transact({},lambda:{},lambda _:None,predecessor=n.journal.head)
            self.assertEqual(n.cwd,self.start)
        finally: release.set(); thread.join(4)
        self.assertEqual(results,[True]); self.check(n,1)
    def test_corrupt_witness(self):
        def hook(stage,j):
            if stage=='before_lockin': j.db.execute("UPDATE events SET body='{}' WHERE seq=?",(j.seq-1,))
        n=self.nav(hook,True); self.assertFalse(n.commit()); self.assertEqual(n.cwd,self.start); self.assertTrue(n.journal.blocked)
        n.journal.close()
        with self.assertRaises(ValueError): inspect_file(self.db)
        with self.assertRaises(sn.JournalError): sn.Navigator(self.start,journal_path=self.db)
    def test_lost_sync_ack(self): self.interrupt('after_sync')
    def test_duplicate_commit(self):
        n=self.nav(); predecessor=n.journal.head; self.assertTrue(n.commit()); rows=n.journal.rows()
        with self.assertRaises(sn.JournalError): n.journal.transact({},lambda:{},lambda _:None,predecessor=predecessor)
        self.assertEqual(n.journal.rows(),rows); self.check(n,1)
    def test_discard_failure(self):
        def hook(stage,j):
            if stage in ('after_validation','before_discard'): raise RuntimeError('injected '+stage)
        n=self.nav(hook,True); self.assertFalse(n.commit()); self.check(n,0,True); self.assertTrue(n.journal.blocked); n.refresh(); self.assertFalse(n.commit()); n.journal.close()
        restored=self.nav(persist=True); self.check(restored); self.assertTrue(restored.commit()); self.check(restored,1)
    def test_restart_incomplete_history(self):
        self.crash_case('after_sync',False)
    def crash_case(self,stage,committed):
        # Independent process exits abruptly, bypassing destructors and finally blocks.
        code='''import os,sys\nfrom pathlib import Path\nfrom slash_navigator import Navigator\ndef hook(stage,j):\n    if stage==sys.argv[3]: os._exit(73)\nn=Navigator(Path(sys.argv[1]),journal_path=Path(sys.argv[2]),transaction_hook=hook)\nn.edit('\\\\child'); n.commit(); os._exit(74)'''
        p=subprocess.run([sys.executable,'-B','-c',code,str(self.start),str(self.db),stage],capture_output=True,timeout=10)
        self.assertEqual(p.returncode,73,p.stderr)
        before=inspect_file(self.db); self.assertEqual(before['commits'],int(committed))
        self.assertEqual(before['state']['path'],str(self.child if committed else self.start))
        n=self.nav(persist=True); self.check(n,int(committed)); self.assertEqual(n.journal.head,before['head']); n.journal.close()
    def test_abrupt_crash_matrix(self):
        for i,stage in enumerate(('before_intent','during_construct','after_validation','sync_inflight','before_lockin','after_lockin')):
            with self.subTest(stage=stage):
                self.db=self.root/f'crash-{i}.db'; self.crash_case(stage,stage=='after_lockin')
        print('R6_CRASH_MATRIX: 6 abrupt process exits',flush=True)
    def test_external_change_at_lockin(self):
        def hook(stage,j):
            if stage=='before_lockin': self.child.rename(self.start/'old'); self.child.mkdir()
        n=self.nav(hook); self.assertFalse(n.commit()); self.check(n)
    def test_persistent_single_owner(self):
        n=self.nav(persist=True)
        with self.assertRaises(OSError): sn.Navigator(self.start,journal_path=self.db)
        self.assertTrue(n.commit()); self.check(n,1)
    def test_successful_history_and_reopen(self):
        n=self.nav(persist=True); self.assertTrue(n.commit()); n.edit('/'); self.assertTrue(n.commit()); self.assertEqual(n.cwd,self.start)
        audit=inspect_rows(n.journal.rows()); self.assertEqual(audit['commits'],2); self.assertEqual(audit['state']['path'],str(self.start)); n.journal.close()
        n=self.nav(persist=True); self.assertEqual(n.journal.head,audit['head']); self.assertEqual(n.cwd,self.start)
    def test_default_mode_does_not_write(self):
        before=set(self.root.rglob('*')); n=self.nav(); self.assertTrue(n.commit()); self.check(n,1); self.assertEqual(set(self.root.rglob('*')),before)

if __name__=='__main__': unittest.main(verbosity=2)
