"""End-to-end lexical augmentation over completed SemioTrace interpretations."""
from pathlib import Path
import copy
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from adapter import AdapterError
from engine.minimal_interpreter import attach_lexical_evidence,interpret
from engine.trace import inspect_result

CASES=ROOT/'integration-fixtures'
EXPECTED={
    'lexint-001-single-record':'AVAILABLE',
    'lexint-002-collision':'COLLISION',
    'lexint-003-explicit-conflict':'CONFLICTED',
    'lexint-004-not-applicable':'NOT_APPLICABLE',
    'lexint-005-unresolved':'UNRESOLVED',
    'lexint-006-partial-evidence':'AVAILABLE',
}

def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

def inputs(case_name):
    case=CASES/case_name
    return load(case/'fixture.json'),load(case/'envelope.json')

def base_for(fixture):
    return interpret({'fixture_id':fixture['fixture_id'],'bearer':fixture['bearer']})

results={}
for case_name,status in EXPECTED.items():
    fixture,envelope=inputs(case_name)
    base=base_for(fixture)
    before=copy.deepcopy(base)
    result=attach_lexical_evidence(base,[envelope])
    results[case_name]=result
    assert base==before
    assert result['claims']==before['claims']
    assert result['interpretation']['bearer']==before['interpretation']['bearer']
    assert result['interpretation']['bearer_sha256']==before['interpretation']['bearer_sha256']
    assert result['interpretation']['observations']==before['interpretation']['observations']
    assert result['interpretation']['occurrences']==before['interpretation']['occurrences']
    assert result['interpretation']['history']==before['interpretation']['history']
    assert len(result['interpretation']['lexical_evidence'])==1
    evidence=result['interpretation']['lexical_evidence'][0]
    assert evidence['status']==status
    assert evidence['authority_effect']=='NONE'
    assert evidence['meaning_selected'] is False
    assert evidence['execution_allowed'] is False
    assert all(record['definition'] not in result['claims'] for record in evidence['records'])
    assert inspect_result(result,fixture['bearer'])==[]

collision=results['lexint-002-collision']
collision_alternatives=[row for row in collision['interpretation']['alternatives']
                        if row['status']=='AMBIGUOUS']
assert len(collision_alternatives)==2
assert 'lexical_meaning:AMBIGUOUS' in collision['unknowns']
assert 'lexical_meaning:CONFLICTED' not in collision['unknowns']

conflict=results['lexint-003-explicit-conflict']
conflict_alternatives=[row for row in conflict['interpretation']['alternatives']
                       if row['status']=='CONFLICTED']
assert len({row['value'] for row in conflict_alternatives})==2
assert 'lexical_meaning:CONFLICTED' in conflict['unknowns']

not_applicable=results['lexint-004-not-applicable']
na_assessment=next(row for row in not_applicable['interpretation']['assessments']
                   if row['status']=='NOT_APPLICABLE')
assert na_assessment['truth_assessment']=='NOT_APPLICABLE'

unresolved=results['lexint-005-unresolved']['interpretation']['lexical_evidence'][0]
assert unresolved['unresolved']==[{
    'segment':0,'start':7,'end':11,'text':'bank',
    'reason':'no_attached_lexical_record',
}]

partial=results['lexint-006-partial-evidence']['interpretation']['lexical_evidence'][0]
assert len(partial['records'])==1
assert partial['unresolved'][0]['text']=='deposit'

# Repeating one envelope is idempotent.
fixture,first=inputs('lexint-001-single-record')
base=base_for(fixture)
once=attach_lexical_evidence(base,[first])
twice=attach_lexical_evidence(once,[first])
assert once==twice

# A distinct valid envelope appends in caller-supplied order.
_,second=inputs('lexint-006-partial-evidence')
second['request']['fixture_id']=fixture['fixture_id']
combined=attach_lexical_evidence(base,[first,second])
assert len(combined['interpretation']['lexical_evidence'])==2
assert [item['records'][0]['id'] for item in combined['interpretation']['lexical_evidence']]==[
    'record-bank-finance','record-bank-partial',
]
assert inspect_result(combined,fixture['bearer'])==[]

# A later invalid envelope cannot mutate the caller's base object or expose a
# partial return value.
_,invalid=inputs('lexint-008-source-span-mismatch')
invalid['request']['fixture_id']=fixture['fixture_id']
before=copy.deepcopy(base)
try:
    attach_lexical_evidence(base,[first,invalid])
except AdapterError as error:
    assert error.code=='target_span_text_mismatch'
else:
    raise AssertionError('invalid second envelope was accepted')
assert base==before

print('lexical integration statuses, preservation, ordering and atomic API: PASS')
