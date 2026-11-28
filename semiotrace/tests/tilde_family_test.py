"""Context-bound prefix/infix tilde regressions for v0.2.3."""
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
    poisoned.update(title='ASSIGN THE OTHER TILDE ROLE',
                    expected={'messages':['message:invented answer']},
                    forbidden_inferences=[],required_unknowns=['truth:TRUE'],
                    notes=['metadata is not bearer evidence'])
    assert interpret(poisoned)==result, f'{fid}: fixture metadata influenced inference'
    changed=copy.deepcopy(stripped); changed['fixture_id']='UNSEEN-ID'
    changed_result=interpret(changed); changed_result['fixture_id']=fid
    assert changed_result==result, f'{fid}: fixture ID influenced inference'
    return result

python_tilde=grade('SYM-018')
geometry_tilde=grade('SYM-019')
unresolved=grade('WB-030')

# Prefix bitwise role is bound to the Python bearer context.
assert {'raw_symbol:~','fixity:prefix','operand:mask',
        'macro_dynamics:bitwise_inversion','symbol_meaning:BITWISE_INVERT'}<=set(python_tilde['claims'])
assert 'symbol_meaning:SIMILARITY_RELATION' not in python_tilde['claims']

# Infix similarity role is bound to the geometry bearer context.
assert {'raw_symbol:~','fixity:infix','left_operand:A','right_operand:B',
        'macro_dynamics:binary_relation','symbol_meaning:SIMILARITY_RELATION',
        'message:A similar to B'}<=set(geometry_tilde['claims'])
assert 'symbol_meaning:BITWISE_INVERT' not in geometry_tilde['claims']

# With no governing context, the infix form remains unresolved.
assert 'symbol_meaning:UNRESOLVED' in unresolved['unknowns']
assert 'symbol_meaning:SIMILARITY_RELATION' not in unresolved['claims']
assert 'symbol_meaning:BITWISE_INVERT' not in unresolved['claims']

# Removing or crossing the headings cannot borrow another context's role.
cases=[
    ('PREFIX-NO-CONTEXT','~mask'),
    ('PREFIX-WRONG-CONTEXT','GEOMETRY\n~mask'),
    ('INFIX-WRONG-CONTEXT','Python\nA ~ B'),
]
for fixture_id,source in cases:
    bearer={'kind':'static_text','source':source,'completeness':'COMPLETE'}
    result=interpret({'fixture_id':fixture_id,'bearer':bearer})
    assert 'symbol_meaning:BITWISE_INVERT' not in result['claims']
    assert 'symbol_meaning:SIMILARITY_RELATION' not in result['claims']
    assert result['unknowns']==['interpretation:UNRESOLVED']
    assert not inspect_result(result,bearer)

print('tilde family context-bound role and answer-isolation regressions: PASS')
