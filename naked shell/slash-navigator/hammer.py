#!/usr/bin/env python3
"""Bounded, deterministic stress harness; fixtures use temporary directories."""
import hashlib, os, random, stat, subprocess, sys, tempfile, time, unittest
from pathlib import Path
from unittest.mock import patch
import slash_navigator as sn

class Hammer(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(prefix='slash-hammer-')
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.start = self.root / 'work' / 'current'
        self.start.mkdir(parents=True)
        for n in ['alpha','alphabet','ALPHA','beta','Space Name','Straße','STRASSE','界面','e\u0301','x'*240]:
            (self.start/n).mkdir(exist_ok=True)
        (self.start/'payload.txt').write_bytes(b'unchanged\x00\xff')
        (self.root/'work'/'peer').mkdir()
        self.nav = sn.Navigator(self.start)

    def snapshot(self):
        records=[]
        for p in self.root.rglob('*'):
            st=p.lstat()
            payload=os.readlink(p) if stat.S_ISLNK(st.st_mode) else hashlib.sha256(p.read_bytes()).hexdigest() if stat.S_ISREG(st.st_mode) else ''
            records.append((str(p.relative_to(self.root)),stat.S_IFMT(st.st_mode),stat.S_IMODE(st.st_mode),st.st_uid,st.st_gid,payload))
        return sorted(records)

    def oracle(self, nav):
        c=nav.command; base=nav.cwd
        if c.startswith('/'):
            n=len(c)-len(c.lstrip('/'))
            for _ in range(n): base=base.parent
            q=c[n:]
        elif c.startswith('\\'): q=c[1:]
        else: return base, (), False
        names=tuple(sorted((p.name for p in base.iterdir() if p.is_dir() and p.name.casefold().startswith(q.casefold())), key=lambda n:(n!=q,n.casefold()!=q.casefold(),n.casefold(),n)))
        return base,names,c.startswith('/') and not q

    def test_random_model(self):
        before=self.snapshot(); original=Path.cwd(); count=0
        first=int(os.environ.get("HAMMER_SEED_START","0"))
        for seed in range(first,first+20):
            rng=random.Random(seed); nav=sn.Navigator(self.start)
            for i in range(5000):
                old=nav.cwd; op=rng.randrange(10)
                if op==0: nav.edit(rng.choice(['/','//','/p','/cur','\\','\\a','\\AL','\\str','\\界','\\no-such','']))
                elif op==1: nav.append(rng.choice('ab/\\Z '))
                elif op==2: nav.edit(nav.command[:-1])
                elif op==3: nav.complete(rng.choice([-1,1]))
                elif op==4: nav.move(rng.randint(-5,5))
                elif op==5:
                    base,names,bare=self.oracle(nav)
                    expected=base if bare else base/names[nav.index] if names else old
                    if expected.is_relative_to(self.root):
                        self.assertEqual(nav.commit(),bool(bare or names)); self.assertEqual(nav.cwd,expected.resolve())
                    else: nav.edit('')
                elif op==6: nav.refresh()
                elif op==7: nav.panes(); nav.ghost()
                elif op==8: nav.edit('')
                else: nav.selected()
                if op!=5: self.assertEqual(nav.cwd,old)
                base,names,_=self.oracle(nav)
                self.assertEqual(nav.matches(),names,(seed,i,nav.command))
                self.assertTrue(0<=nav.index<len(names) if names else nav.index==0)
                self.assertEqual(nav.selected(),names[nav.index] if names else '')
                count+=1
        self.assertEqual(self.snapshot(),before); self.assertEqual(Path.cwd(),original)
        print(f'RANDOM: {count} operations; seeds {first}-{first+19}; fixture unchanged',flush=True)

    def test_fanout(self):
        for n in range(4096): (self.start/f'fan-{n:04d}').mkdir()
        t=time.monotonic(); self.nav.refresh(); self.nav.edit('\\fan-')
        names=self.nav.matches(); self.assertEqual(len(names),4096)
        self.nav.move(-1); self.assertEqual(self.nav.selected(),'fan-4095')
        for cap in range(1,100):
            off,shown=sn.window_slice(names,self.nav.index,cap)
            self.assertEqual(shown[self.nav.index-off],'fan-4095')
        self.nav.complete(); self.assertTrue(self.nav.commit())
        print(f'FANOUT: 4096 directories; 99 viewport sizes; {time.monotonic()-t:.3f}s',flush=True)

    def test_stale_replacement(self):
        for i in range(100):
            p=self.start/f'volatile-{i}'; p.mkdir(); self.nav.refresh(); self.nav.edit('\\'+p.name)
            p.rmdir(); p.write_text('now a file')
            self.assertFalse(self.nav.commit()); self.assertEqual(self.nav.cwd,self.start); p.unlink()
        print('STALE: 100 directory-to-file replacements rejected',flush=True)

    @unittest.skipUnless(os.name=='posix','POSIX fixture')
    def test_links(self):
        (self.start/'loop').symlink_to('loop'); (self.start/'broken').symlink_to('absent'); (self.start/'alias').symlink_to(self.root/'work'/'peer')
        self.nav.refresh(); self.assertNotIn('loop',self.nav.listing(self.start).names); self.assertNotIn('broken',self.nav.listing(self.start).names)
        self.nav.edit('\\alias'); self.assertTrue(self.nav.commit()); self.assertEqual(self.nav.cwd,self.root/'work'/'peer')

    def test_scan_failure(self):
        for error in [PermissionError('denied'),FileNotFoundError('gone'),OSError('I/O fault')]:
            with patch('slash_navigator.os.scandir',side_effect=error):
                self.assertTrue(sn.scan(self.start).error); self.nav.edit('\\beta'); self.assertFalse(self.nav.commit()); self.assertEqual(self.nav.cwd,self.start)

    @unittest.skipUnless(os.name=='posix','POSIX terminal')
    def test_hostile_filename_pty(self):
        import pty,select,errno,fcntl,termios,struct,signal
        bad='evil\x1b]0;HAMMER_MARK\x07\n'; (self.start/bad).mkdir()
        master,slave=pty.openpty(); fcntl.ioctl(slave,termios.TIOCSWINSZ,struct.pack('HHHH',24,80,0,0))
        proc=subprocess.Popen([sys.executable,str(Path(sn.__file__).resolve()),str(self.start)],stdin=slave,stdout=slave,stderr=slave,env={**os.environ,'TERM':'xterm-256color'},start_new_session=True)
        os.close(slave); data=bytearray()
        def drain(seconds):
            end=time.monotonic()+seconds
            while time.monotonic()<end:
                if not select.select([master],[],[],max(0,end-time.monotonic()))[0]: break
                try: chunk=os.read(master,65536)
                except OSError as exc:
                    if exc.errno==errno.EIO: return
                    raise
                if not chunk: return
                data.extend(chunk)
        try:
            for _ in range(10):
                drain(.2)
                if b'Tab complete' in data: break
            self.assertIn(b'Tab complete',data,'terminal did not initialize')
            os.write(master,b'\\evil\t\r'); drain(.4)
            for h,w in [(3,8),(8,12),(50,120),(24,80)]:
                fcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack('HHHH',h,w,0,0)); os.kill(proc.pid,signal.SIGWINCH); drain(.1)
            os.write(master,b'\x1b'); drain(1.5); self.assertEqual(proc.wait(timeout=3),0)
            self.assertIn(b'HAMMER_MARK',data); self.assertNotIn(b'\x1b]0;HAMMER_MARK\x07',data,'raw terminal control sequence emitted by filename')
            self.assertTrue(data.endswith((sn.visible(self.start/bad)+'\r\n').encode()),'final path did not match selected directory')
        finally:
            if proc.poll() is None: proc.kill(); proc.wait(timeout=3)
            os.close(master)

    @unittest.skipUnless(os.name=='posix','POSIX control-character filename')
    def test_hostile_start_error(self):
        bad=self.start/'file\x1b]0;HAMMER_ERROR\x07'
        bad.write_text('not a directory')
        proc=subprocess.run([sys.executable,str(Path(sn.__file__).resolve()),str(bad)],capture_output=True,timeout=5)
        self.assertEqual(proc.returncode,2)
        self.assertIn(b'HAMMER_ERROR',proc.stderr)
        self.assertNotIn(b'\x1b]0;HAMMER_ERROR\x07',proc.stderr)

    @unittest.skipUnless(os.name=='posix','POSIX permissions')
    def test_real_permission_denied(self):
        denied=self.start/'denied'; denied.mkdir()
        self.root.chmod(0o755); denied.chmod(0)
        try:
            if os.geteuid()==0:
                import pwd
                nobody=pwd.getpwnam('nobody')
                args={'user':nobody.pw_uid,'group':nobody.pw_gid,'extra_groups':[]}
            else: args={}
            script="import sys; from pathlib import Path; from slash_navigator import Navigator; n=Navigator(Path(sys.argv[1])); n.edit(chr(92)+'denied'); assert not n.commit(); assert n.cwd==Path(sys.argv[1]); assert n.status; print(n.status)"
            proc=subprocess.run([sys.executable,'-c',script,str(self.start)],cwd=Path(sn.__file__).resolve().parent,capture_output=True,timeout=5,**args)
            self.assertEqual(proc.returncode,0,proc.stderr.decode(errors='replace'))
            print('PERMISSIONS: actual OS access denial rejected',flush=True)
        finally: denied.chmod(0o700)

    def test_casefold_collisions(self):
        for name in ['alpha','ALPHA','Straße','STRASSE']:
            self.nav.edit(chr(92)+name)
            if name in self.nav.listing(self.start).names:
                self.assertEqual(self.nav.selected(),name)
            else:
                self.assertEqual(self.nav.selected().casefold(),name.casefold())
        self.nav.edit(chr(92)+'str')
        names=self.nav.matches()
        observed=[]
        for _ in names:
            self.nav.complete(); observed.append(self.nav.selected())
        self.assertEqual(tuple(observed),names)

    @unittest.skipUnless(os.name=='posix','POSIX byte filenames')
    def test_raw_filename_bytes(self):
        names=[b'raw-\xff',b'raw-\x1b',b'raw-\n',b'raw-\\']
        for n in names: os.mkdir(os.fsencode(self.start)+b'/'+n)
        self.nav.refresh(); self.nav.edit(chr(92)+'raw-')
        matches=self.nav.matches(); self.assertEqual(len(matches),len(names))
        for _ in matches:
            self.nav.complete(); self.assertTrue(sn.visible(self.nav.selected()).isprintable())
        self.assertTrue(self.nav.commit()); self.assertIn(os.fsencode(self.nav.cwd.name),names)

    def test_render_tail(self):
        for width in range(100):
            value='abc界'*1000; tail=sn.tail_clip(value,width)
            self.assertTrue(value.endswith(tail)); self.assertLessEqual(sum(map(sn.cells,tail)),width)

if __name__=='__main__': unittest.main(verbosity=2)
