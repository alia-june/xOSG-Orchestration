"""Retain synthetic crash witness rows before and after restart. No live paths."""
import json,os,sqlite3,subprocess,sys,tempfile
from pathlib import Path
from witness_audit import inspect_rows
from slash_navigator import Navigator

STAGES=('before_intent','during_construct','after_validation','sync_inflight','before_lockin','after_lockin')

def read_rows(path):
    db=sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True)
    try: return db.execute('SELECT seq,body,hash FROM events ORDER BY seq').fetchall()
    finally: db.close()

def main(out):
    out.mkdir(exist_ok=False)
    records=[]
    for stage in STAGES:
        with tempfile.TemporaryDirectory(prefix='slash-r6-witness-') as tmp:
            root=Path(tmp); start=root/'start'; start.mkdir(); child=start/'child'; child.mkdir(); db=root/'journal.db'
            code='''import os,sys\nfrom pathlib import Path\nfrom slash_navigator import Navigator\ndef hook(stage,j):\n    if stage==sys.argv[3]: os._exit(73)\nn=Navigator(Path(sys.argv[1]),journal_path=Path(sys.argv[2]),transaction_hook=hook)\nn.edit(chr(92)+'child'); n.commit(); os._exit(74)'''
            p=subprocess.run([sys.executable,'-B','-c',code,str(start),str(db),stage],capture_output=True,timeout=10)
            assert p.returncode==73,(stage,p.returncode,p.stderr)
            before=read_rows(db); a=inspect_rows(before)
            n=Navigator(start,journal_path=db)
            try:
                after=n.journal.rows(); b=inspect_rows(after)
                expected=child if stage=='after_lockin' else start
                assert n.cwd==expected and a['state']['path']==str(expected) and b['state']==a['state'] and b['head']==a['head'] and not b['pending']
                entry={'stage':stage,'exit_code':p.returncode,'expected_path':str(expected),'before':{'audit':a,'rows':before},'after':{'audit':b,'rows':after},'stdout_hex':p.stdout.hex(),'stderr_hex':p.stderr.hex(),'pass':True}
                (out/(stage+'.json')).write_text(json.dumps(entry,indent=2)+'\n'); records.append({'stage':stage,'pass':True,'before_pending':a['pending'],'before_commits':a['commits'],'after_commits':b['commits']})
            finally: n.journal.close()
    (out/'summary.json').write_text(json.dumps(records,indent=2)+'\n')
    print(f'{len(records)}/{len(STAGES)} retained witness captures passed')
if __name__=='__main__': main(Path(sys.argv[1]))
