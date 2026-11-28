"""Declared-convention evidence boundary regressions for v0.2.3."""
from pathlib import Path
import copy
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine.minimal_interpreter import interpret
from engine.trace import inspect_result

def get(fid):
    return json.loads((ROOT/'fixtures'/f'{fid.lower()}.json').read_text(encoding='utf-8'))

def grade(fid):
    fixture=get(fid); untouched=copy.deepcopy(fixture); result=interpret(fixture)
    assert fixture==untouched, f'{fid}: input mutated'
    assert not inspect_result(result,fixture['bearer']), (fid,inspect_result(result,fixture['bearer']))
    available=set(result['claims'])|set(result['provenance'])
    assert all(set(values)<=available for values in fixture['expected'].values()), fid
    assert not set(fixture['forbidden_inferences'])&set(result['claims']), fid
    assert set(fixture['required_unknowns'])<=set(result['unknowns']), fid
    assert all(result['invariants'].values()), fid
    stripped={'fixture_id':fid,'bearer':fixture['bearer']}
    assert interpret(stripped)==result, f'{fid}: answer fields influenced inference'
    poisoned=copy.deepcopy(fixture)
    poisoned.update(title='DECLARE A DIFFERENT CONVENTION',
                    expected={'messages':['message:invented answer']},
                    forbidden_inferences=[],required_unknowns=['truth:TRUE'],
                    notes=['metadata is not bearer evidence'])
    assert interpret(poisoned)==result, f'{fid}: fixture metadata influenced inference'
    changed=copy.deepcopy(stripped); changed['fixture_id']='UNSEEN-ID'
    changed_result=interpret(changed); changed_result['fixture_id']=fid
    assert changed_result==result, f'{fid}: fixture ID influenced inference'
    return result

local_factorial=grade('SYM-011')
declared_convention=grade('SYM-036')

assert {'raw_symbol:!','fixity:postfix','operand:5',
        'macro_dynamics:factorial_operation','symbol_meaning:FACTORIAL',
        'message:factorial of 5'}<=set(local_factorial['claims'])

assert {'raw_symbol:!','fixity:postfix','macro_dynamics:factorial_operation',
        'symbol_meaning:FACTORIAL'}<=set(declared_convention['claims'])
assert {'dilation:D7_EXTERNAL_CONVENTION','context:arithmetic_convention'}<=set(declared_convention['provenance'])
assert 'symbol_meaning:NEGATION' not in declared_convention['claims']
assert not any(claim in {'value:120','result:120','message:5 factorial equals 120'}
               for claim in declared_convention['claims'])

occurrences=declared_convention['interpretation']['occurrences']
assert len(occurrences)==1
occurrence=occurrences[0]
assert occurrence['text']=='!'
assert occurrence['role']=='postfix_factorial_under_declared_convention'
source=declared_convention['interpretation']['bearer']['source']
assert source[occurrence['start']:occurrence['end']]=='!'

# Wrong convention, wrong fixity and missing expression do not borrow the role.
cases=[
    ('LOGICAL-CONVENTION','CONVENTION: logical\n5!'),
    ('WRONG-FIXITY','CONVENTION: arithmetic\n!ready'),
    ('MISSING-EXPRESSION','CONVENTION: arithmetic'),
]
for fixture_id,source in cases:
    bearer={'kind':'static_text','source':source,'completeness':'COMPLETE'}
    result=interpret({'fixture_id':fixture_id,'bearer':bearer})
    assert 'symbol_meaning:FACTORIAL' not in result['claims']
    assert result['unknowns']==['interpretation:UNRESOLVED']
    assert result['interpretation']['occurrences']==[]
    assert not inspect_result(result,bearer)

# The result records a declaration-bound interpretation, not independent
# authority, external retrieval, universal adoption, or an evaluated value.
for forbidden in ('authority:universal','convention:independently_verified',
                  'external_source:retrieved','value:120'):
    assert forbidden not in declared_convention['claims']
    assert forbidden not in declared_convention['provenance']

for mutation in ('span','text','id','family'):
    forged=copy.deepcopy(declared_convention); occurrence=forged['interpretation']['occurrences'][0]
    if mutation=='span': occurrence['start']+=1
    elif mutation=='text': occurrence['text']='?'
    elif mutation=='id': occurrence['id']='occ-forged'
    else: occurrence['family_id']='candidates-999'
    assert inspect_result(forged), f'forged convention occurrence {mutation} accepted'

print('declared-convention evidence boundary and answer-isolation regressions: PASS')
