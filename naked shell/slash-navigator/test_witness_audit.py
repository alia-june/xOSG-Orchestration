"""Challenge independent oracle using hand-assembled protocol witnesses."""
import unittest,json,hashlib
from witness_audit import inspect_rows

class AuditorTests(unittest.TestCase):
    def setUp(self):
        self.rows=[]; self.prev='GENESIS'; self.old={'path':'/old','identity':[1,2]}; self.new={'path':'/new','identity':[1,3]}
        self.head=self.add('GENESIS','GENESIS',{'state':self.old})
        self.tx='tx-2'; self.stamp=[1,3,5]; self.add('INTENT',self.tx,{'predecessor':self.head,'intent':{'generation':7,'expected':self.stamp}})
        self.candidate=json.dumps({'state':self.new,'generation':7,'stamp':self.stamp,'listing':{'base_stamp':self.stamp,'base_identity':[1,3]}})
        self.seal=hashlib.sha256(self.candidate.encode()).hexdigest(); self.add('VALIDATED',self.tx,{'candidate':self.candidate,'digest':self.seal})
        self.ack=self.add('SYNC',self.tx,{'digest':self.seal,'predecessor':self.head})
    def add(self,kind,tx,data):
        b=json.dumps({'kind':kind,'tx':tx,'prev':self.prev,'data':data}); h=hashlib.sha256(b.encode()).hexdigest(); self.rows.append((len(self.rows)+1,b,h)); self.prev=h; return h
    def commit(self,**changes): return self.add('COMMIT',self.tx,{'digest':self.seal,'predecessor':self.head,'ack':self.ack,**changes})
    def test_pending_not_authoritative(self): self.assertEqual(inspect_rows(self.rows)['state'],self.old)
    def test_valid_commit(self): self.commit(); self.assertEqual(inspect_rows(self.rows)['state'],self.new)
    def test_wrong_ack(self): self.commit(ack=self.head); self.assertRaises(ValueError,inspect_rows,self.rows)
    def test_duplicate_commit(self): self.commit(); self.commit(); self.assertRaises(ValueError,inspect_rows,self.rows)
    def test_missing_record(self): self.commit(); del self.rows[2]; self.assertRaises(ValueError,inspect_rows,self.rows)
    def test_corrupt_body(self): self.rows[1]=(2,'{}',self.rows[1][2]); self.assertRaises(ValueError,inspect_rows,self.rows)
    def test_abort(self): self.add('ABORT',self.tx,{'reason':'test'}); r=inspect_rows(self.rows); self.assertFalse(r['pending']); self.assertEqual(r['state'],self.old)

if __name__=='__main__': unittest.main(verbosity=2)
