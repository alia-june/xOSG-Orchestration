"""Context- and target-bound superscript attachment regressions for v0.2.3."""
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
    poisoned.update(title='ASSIGN A DIFFERENT ATTACHMENT ROLE',
                    expected={'messages':['message:invented answer']},
                    forbidden_inferences=[],required_unknowns=['truth:TRUE'],
                    notes=['metadata is not bearer evidence'])
    assert interpret(poisoned)==result, f'{fid}: fixture metadata influenced inference'
    changed=copy.deepcopy(stripped); changed['fixture_id']='UNSEEN-ID'
    changed_result=interpret(changed); changed_result['fixture_id']=fid
    assert changed_result==result, f'{fid}: fixture ID influenced inference'
    return result

transpose=grade('SYM-028')
scalar_inverse=grade('SYM-029')
function_inverse=grade('SYM-030')

assert {'base:A','attachment:superscript T','attachment_role:operation',
        'target_type:matrix','macro_dynamics:global_structure_transform',
        'symbol_meaning:TRANSPOSE','message:transpose A'}<=set(transpose['claims'])
assert 'symbol_meaning:EXPONENT_T' not in transpose['claims']

assert {'base:x','attachment:superscript -1','target_type:scalar',
        'macro_dynamics:multiplicative_inverse',
        'symbol_meaning:MULTIPLICATIVE_INVERSE'}<=set(scalar_inverse['claims'])
assert 'symbol_meaning:INVERSE_FUNCTION' not in scalar_inverse['claims']

assert {'base:f','attachment:superscript -1','target_type:function',
        'macro_dynamics:inverse_function','symbol_meaning:INVERSE_FUNCTION'}<=set(function_inverse['claims'])
assert 'symbol_meaning:MULTIPLICATIVE_INVERSE' not in function_inverse['claims']

# Each attachment retains its exact source occurrence and bound role.
for result,text,role in (
        (transpose,'ᵀ','transpose_operation'),
        (scalar_inverse,'⁻¹','multiplicative_inverse_operation'),
        (function_inverse,'⁻¹','inverse_function_operation')):
    occurrences=result['interpretation']['occurrences']
    assert len(occurrences)==1
    assert occurrences[0]['text']==text and occurrences[0]['role']==role
    assert result['interpretation']['bearer']['source'][occurrences[0]['start']:occurrences[0]['end']]==text

# Identical inverse surface forms have distinct roles because their declared
# target types and bearer contexts differ.
scalar_occurrence=scalar_inverse['interpretation']['occurrences'][0]
function_occurrence=function_inverse['interpretation']['occurrences'][0]
assert scalar_occurrence['text']==function_occurrence['text']=='⁻¹'
assert scalar_occurrence['role']!=function_occurrence['role']

# Bare and crossed forms do not borrow a supported role.
cases=[
    ('BARE-TRANSPOSE','Aᵀ'),
    ('BARE-SCALAR-INVERSE','x⁻¹'),
    ('BARE-FUNCTION-INVERSE','f⁻¹'),
    ('ARITHMETIC-FUNCTION','ARITHMETIC\nf⁻¹'),
    ('FUNCTIONS-SCALAR','FUNCTIONS\nx⁻¹'),
    ('ARITHMETIC-TRANSPOSE','ARITHMETIC\nAᵀ'),
]
for fixture_id,source in cases:
    bearer={'kind':'static_text','source':source,'completeness':'COMPLETE'}
    result=interpret({'fixture_id':fixture_id,'bearer':bearer})
    assert not {'symbol_meaning:TRANSPOSE','symbol_meaning:MULTIPLICATIVE_INVERSE',
                'symbol_meaning:INVERSE_FUNCTION'}&set(result['claims'])
    assert result['unknowns']==['interpretation:UNRESOLVED']
    assert result['interpretation']['occurrences']==[]
    assert not inspect_result(result,bearer)

# Forged attachment occurrences fail the shared occurrence integrity contract.
for mutation in ('span','text','id','family'):
    forged=copy.deepcopy(function_inverse); occurrence=forged['interpretation']['occurrences'][0]
    if mutation=='span': occurrence['start']+=1
    elif mutation=='text': occurrence['text']='T'
    elif mutation=='id': occurrence['id']='occ-forged'
    else: occurrence['family_id']='candidates-999'
    assert inspect_result(forged), f'forged attachment occurrence {mutation} accepted'

print('attachment family context/target-bound roles and answer-isolation regressions: PASS')
