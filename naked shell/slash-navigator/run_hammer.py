#!/usr/bin/env python3
"""Linux-only supervisor for trusted tests. Not an OS sandbox."""
import argparse,ctypes,hashlib,json,os,platform,resource,shutil,signal,subprocess,sys,tempfile,time
from pathlib import Path
SOURCE=Path(__file__).resolve().parent
INPUTS=('slash_navigator.py','test_navigator.py','hammer.py','expanded.py','worker.py','inventory.json','race_baseline.py','race_tests.py','race_gate.py','transaction_tests.py','witness_audit.py')
LIMIT=8*1024*1024

def hashes(root):
    return {n:hashlib.sha256((root/n).read_bytes()).hexdigest() for n in INPUTS}

def subreaper():
    if not sys.platform.startswith('linux'): raise RuntimeError('Linux required')
    libc=ctypes.CDLL(None,use_errno=True)
    if libc.prctl(36,1,0,0,0): raise OSError(ctypes.get_errno(),'subreaper unavailable')

def descendants():
    parents={}
    for p in Path('/proc').iterdir():
        if p.name.isdigit():
            try: parents[int(p.name)]=int((p/'stat').read_text().rsplit(')',1)[1].split()[1])
            except (OSError,ValueError,IndexError): pass
    seen={os.getpid()}
    while True:
        new={pid for pid,ppid in parents.items() if ppid in seen}-seen
        if not new: return seen-{os.getpid()}
        seen.update(new)

def cleanup(proc):
    deadline=time.monotonic()+3; observed=set()
    while True:
        children=descendants(); observed.update(children)
        for pid in children:
            try: os.kill(pid,signal.SIGKILL)
            except ProcessLookupError: pass
        proc.poll()
        no_children=False
        if proc.returncode is not None:
            while True:
                try:
                    pid,_=os.waitpid(-1,os.WNOHANG)
                    if not pid: break
                except ChildProcessError:
                    no_children=True; break
        if no_children and not descendants(): return sorted(observed),True
        if time.monotonic()>=deadline: return sorted(observed),False
        time.sleep(.025)

def limits():
    resource.setrlimit(resource.RLIMIT_FSIZE,(LIMIT,LIMIT)); resource.setrlimit(resource.RLIMIT_CORE,(0,0))

def supervise(argv,cwd,env,log,timeout):
    started=time.monotonic(); cause='exit'
    with log.open('xb') as out:
        proc=subprocess.Popen(argv,cwd=cwd,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT,start_new_session=True,preexec_fn=limits)
        try:
            while proc.poll() is None:
                if log.stat().st_size>=LIMIT: cause='output_limit'; break
                if time.monotonic()-started>=timeout: cause='timeout'; break
                time.sleep(.025)
        except (KeyboardInterrupt,SystemExit): cause='interrupted'
        finally: observed,clean=cleanup(proc)
        if log.stat().st_size>=LIMIT: cause='output_limit'
        if cause=='exit' and observed: cause='descendant_leak'
        if not clean: cause='cleanup_failed'
    return dict(cause=cause,returncode=proc.returncode,cleanup_complete=clean,descendants=observed,elapsed_s=round(time.monotonic()-started,3),log_bytes=log.stat().st_size)

def validate(r,inventory):
    return r['count']==len(inventory) and sorted(r['passed'])==sorted(inventory) and not any(r[k] for k in ('skipped','errors','failures'))

def environment(root,seed):
    return dict(PATH=os.defpath,HOME=str(root/'home'),TMPDIR=str(root/'tmp'),TMP=str(root/'tmp'),TEMP=str(root/'tmp'),LC_ALL='C.UTF-8',TERM='xterm-256color',PYTHONHASHSEED=str(seed),PYTHONDONTWRITEBYTECODE='1',PYTHONNOUSERSITE='1',HAMMER_SEED_START=str(seed))

def run_pass(evidence,seed,timeout,expected):
    evidence.mkdir(); r=dict(seed_start=seed,seed_end=seed+19,input_sha256=expected)
    with tempfile.TemporaryDirectory(prefix='slash-supervised-') as name:
        root=Path(name); root.chmod(0o755)
        for d in ('work','tmp','home'): (root/d).mkdir(mode=0o755)
        for f in INPUTS: shutil.copyfile(SOURCE/f,root/'work'/f)
        if hashes(root/'work')!=expected: raise RuntimeError('staging hash mismatch')
        report=root/'results.json'
        r.update(supervise([sys.executable,'-B','-s','worker.py',str(report)],root/'work',environment(root,seed),evidence/'suite.log',timeout))
        try: r['staged_integrity']=hashes(root/'work')==expected and {p.name for p in (root/'work').iterdir()}==set(INPUTS)
        except OSError: r['staged_integrity']=False
        r['source_integrity']=hashes(SOURCE)==expected
        r['temp_residue']=sorted(p.name for p in (root/'tmp').iterdir()); r['home_residue']=sorted(p.name for p in (root/'home').iterdir())
        r['test_inventory_valid']=False
        if report.is_file() and not report.is_symlink() and report.stat().st_size<=LIMIT:
            try:
                r['test_results']=json.loads(report.read_text()); r['test_inventory_valid']=validate(r['test_results'],json.loads((SOURCE/'inventory.json').read_text()))
            except (ValueError,KeyError,TypeError): pass
        r['pass']=r['cause']=='exit' and r['returncode']==0 and r['cleanup_complete'] and r['staged_integrity'] and r['source_integrity'] and r['test_inventory_valid'] and not r['temp_residue'] and not r['home_residue']
    (evidence/'result.json').write_text(json.dumps(r,indent=2)+'\n'); return r

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--repeat',type=int,default=3,choices=range(1,11)); p.add_argument('--timeout',type=float,default=120); p.add_argument('--seed-start',type=int,default=100); p.add_argument('--output',type=Path,required=True); a=p.parse_args()
    if not 0<a.timeout<=3600 or not 0<=a.seed_start<=2**32-201: p.error('invalid timeout or seed')
    subreaper(); signal.signal(signal.SIGTERM,lambda *_: (_ for _ in ()).throw(SystemExit(143)))
    output=a.output.resolve(); output.mkdir(parents=True,exist_ok=False); expected=hashes(SOURCE); results=[]
    for i in range(a.repeat):
        r=run_pass(output/f'pass-{i+1:02d}',a.seed_start+i*20,a.timeout,expected); results.append(r)
        print(f"Pass {i+1}: {r['pass']} | {r['cause']} | {r['elapsed_s']}s | seeds {r['seed_start']}-{r['seed_end']}",flush=True)
        if not r['pass']: break
    summary=dict(platform=platform.platform(),python=sys.version,requested=a.repeat,passed=sum(r['pass'] for r in results),results=results)
    (output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n'); return 0 if summary['passed']==a.repeat else 1
if __name__=='__main__': raise SystemExit(main())
