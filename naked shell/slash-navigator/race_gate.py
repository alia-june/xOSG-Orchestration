"""Test-only bounded rendezvous; no sleeps or probabilistic scheduling."""
import queue
import threading

class GateError(RuntimeError): pass

class Gate:
    def __init__(self, stage, timeout=3):
        if not 0 < timeout <= 60: raise ValueError('invalid checkpoint timeout')
        self.stage = stage
        self.timeout = timeout
        self.arrived = queue.Queue(maxsize=1)
        self.released = threading.Event()
        self.lock = threading.Lock()
        self.state = 'WAITING'
        self.seen = False
    def checkpoint(self, stage):
        if stage != self.stage: return
        with self.lock:
            if self.state != 'WAITING': raise GateError('duplicate or invalid checkpoint')
            self.state = 'ARRIVED'; self.seen = True
            self.arrived.put_nowait(stage)
        if not self.released.wait(self.timeout):
            with self.lock: self.state = 'EXPIRED'
            raise GateError('release deadline')
        with self.lock:
            if self.state != 'RELEASED': raise GateError('invalid release state')
            self.state = 'COMPLETED'
    def wait(self):
        try: stage = self.arrived.get(timeout=self.timeout)
        except queue.Empty:
            with self.lock: self.state = 'EXPIRED'
            raise GateError('arrival deadline') from None
        with self.lock:
            if stage != self.stage or self.state != 'ARRIVED': raise GateError('wrong checkpoint or expired arrival')
            self.state = 'ACKNOWLEDGED'
    def release(self):
        with self.lock:
            if self.state != 'ACKNOWLEDGED': raise GateError('release without acknowledgment')
            self.state = 'RELEASED'; self.released.set()
