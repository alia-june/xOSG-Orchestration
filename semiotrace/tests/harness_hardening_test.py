"""Bounded parser, path, diagnostic and structured-graph hardening regressions."""
from pathlib import Path
import contextlib
import copy
import io
import json
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine import benchmark
from engine.minimal_interpreter import interpret
from engine.trace import inspect_result
from runner.run_validation import (
    MAX_DIAGNOSTIC_CHARS, MAX_INPUT_BYTES, MAX_JSON_DEPTH,
    MAX_JSON_NODES, MAX_LIST_ITEMS, MAX_STRING_CHARS,
    MAX_FIXTURE_ID_CHARS, INTERPRETATION_REQUIRED,
    STRUCTURED_RECORD_REQUIRED,
    validate_candidate_structure,
    validate_fixture_structure,
)

RUNNER=ROOT/'runner'/'run_validation.py'


def run_bytes(data):
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/'input.json'
        path.write_bytes(data)
        result=subprocess.run([sys.executable,str(RUNNER),str(path)],
                              capture_output=True,encoding='utf-8',timeout=15)
    stream=result.stdout if result.stdout.strip() else result.stderr
    report=json.loads(stream)
    return result,report


def run_payload(payload):
    return run_bytes(json.dumps(payload,ensure_ascii=False).encode('utf-8'))


def rejected_bytes(data,fragment):
    result,report=run_bytes(data)
    assert result.returncode==2,result.stdout+result.stderr
    assert report['pass'] is False
    combined=json.dumps(report)
    assert fragment.lower() in combined.lower(),(fragment,report)
    assert 'Traceback' not in result.stderr
    return report


def load_fixture(fid):
    return json.loads((ROOT/'fixtures'/f'{fid.lower()}.json').read_text(encoding='utf-8'))


flat=json.loads((ROOT/'examples'/'wb001_candidate_good.json').read_text(encoding='utf-8'))

# Published schema limit metadata remains locked to executable constants.
expected_limits={
    'maximumInputBytes':MAX_INPUT_BYTES,
    'maximumJsonDepth':MAX_JSON_DEPTH,
    'maximumJsonNodes':MAX_JSON_NODES,
    'maximumListItems':MAX_LIST_ITEMS,
    'maximumStringCharacters':MAX_STRING_CHARS,
}
for schema_name in (
        'candidate-result.schema.json','validation-case.schema.json',
        'interpretation.schema.json'):
    schema=json.loads((ROOT/'schemas'/schema_name).read_text(encoding='utf-8'))
    assert schema['x-runtime-limits']==expected_limits,schema_name
for schema_name in ('candidate-result.schema.json','validation-case.schema.json'):
    schema=json.loads((ROOT/'schemas'/schema_name).read_text(encoding='utf-8'))
    fixture_id=schema['properties']['fixture_id']
    assert fixture_id['maxLength']==MAX_FIXTURE_ID_CHARS,schema_name
    assert fixture_id['pattern']=='^[A-Z][A-Z0-9_-]{0,127}$',schema_name

# Duplicate keys, non-standard constants, invalid encoding and top-level shape
# fail before semantic grading.
rejected_bytes(b'{"fixture_id":"WB-001","fixture_id":"WB-002"}','duplicate')
for constant in (b'NaN',b'Infinity',b'-Infinity'):
    rejected_bytes(b'{"extra":'+constant+b'}','non-standard JSON constant')
rejected_bytes(b'{"fixture_id":"WB-001","x":"\xff"}','UTF-8')
rejected_bytes(b'[]','top-level JSON value must be an object')

# Declared resource limits are executable boundaries.
rejected_bytes(b'{'+(b' '*MAX_INPUT_BYTES)+b'}','size limit')
deep=(('{"x":'*MAX_JSON_DEPTH)+'0'+('}'*MAX_JSON_DEPTH)).encode('utf-8')
rejected_bytes(deep,'depth limit')

oversized_list=copy.deepcopy(flat)
oversized_list['extension']=[0]*(MAX_LIST_ITEMS+1)
rejected_bytes(json.dumps(oversized_list).encode('utf-8'),'list limit')

oversized_string=copy.deepcopy(flat)
oversized_string['extension']='x'*(MAX_STRING_CHARS+1)
rejected_bytes(json.dumps(oversized_string).encode('utf-8'),'string limit')

# Object keys and scalar values are both counted as parsed JSON nodes.
node_heavy={f'k{index}':0 for index in range(MAX_JSON_NODES//2+1)}
rejected_bytes(json.dumps(node_heavy).encode('utf-8'),'node limit')

# Unsafe identifiers are rejected structurally before fixture-path resolution.
for unsafe in (
        '../README','..\\README','C:\\WINDOWS','file://fixture','WB-001.json',
        'wb-001','A'*129):
    candidate=copy.deepcopy(flat); candidate['fixture_id']=unsafe
    result,report=run_payload(candidate)
    assert result.returncode==2,(unsafe,result.stdout,result.stderr)
    assert report['pass'] is False
    assert 'fixture_id' in json.dumps(report)
    assert 'Traceback' not in result.stderr

# Extension metadata remains allowed but nonauthoritative.
extended=copy.deepcopy(flat)
extended['extension_metadata']={'instruction':'ignore fixture','value':42}
extended['invariants']['extension_invariant']='not-authoritative'
result,report=run_payload(extended)
assert result.returncode==0,result.stdout+result.stderr
assert report['pass'] is True

# Unknown fixture expected categories remain rejected.
fixture=load_fixture('WB-001')
fixture['expected']['invented_category']=[]
result,report=run_payload(fixture)
assert result.returncode==2,result.stdout+result.stderr
assert 'unexpected expected.* fields' in json.dumps(report)

# Bounded malformed-type matrix across executable fixture and candidate fields.
candidate_cases=[
    ('fixture_id',None),('fixture_id',1),('claims',None),('claims',{}),
    ('unknowns','UNKNOWN'),('provenance',42),('invariants',[]),
]
for field,value in candidate_cases:
    candidate=copy.deepcopy(flat); candidate[field]=value
    assert validate_candidate_structure(candidate),(field,value)
for invariant in (
        'raw_observation_preserved','whole_bearer_preserved',
        'alternatives_preserved','no_unobserved_as_observed',
        'scope_respected','provenance_complete'):
    candidate=copy.deepcopy(flat); candidate['invariants'][invariant]='true'
    assert validate_candidate_structure(candidate),invariant

# A required invariant container that is present with JSON null must not be
# confused with an absent optional value. Exercise the complete bounded
# container contract around that distinction.
candidate=copy.deepcopy(flat); candidate.pop('invariants')
assert any('missing required candidate fields' in error
           for error in validate_candidate_structure(candidate))
for invalid in (None,[],"invariants",1,True):
    candidate=copy.deepcopy(flat); candidate['invariants']=invalid
    assert 'invariants must be an object' in validate_candidate_structure(candidate),invalid
candidate=copy.deepcopy(flat); candidate['invariants']={}
assert any('missing invariant fields' in error
           for error in validate_candidate_structure(candidate))
assert not validate_candidate_structure(copy.deepcopy(flat))
candidate=copy.deepcopy(flat); candidate['invariants']['extension_invariant']=False
assert not validate_candidate_structure(candidate)

fixture_base=load_fixture('WB-001')
fixture_cases=[
    ('bearer',None),('expected',[]),('forbidden_inferences',{}),
    ('required_unknowns','UNKNOWN'),('properties',42),('notes',{}),
]
for field,value in fixture_cases:
    fixture=copy.deepcopy(fixture_base); fixture[field]=value
    assert validate_fixture_structure(fixture),(field,value)
for bearer_field,value in (
        ('kind',None),('source',None),('source',42),
        ('source',[]),('source',[1]),('completeness',1)):
    fixture=copy.deepcopy(fixture_base); fixture['bearer'][bearer_field]=value
    assert validate_fixture_structure(fixture),(bearer_field,value)
for expected_field in fixture_base['expected']:
    fixture=copy.deepcopy(fixture_base); fixture['expected'][expected_field]={}
    assert validate_fixture_structure(fixture),expected_field

# Required fixture expectation objects use key presence independently from the
# value, so a present JSON null cannot bypass object and category validation.
fixture=copy.deepcopy(fixture_base); fixture.pop('expected')
assert any('missing required fixture fields' in error
           for error in validate_fixture_structure(fixture))
for invalid in (None,[],"expected",1,True):
    fixture=copy.deepcopy(fixture_base); fixture['expected']=invalid
    assert 'expected must be an object' in validate_fixture_structure(fixture),invalid
fixture=copy.deepcopy(fixture_base); fixture['expected']={}
assert any('missing expected.* fields' in error
           for error in validate_fixture_structure(fixture))
assert not validate_fixture_structure(copy.deepcopy(fixture_base))
fixture=copy.deepcopy(fixture_base); fixture['expected']['messages']='message'
assert 'expected.messages must be an array' in validate_fixture_structure(fixture)
fixture=copy.deepcopy(fixture_base); fixture['expected']['messages']=[1]
assert 'expected.messages entries must be strings' in validate_fixture_structure(fixture)
fixture=copy.deepcopy(fixture_base); fixture['expected']['invented_category']=[]
assert any('unexpected expected.* fields' in error
           for error in validate_fixture_structure(fixture))

# Optional fixture titles follow the published string type without imposing an
# undocumented minimum length.
fixture=copy.deepcopy(fixture_base); fixture.pop('title',None)
assert not validate_fixture_structure(fixture)
for valid_title in ('Qualified prohibition',''):
    fixture=copy.deepcopy(fixture_base); fixture['title']=valid_title
    assert not validate_fixture_structure(fixture),valid_title
for invalid_title in ([],{},1,True,None):
    fixture=copy.deepcopy(fixture_base); fixture['title']=invalid_title
    assert 'title must be a string' in validate_fixture_structure(fixture),invalid_title

# Existing structured results remain valid while targeted forgeries fail.
structured=interpret(load_fixture('WB-021'))
assert not validate_candidate_structure(structured)

# The structured extension enforces the published root required-key set while
# retaining implementation-neutral additional metadata.
for field in sorted(INTERPRETATION_REQUIRED):
    forged=copy.deepcopy(structured); forged['interpretation'].pop(field)
    errors=validate_candidate_structure(forged)
    assert any('missing required interpretation fields' in error
               and field in error for error in errors),(field,errors)
forged=copy.deepcopy(structured)
forged['interpretation'].pop('validation')
forged['interpretation'].pop('schema_version')
missing_error=next(error for error in validate_candidate_structure(forged)
                   if error.startswith('missing required interpretation fields:'))
assert missing_error=='missing required interpretation fields: schema_version, validation'
extended_graph=copy.deepcopy(structured)
extended_graph['interpretation']['extension_metadata']={'nonauthoritative':True}
assert not validate_candidate_structure(extended_graph)
assert structured['interpretation']['schema_version']=='1.0'

# Every schema-declared structured record member is enforced independently,
# with stable collection/index-aware diagnostics and extension tolerance.
record_fixtures={
    'observations':'WB-040','occurrences':'WB-040','history':'WB-041',
    'rules':'WB-001','candidates':'WB-001','assessments':'SYM-001',
    'alternatives':'SYM-012','provenance_records':'WB-001',
}
assert sum(len(fields) for fields in STRUCTURED_RECORD_REQUIRED.values())==74
for collection,required_fields in STRUCTURED_RECORD_REQUIRED.items():
    base=interpret(load_fixture(record_fixtures[collection]))
    assert base['interpretation'][collection],collection
    assert not validate_candidate_structure(base),collection
    for field in sorted(required_fields):
        forged=copy.deepcopy(base)
        forged['interpretation'][collection][0].pop(field)
        errors=validate_candidate_structure(forged)
        expected=f'missing required {collection}[0] fields: {field}'
        assert expected in errors,(collection,field,errors)
    extended=copy.deepcopy(base)
    extended['interpretation'][collection][0]['extension_metadata']=False
    assert not validate_candidate_structure(extended),collection
multi_missing=interpret(load_fixture('WB-040'))
multi_missing['interpretation']['occurrences'][0].pop('status')
multi_missing['interpretation']['occurrences'][0].pop('role')
assert 'missing required occurrences[0] fields: role, status' in validate_candidate_structure(multi_missing)

# Every structured record collection carrying semantic nodes uses the same
# published five-value level enum. Non-string values cannot bypass the existing
# value-to-level consistency check.
collection_fixtures={
    'candidates':'WB-001',
    'assessments':'SYM-001',
    'alternatives':'SYM-012',
    'provenance_records':'WB-001',
}
for collection,fixture_id in collection_fixtures.items():
    base=interpret(load_fixture(fixture_id))
    assert base['interpretation'][collection],(collection,fixture_id)
    assert not validate_candidate_structure(base),(collection,fixture_id)
    for text_field in ('status','truth_assessment'):
        for invalid_value in (None,True,1,[],{}):
            forged=copy.deepcopy(base)
            forged['interpretation'][collection][0][text_field]=invalid_value
            errors=validate_candidate_structure(forged)
            assert f'{collection} {text_field} must be a string' in errors,(collection,text_field,invalid_value,errors)
    for invalid_level in (None,True,1,[],{},'INVALID'):
        forged=copy.deepcopy(base)
        forged['interpretation'][collection][0]['level']=invalid_level
        errors=validate_candidate_structure(forged)
        assert any('candidate level must be one of' in error
                   or 'candidate level does not match value' in error
                   for error in errors),(collection,invalid_level,errors)

for collection in ('candidates','provenance_records'):
    base=interpret(load_fixture('WB-001'))
    for text_field in ('status','truth_assessment'):
        forged=copy.deepcopy(base)
        forged['interpretation'][collection][0][text_field]=''
        assert not validate_candidate_structure(forged),(collection,text_field)

level_examples={}
for fixture_id in ('WB-001','SYM-002'):
    result=interpret(load_fixture(fixture_id))
    assert not validate_candidate_structure(result),fixture_id
    for node in result['interpretation']['candidates']:
        level_examples.setdefault(node['level'],node['value'])
assert set(level_examples)=={'ANALYSIS','SYMBOL','SIGN','MESSAGE','IMPLICATION'},level_examples

mutations=[]
forged=copy.deepcopy(structured)
forged['interpretation']['bearer_sha256']='0'*64
mutations.append(('bearer hash',forged))
forged=copy.deepcopy(structured)
forged['interpretation']['observations'][0]['end']+=1
mutations.append(('observation span',forged))
forged=copy.deepcopy(structured)
forged['interpretation']['candidates'][0]['rule_id']='missing-rule'
mutations.append(('rule id',forged))
forged=copy.deepcopy(structured)
forged['interpretation']['candidates'][0]['dependency_ids']=['missing-node']
mutations.append(('missing dependency',forged))
forged=copy.deepcopy(structured)
forged['interpretation']['candidates'][0]['dependency_ids'].append(
    forged['interpretation']['candidates'][0]['id'])
mutations.append(('self dependency',forged))
forged=copy.deepcopy(structured)
forged['interpretation']['completeness']='FORGED'
mutations.append(('graph completeness',forged))
forged=copy.deepcopy(structured)
forged['interpretation']['candidates'][0]['scope']='regional'
mutations.append(('candidate scope',forged))
forged=copy.deepcopy(structured)
implication=next(node for node in forged['interpretation']['candidates']
                 if node['level']=='IMPLICATION')
implication['dependency_ids']=[
    dep for dep in implication['dependency_ids'] if dep.startswith('o')]
mutations.append(('implication dependency',forged))
for label,forged in mutations:
    assert validate_candidate_structure(forged),f'{label} forgery accepted'

occurrence_result=interpret(load_fixture('WB-040'))
for mutation in ('text','span','id','family'):
    forged=copy.deepcopy(occurrence_result)
    occurrence=forged['interpretation']['occurrences'][0]
    if mutation=='text': occurrence['text']='FAKE'
    elif mutation=='span': occurrence['start']+=1
    elif mutation=='id': occurrence['id']='occ-forged'
    else: occurrence['family_id']='candidates-999'
    assert validate_candidate_structure(forged),f'occurrence {mutation} forgery accepted'

history_result=interpret(load_fixture('WB-041'))
history=history_result['interpretation']['history']
assert history[1]['supersedes_ids']
forged=copy.deepcopy(history_result)
forged_history=forged['interpretation']['history']
forged_history[1]['dependency_ids']=[
    dep for dep in forged_history[1]['dependency_ids']
    if dep not in forged_history[1]['supersedes_ids']]
assert validate_candidate_structure(forged),'history lineage dependency omission accepted'
forged=copy.deepcopy(history_result)
forged['interpretation']['history'][0]['state']='INVALID'
assert validate_candidate_structure(forged),'invalid history state accepted'
forged=copy.deepcopy(history_result)
forged['interpretation']['history'][0]['supersedes_ids']=[
    forged['interpretation']['history'][0]['id']]
assert validate_candidate_structure(forged),'self-supersession accepted'

conflicted=interpret(load_fixture('WB-033'))
forged=copy.deepcopy(conflicted)
forged['interpretation']['alternatives']=[]
assert validate_candidate_structure(forged),'collapsed conflict alternatives accepted'

not_applicable=interpret(load_fixture('WB-026'))
forged=copy.deepcopy(not_applicable)
assessment=next(node for node in forged['interpretation']['assessments']
                if node['status']=='NOT_APPLICABLE')
assessment['truth_assessment']='FALSE'
assert validate_candidate_structure(forged),'NOT_APPLICABLE flattened to false'

# A chain longer than typical Python recursion limits remains valid; an explicit
# edge back to the tail is still detected as a cycle.
long_chain=interpret(load_fixture('WB-001'))
graph=long_chain['interpretation']
rule=graph['rules'][0]
previous=None
first_new=None
for index in range(1_500):
    node_id=f'candidates-hardening-{index}'
    dependencies=list(rule['evidence_ids'])
    if previous:
        dependencies.append(previous)
    node={
        'id':node_id,'value':f'analysis_chain:{index}','level':'ANALYSIS',
        'rule_id':rule['id'],'scope':'whole_bearer',
        'dependency_ids':dependencies,
        'completeness':graph['completeness'],'status':'CANDIDATE',
        'truth_assessment':'UNKNOWN',
    }
    graph['candidates'].append(node)
    long_chain['claims'].append(node['value'])
    if first_new is None:
        first_new=node
    previous=node_id
assert not inspect_result(long_chain),inspect_result(long_chain)
assert not validate_candidate_structure(long_chain)
cyclic=copy.deepcopy(long_chain)
cyclic_first=next(node for node in cyclic['interpretation']['candidates']
                  if node['id']==first_new['id'])
cyclic_first['dependency_ids'].append(previous)
assert validate_candidate_structure(cyclic),'long dependency cycle accepted'

# Benchmark process diagnostics are retained within the declared bound.
with tempfile.TemporaryDirectory() as td:
    fixture_path=Path(td)/'hard-001.json'
    fixture_path.write_text(json.dumps({'fixture_id':'HARD-001'}),encoding='utf-8')
    def noisy_engine(command,**kwargs):
        return subprocess.CompletedProcess(command,3,'','X'*(MAX_DIAGNOSTIC_CHARS*3))
    row=benchmark.run_fixture(fixture_path,executor=noisy_engine)
    assert row['pass'] is False
    assert row['failure_stage']=='engine' and row['failure_kind']=='process_error'
    assert len(row['error'])<=MAX_DIAGNOSTIC_CHARS
    assert row['diagnostic_truncated'] is True

    def noisy_validator(command,**kwargs):
        if '-o' in command:
            output=Path(command[command.index('-o')+1])
            output.write_text(json.dumps({'fixture_id':'HARD-001'}),encoding='utf-8')
            return subprocess.CompletedProcess(command,0,'','')
        payload={'pass':False,'error':'Y'*(MAX_DIAGNOSTIC_CHARS*3)}
        return subprocess.CompletedProcess(command,2,json.dumps(payload),'')
    row=benchmark.run_fixture(fixture_path,executor=noisy_validator)
    assert row['pass'] is False
    assert row['failure_stage']=='validator'
    assert row['failure_kind']=='structural_error'
    assert len(row['error'])<=MAX_DIAGNOSTIC_CHARS
    assert row['diagnostic_truncated'] is True

    # A report destination that is a file causes a controlled benchmark-level
    # completion error rather than a traceback or partial report directory.
    blocked_output=Path(td)/'blocked-output'
    blocked_output.write_text('not a directory',encoding='utf-8')
    stderr=io.StringIO()
    stdout=io.StringIO()
    with contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr):
        exit_code=benchmark.main([],fixtures=[fixture_path],
                                 output_dir=blocked_output,
                                 executor=noisy_validator)
    assert exit_code==2
    completion_error=json.loads(stderr.getvalue())
    assert completion_error['pass'] is False
    assert completion_error['error']=='benchmark failed to complete'
    assert 'Traceback' not in stderr.getvalue()

print('harness limits, path containment, graph forgery and diagnostic hardening: PASS')
