"""Branch and report-contract tests for the import-safe benchmark module."""
from pathlib import Path
import contextlib
import hashlib
import importlib
import io
import json
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine import benchmark


def completed(command,returncode=0,stdout='',stderr=''):
    return subprocess.CompletedProcess(command,returncode,stdout,stderr)


def make_fixture(directory,name='case-a.json',fixture_id='CASE-A'):
    path=Path(directory)/name
    path.write_text(json.dumps({'fixture_id':fixture_id}),encoding='utf-8')
    return path


def executor_for(kind,*,validator_report=None):
    def execute(command,**kwargs):
        is_engine='-o' in command
        if is_engine:
            if kind=='engine_timeout':
                raise subprocess.TimeoutExpired(command,kwargs['timeout'])
            if kind=='engine_exception':
                raise OSError('synthetic launch failure')
            if kind=='engine_error':
                return completed(command,3,stderr='synthetic engine error')
            if kind!='missing_candidate':
                output=Path(command[command.index('-o')+1])
                fixture=json.loads(Path(command[2]).read_text(encoding='utf-8'))
                output.write_text(json.dumps({'fixture_id':fixture['fixture_id']}),encoding='utf-8')
            return completed(command)
        if kind=='validator_timeout':
            raise subprocess.TimeoutExpired(command,kwargs['timeout'])
        if kind=='validator_exception':
            raise OSError('synthetic validator launch failure')
        if kind=='validator_invalid_json':
            return completed(command,0,stdout='not-json')
        if kind=='validator_empty':
            return completed(command,0)
        if kind=='validator_array':
            return completed(command,0,stdout='[]')
        if kind=='validator_structural':
            payload={'pass':False,'error':'synthetic structural error'}
            return completed(command,2,stderr=json.dumps(payload))
        if kind=='graded_failure':
            payload={
                'fixture_id':'CASE-A','pass':False,
                'missing_required':['message:missing'],
                'missing_required_claims':['message:missing'],
                'missing_required_provenance':[],
                'misclassified_required':[],
                'forbidden_present':[],
                'missing_required_unknowns':[],
                'invariant_failures':[],
            }
            return completed(command,1,stdout=json.dumps(payload))
        payload=validator_report or {
            'document_type':'candidate_result','pass':True,
            'missing_required':[],'missing_required_claims':[],
            'missing_required_provenance':[],'misclassified_required':[],
            'forbidden_present':[],'missing_required_unknowns':[],
            'invariant_failures':[],
        }
        return completed(command,0,stdout=json.dumps(payload))
    return execute


with tempfile.TemporaryDirectory() as td:
    fixture=make_fixture(td)

    passed=benchmark.run_fixture(fixture,executor=executor_for('pass'))
    assert passed['pass'] is True
    assert passed['fixture_id']=='CASE-A' and passed['fixture_file']=='case-a.json'

    graded=benchmark.run_fixture(fixture,executor=executor_for('graded_failure'))
    assert graded['pass'] is False
    assert graded['failure_stage']=='grading'
    assert graded['failure_kind']=='semantic_failure'
    assert graded['missing_required']==['message:missing']

    expected={
        'engine_timeout':('engine','timeout'),
        'engine_exception':('engine','execution_exception'),
        'engine_error':('engine','process_error'),
        'missing_candidate':('engine','missing_candidate'),
        'validator_timeout':('validator','timeout'),
        'validator_exception':('validator','execution_exception'),
        'validator_invalid_json':('validator','invalid_json'),
        'validator_empty':('validator','empty_report'),
        'validator_array':('validator','invalid_report_shape'),
        'validator_structural':('validator','structural_error'),
    }
    for kind,(stage,failure_kind) in expected.items():
        row=benchmark.run_fixture(fixture,executor=executor_for(kind))
        assert row['pass'] is False,(kind,row)
        assert row['failure_stage']==stage,(kind,row)
        assert row['failure_kind']==failure_kind,(kind,row)

    mismatch_report={'fixture_id':'OTHER','pass':True}
    mismatch=benchmark.run_fixture(
        fixture,executor=executor_for('pass',validator_report=mismatch_report))
    assert mismatch['pass'] is False
    assert mismatch['failure_kind']=='fixture_identity_mismatch'

    # Stable fixture ordering and aggregate arithmetic do not depend on input order.
    second=make_fixture(td,'case-b.json','CASE-B')
    dynamic_report={
        'document_type':'candidate_result','pass':True,
        'missing_required':[],'missing_required_claims':[],
        'missing_required_provenance':[],'misclassified_required':[],
        'forbidden_present':[],'missing_required_unknowns':[],
        'invariant_failures':[],
    }
    report=benchmark.build_report(
        [second,fixture],executor=executor_for('pass',validator_report=dynamic_report))
    assert [row['fixture_file'] for row in report['results']]==['case-a.json','case-b.json']
    assert report['fixture_count']==2 and report['passed']==2 and report['failed']==0
    assert report['pass_pct']==100.0

    empty=benchmark.build_report([],executor=executor_for('pass'))
    assert empty['fixture_count']==0 and empty['passed']==0 and empty['failed']==0
    assert empty['pass_pct']==0.0 and empty['results']==[]

    mixed={
        'engine':benchmark.ENGINE_LABEL,'fixture_count':3,'passed':2,'failed':1,
        'pass_pct':66.7,'results':[passed,passed,graded],
    }
    markdown=benchmark.render_markdown(mixed)
    assert 'Fixtures: **3**' in markdown
    assert 'Passed: **2**' in markdown
    assert 'Failed: **1**' in markdown
    assert 'Pass rate: **66.7%**' in markdown
    assert 'stage grading, kind semantic_failure' in markdown

    output=Path(td)/'reports'
    json_path,md_path=benchmark.write_reports(mixed,output)
    assert json.loads(json_path.read_text(encoding='utf-8'))==mixed
    assert md_path.read_text(encoding='utf-8')==markdown

    assert benchmark.exit_code_for_report(mixed,False)==0
    assert benchmark.exit_code_for_report(mixed,True)==1
    assert benchmark.exit_code_for_report(report,True)==0

    # main() preserves default evidence collection and provides opt-in gating.
    with contextlib.redirect_stdout(io.StringIO()):
        default_exit=benchmark.main([],fixtures=[fixture],output_dir=Path(td)/'main-default',
                                    executor=executor_for('graded_failure'))
        gated_exit=benchmark.main(['--require-all-pass'],fixtures=[fixture],
                                  output_dir=Path(td)/'main-gated',
                                  executor=executor_for('graded_failure'))
    assert default_exit==0
    assert gated_exit==1

# Import and reload must not alter production reports.
production_paths=[ROOT/'engine'/'benchmark-report.json',ROOT/'engine'/'benchmark-report.md']
before={path:hashlib.sha256(path.read_bytes()).hexdigest() for path in production_paths}
importlib.reload(benchmark)
after={path:hashlib.sha256(path.read_bytes()).hexdigest() for path in production_paths}
assert before==after

print('benchmark branches, aggregation, rendering and CLI gate regressions: PASS')
