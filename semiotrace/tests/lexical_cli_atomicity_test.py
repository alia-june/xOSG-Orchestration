"""The integrated CLI writes only complete, validated CandidateResults."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
ENGINE=ROOT/'engine'/'minimal_interpreter.py'
CASES=ROOT/'integration-fixtures'

def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

valid_case=CASES/'lexint-002-collision'
invalid_case=CASES/'lexint-008-source-span-mismatch'
base_command=[
    sys.executable,'-B',str(ENGINE),str(valid_case/'fixture.json'),
    '--lexical-evidence',str(valid_case/'envelope.json'),
]

stdout_run=subprocess.run(base_command,cwd=ROOT,capture_output=True,text=True,encoding='utf-8')
assert stdout_run.returncode==0,stdout_run.stderr
stdout_result=json.loads(stdout_run.stdout)
assert stdout_result['interpretation']['lexical_evidence'][0]['status']=='COLLISION'

with tempfile.TemporaryDirectory() as directory:
    temporary=Path(directory)
    output=temporary/'candidate.json'
    file_run=subprocess.run(
        [*base_command,'-o',str(output)],cwd=ROOT,
        capture_output=True,text=True,encoding='utf-8')
    assert file_run.returncode==0,file_run.stderr
    assert load(output)==stdout_result

    sentinel='preserve existing destination'
    output.write_text(sentinel,encoding='utf-8')
    rejected=subprocess.run([
        sys.executable,'-B',str(ENGINE),str(invalid_case/'fixture.json'),
        '--lexical-evidence',str(invalid_case/'envelope.json'),'-o',str(output),
    ],cwd=ROOT,capture_output=True,text=True,encoding='utf-8')
    assert rejected.returncode==2
    error=json.loads(rejected.stderr)
    assert error['status']=='REJECTED'
    assert error['error_code']=='target_span_text_mismatch'
    assert output.read_text(encoding='utf-8')==sentinel

    # A valid first envelope followed by an invalid second envelope must not
    # leave a partial output. Align only the adversarial request identity with
    # the chosen fixture; the bad source text remains bad.
    later_invalid=load(invalid_case/'envelope.json')
    later_invalid['request']['fixture_id']='LEXINT-002'
    later_invalid_path=temporary/'later-invalid.json'
    later_invalid_path.write_text(json.dumps(later_invalid),encoding='utf-8')
    chained=subprocess.run([
        *base_command,'--lexical-evidence',str(later_invalid_path),'-o',str(output),
    ],cwd=ROOT,capture_output=True,text=True,encoding='utf-8')
    assert chained.returncode==2
    chained_error=json.loads(chained.stderr)
    assert chained_error['error_code']=='target_span_text_mismatch'
    assert output.read_text(encoding='utf-8')==sentinel

print('lexical CLI stdout/file equivalence and atomic rejection: PASS')
