import unittest, threading
from race_gate import Gate, GateError
class GateTests(unittest.TestCase):
    def test_rendezvous(self):
        g=Gate('selected'); finished=threading.Event()
        def worker(): g.checkpoint('selected'); finished.set()
        t=threading.Thread(target=worker); t.start()
        try: g.wait(); self.assertFalse(finished.is_set())
        finally: g.release(); t.join(4)
        self.assertTrue(finished.is_set()); self.assertFalse(t.is_alive()); self.assertEqual(g.state,'COMPLETED')
    def test_arrival_timeout(self):
        g=Gate('x',.02)
        with self.assertRaisesRegex(GateError,'arrival'): g.wait()
        with self.assertRaises(GateError): g.checkpoint('x')
    def test_release_timeout(self):
        g=Gate('x',.02)
        with self.assertRaisesRegex(GateError,'release'): g.checkpoint('x')
        with self.assertRaises(GateError): g.release()
    def test_duplicate(self):
        g=Gate('x'); t=threading.Thread(target=lambda:g.checkpoint('x')); t.start()
        try:
            g.wait()
            with self.assertRaisesRegex(GateError,'duplicate'): g.checkpoint('x')
        finally: g.release(); t.join(4)
        self.assertFalse(t.is_alive())
        with self.assertRaises(GateError): g.release()
    def test_unrelated(self):
        g=Gate('x'); g.checkpoint('y'); self.assertFalse(g.seen)
    def test_early_release(self):
        g=Gate('x')
        with self.assertRaisesRegex(GateError,'acknowledgment'): g.release()
        self.assertEqual(g.state,'WAITING')
    def test_bad_timeout(self):
        for t in (0,-1,61,float('nan')):
            with self.assertRaises(ValueError): Gate('x',t)
if __name__=='__main__': unittest.main(verbosity=2)
