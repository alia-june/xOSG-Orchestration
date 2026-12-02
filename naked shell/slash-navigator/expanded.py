"""Mandatory R4 adversarial checks. Disposable Linux fixtures only."""
import os, random, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import slash_navigator as sn
APP=Path(sn.__file__).resolve()

class Expanded(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(prefix='slash-r4-'); self.addCleanup(t.cleanup); self.root=Path(t.name).resolve()
        self.start=self.root/'current'; self.start.mkdir()
        for n in ['alpha','alphabet','ALPHA','beta','Straße','STRASSE','界面','space name','literal\\name']:
            (self.start/n).mkdir()
        self.nav=sn.Navigator(self.start)

    def test_A004_pty_identity(self):
        import errno,fcntl,pty,select,struct,termios,time
        def terminal_exit(start):
            m,s=pty.openpty(); fcntl.ioctl(s,termios.TIOCSWINSZ,struct.pack('HHHH',24,100,0,0))
            try: p=subprocess.Popen([sys.executable,'-B',str(APP),str(start)],stdin=s,stdout=s,stderr=s,start_new_session=True)
            finally: os.close(s)
            data=bytearray(); sent=False
            try:
                deadline=time.monotonic()+6
                while time.monotonic()<deadline:
                    if not sent and b'Tab complete' in data: os.write(m,b'\x1b'); sent=True
                    if not select.select([m],[],[],.1)[0]: continue
                    try: chunk=os.read(m,65536)
                    except OSError as e:
                        if e.errno==errno.EIO: break
                        raise
                    if not chunk: break
                    data.extend(chunk)
                self.assertEqual(p.wait(timeout=2),0); self.assertTrue(sent)
                return bytes(data).splitlines()[-1]
            finally:
                if p.poll() is None: p.kill(); p.wait(timeout=2)
                os.close(m)
        a=self.root/'line\nbreak'; b=self.root/r'line\nbreak'; a.mkdir(); b.mkdir()
        self.assertNotEqual(terminal_exit(a),terminal_exit(b),'A-004: distinct paths share exit text')

    def dead_cwd(self,args):
        dead=self.root/'deleted'; dead.mkdir()
        code='import os,runpy,sys; os.chdir(sys.argv[1]); os.rmdir(sys.argv[1]); sys.argv=sys.argv[2:]; runpy.run_path(sys.argv[0],run_name="__main__")'
        return subprocess.run([sys.executable,'-B','-c',code,str(dead),str(APP),*args],capture_output=True,timeout=5,env={**os.environ,'TERM':'dumb'})

    def test_A005_explicit_start(self):
        p=self.dead_cwd([str(self.root)])
        self.assertNotIn(b'Traceback (most recent call last)',p.stderr); self.assertIn(p.returncode,(0,1))

    def test_deleted_cwd_version(self):
        p=self.dead_cwd(['--version']); self.assertEqual(p.returncode,0,p.stderr); self.assertEqual(p.stdout.strip(),sn.VERSION.encode())

    def test_deleted_cwd_implicit(self):
        p=self.dead_cwd([]); self.assertEqual(p.returncode,2,p.stderr); self.assertNotIn(b'Traceback',p.stderr)

    def test_display_injective_bytes(self):
        names={os.fsdecode(bytes([i])) for i in range(1,256) if i!=47} - {'.'}
        names.update(repr(n)[1:-1] for n in tuple(names) if not n.isprintable())
        seen={}
        for name in sorted(names):
            encoded=sn.visible(name)
            self.assertTrue(all(c.isprintable() for c in encoded))
            self.assertNotIn(encoded,seen,(repr(name),repr(seen.get(encoded)),encoded)); seen[encoded]=name

    def test_unknown_argument_control(self):
        p=subprocess.run([sys.executable,'-B',str(APP),'--bad\x1b]0;R4_SENTINEL\x07'],capture_output=True,timeout=5)
        self.assertEqual(p.returncode,2); self.assertNotIn(b'\x1b]0;R4_SENTINEL\x07',p.stderr)

    def test_cache_refresh_add_remove(self):
        self.nav.edit('\\alpha'); (self.start/'alpha').rmdir(); (self.start/'alpha-new').mkdir()
        self.assertIn('alpha',self.nav.matches()); self.nav.refresh(); self.assertNotIn('alpha',self.nav.matches()); self.assertIn('alpha-new',self.nav.matches())

    def test_literal_backslash_completion(self):
        self.nav.edit('\\lit'); self.nav.complete(); self.assertTrue(self.nav.commit()); self.assertEqual(self.nav.cwd,self.start/'literal\\name')

    def test_ancestor_saturation_large_prefix(self):
        self.nav.edit('/'*10000); self.assertEqual(self.nav.parse()[2],Path('/')); self.assertEqual(self.nav.cwd,self.start)

    def test_viewport_exhaustive(self):
        for n in range(1,80):
            seq=tuple(range(n))
            for cap in range(25):
                for i in range(n):
                    off,shown=sn.window_slice(seq,i,cap)
                    self.assertEqual(shown,seq[off:off+cap]); self.assertLessEqual(len(shown),cap)
                    if cap: self.assertIn(i,shown)
        print('VIEWPORT: 79000 cases',flush=True)

    def test_enumeration_partial_failure(self):
        class Broken:
            def __enter__(self): return self
            def __exit__(self,*args): return False
            def __iter__(self): raise OSError('iteration failed')
        with patch.object(sn.os,'scandir',return_value=Broken()):
            result=sn.scan(self.start); self.assertTrue(result.error); self.assertFalse(result.names)

    def test_independent_action_model(self):
        # Frozen topology, separate state; never derive expected transition from nav state.
        (self.root/'peer').mkdir()
        topology={self.root:('current','peer'),self.start:tuple(p.name for p in self.start.iterdir()),self.root/'peer':()}
        topology.update({self.start/n:() for n in topology[self.start]})
        first=int(os.environ.get('HAMMER_SEED_START','0')); total=0
        for seed in range(first,first+20):
            rng=random.Random(seed ^ 0x1a4); nav=sn.Navigator(self.start); cwd=self.start; cmd=''; idx=0; cycle=(); ci=0; cp=''
            def parse():
                if cmd.startswith('/'):
                    n=len(cmd)-len(cmd.lstrip('/')); base=cwd
                    for _ in range(n): base=base.parent
                    return '/',cmd[:n],base,cmd[n:]
                if cmd.startswith('\\'): return '\\','\\',cwd,cmd[1:]
                return '','',cwd,''
            def matches():
                mode,_,base,q=parse()
                if not mode: return ()
                return tuple(sorted((x for x in topology[base] if x.casefold().startswith(q.casefold())),key=lambda x:(x!=q,x.casefold()!=q.casefold(),x.casefold(),x)))
            for step in range(1000):
                op=rng.randrange(6)
                if op==0:
                    cmd=rng.choice(['','/','/cur','/pe','\\','\\a','\\AL','\\str','\\lit','\\z']); idx=0; cycle=()
                    if parse()[2] not in topology: cmd=''
                    nav.edit(cmd)
                elif op==1:
                    delta=rng.choice([-3,-1,1,3]); names=matches(); nav.move(delta)
                    if names: idx=(idx+delta)%len(names); cycle=()
                elif op==2:
                    direction=rng.choice([-1,1]); mode,prefix,_,_=parse(); nav.complete(direction)
                    if mode:
                        if cycle: ci=(ci+direction)%len(cycle)
                        else:
                            cycle=matches(); cp=prefix
                            if cycle: ci=idx if direction>0 else (idx-1)%len(cycle)
                        if cycle: cmd=cp+cycle[ci]; idx=0
                elif op==3:
                    mode,_,base,q=parse(); names=matches(); target=base if mode=='/' and not q else base/names[idx] if names else None
                    self.assertEqual(nav.commit(),target is not None)
                    if target is not None: cwd=target; cmd=''; idx=0; cycle=()
                elif op==4:
                    nav.refresh(); idx=0; cycle=()
                else:
                    cmd=cmd[:-1]; nav.edit(cmd); idx=0; cycle=()
                self.assertEqual((nav.cwd,nav.command,nav.index,nav.matches()),(cwd,cmd,idx,matches()),(seed,step))
                total+=1
        print(f'INDEPENDENT_MODEL: {total} operations; seeds {first}-{first+19}',flush=True)
