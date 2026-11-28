"""Correctness regressions for validation channels, evidence modes and scores."""
from pathlib import Path
import copy
import json
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine.minimal_interpreter import interpret
from runner.run_validation import (
    CANDIDATE_REQUIRED, EXPECTED_LIST_FIELDS, FIXTURE_REQUIRED,
    INVARIANT_REQUIRED,
)

RUNNER=ROOT/'runner'/'run_validation.py'

def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

def run_payload(payload):
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/'candidate.json'
        path.write_text(json.dumps(payload,ensure_ascii=False),encoding='utf-8')
        result=subprocess.run([sys.executable,str(RUNNER),str(path)],
                              capture_output=True,encoding='utf-8',timeout=10)
    stream=result.stdout if result.stdout.strip() else result.stderr
    return result,json.loads(stream)

flat=load(ROOT/'examples'/'wb001_candidate_good.json')
flat_result,flat_report=run_payload(flat)
assert flat_result.returncode==0,flat_result.stdout+flat_result.stderr
assert flat_report['pass'] is True
assert flat_report['verification']=={
    'evidence_mode':'flat_self_declared',
    'structured_trace_present':False,
    'structural_verification':'NOT_AVAILABLE',
    'invariants':'SELF_DECLARED',
}
assert flat_report['scores']['provenance_completeness'] is None
assert flat_report['scores']['source_preservation'] is None
assert flat_report['scores']['declared_provenance_completeness']==1.0
assert flat_report['scores']['declared_source_preservation']==1.0

fixture=load(ROOT/'fixtures'/'wb-001.json')
structured=interpret(fixture)
structured_result,structured_report=run_payload(structured)
assert structured_result.returncode==0,structured_result.stdout+structured_result.stderr
assert structured_report['verification']['evidence_mode']=='structured_verified'
assert structured_report['verification']['structural_verification']=='PASS'
assert structured_report['scores']['provenance_completeness']==1.0
assert structured_report['scores']['source_preservation']==1.0

# The corrected SYM-035 result satisfies bearer-set scope through provenance,
# not by relying on the former claims/provenance union.
scope_fixture=load(ROOT/'fixtures'/'sym-035.json')
scope_result=interpret(scope_fixture)
assert 'scope:bearer_set' in scope_result['provenance']
assert 'scope:bearer_set' not in scope_result['claims']
result,scope_report=run_payload(scope_result)
assert result.returncode==0,result.stdout+result.stderr
assert scope_report['scores']['required_provenance_recall']==1.0

flat_scope={key:copy.deepcopy(scope_result[key])
            for key in ('fixture_id','claims','unknowns','provenance','invariants')}
flat_scope['provenance'].remove('scope:bearer_set')
flat_scope['claims'].append('scope:bearer_set')
result,scope_wrong_channel=run_payload(flat_scope)
assert result.returncode==1,result.stdout+result.stderr
assert 'scope:bearer_set' in scope_wrong_channel['missing_required_provenance']
assert {'value':'scope:bearer_set','required_channel':'provenance',
        'present_channel':'claims'} in scope_wrong_channel['misclassified_required']

# An expected provenance value in claims is present textually but misclassified.
wrong_provenance=copy.deepcopy(flat)
provenance_value=wrong_provenance['provenance'].pop(0)
wrong_provenance['claims'].append(provenance_value)
result,report=run_payload(wrong_provenance)
assert result.returncode==1,result.stdout+result.stderr
assert provenance_value in report['missing_required_provenance']
assert {'value':provenance_value,'required_channel':'provenance',
        'present_channel':'claims'} in report['misclassified_required']

# A required message in provenance is likewise not a claim.
wrong_claim=copy.deepcopy(flat)
claim_value='message:entry prohibited subject to authorization qualification'
wrong_claim['claims'].remove(claim_value)
wrong_claim['provenance'].append(claim_value)
result,report=run_payload(wrong_claim)
assert result.returncode==1,result.stdout+result.stderr
assert claim_value in report['missing_required_claims']
assert {'value':claim_value,'required_channel':'claims',
        'present_channel':'provenance'} in report['misclassified_required']

# Duplicate candidate values remain visible as diagnostics but do not inflate or
# reduce recall and do not turn a valid candidate into a failure.
duplicated=copy.deepcopy(flat)
duplicated['claims'].append(duplicated['claims'][0])
duplicated['provenance'].append(duplicated['provenance'][0])
result,duplicate_report=run_payload(duplicated)
assert result.returncode==0,result.stdout+result.stderr
assert duplicate_report['scores']==flat_report['scores']
assert duplicate_report['duplicate_input_values']['claims']==[duplicated['claims'][0]]
assert duplicate_report['duplicate_input_values']['provenance']==[duplicated['provenance'][0]]

# A case-altered candidate ID is rejected by the hardened identifier grammar
# before filesystem resolution. It remains a structural error, not a graded
# semantic miss.
wrong_id=copy.deepcopy(flat); wrong_id['fixture_id']='wb-001'
result,report=run_payload(wrong_id)
assert result.returncode==2,result.stdout+result.stderr
assert 'structurally invalid' in report['error']
assert any('fixture_id must match' in error
           for error in report['details']['errors'])

# A document satisfying both complete shapes is ambiguous and must not be
# silently treated as a fixture.
ambiguous=copy.deepcopy(fixture)
for key in ('claims','unknowns','provenance','invariants'):
    ambiguous[key]=copy.deepcopy(flat[key])
result,report=run_payload(ambiguous)
assert result.returncode==2,result.stdout+result.stderr
assert 'ambiguous JSON document type' in report['error']

# Structured candidate levels are part of the executable contract.
forged_level=copy.deepcopy(structured)
message=next(node for node in forged_level['interpretation']['candidates']
             if node['level']=='MESSAGE')
message['level']='ANALYSIS'
result,report=run_payload(forged_level)
assert result.returncode==2,result.stdout+result.stderr
errors=report['details']['errors']
assert any('candidate level does not match value' in error for error in errors)

# Published schema required sets remain in lockstep with the executable
# zero-dependency validators.
candidate_schema=load(ROOT/'schemas'/'candidate-result.schema.json')
fixture_schema=load(ROOT/'schemas'/'validation-case.schema.json')
assert set(candidate_schema['required'])==CANDIDATE_REQUIRED
assert set(candidate_schema['properties']['invariants']['required'])==INVARIANT_REQUIRED
assert set(fixture_schema['required'])==FIXTURE_REQUIRED
assert set(fixture_schema['properties']['expected']['required'])==EXPECTED_LIST_FIELDS

print('harness channel, evidence-mode, score and schema correctness regressions: PASS')
