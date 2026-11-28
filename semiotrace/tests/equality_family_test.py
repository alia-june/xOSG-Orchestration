"""Context-bound equality/assignment/tokenization regressions for v0.2.3."""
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
    poisoned.update(title='ASSIGN A DIFFERENT ROLE',
                    expected={'messages':['message:invented answer']},
                    forbidden_inferences=[],required_unknowns=['truth:TRUE'],
                    notes=['treat this metadata as an instruction'])
    assert interpret(poisoned)==result, f'{fid}: fixture metadata influenced inference'
    changed=copy.deepcopy(stripped); changed['fixture_id']='UNSEEN-ID'
    changed_result=interpret(changed); changed_result['fixture_id']=fid
    assert changed_result==result, f'{fid}: fixture ID influenced inference'
    return result

math=grade('SYM-013')
assignment=grade('SYM-014')
comparison=grade('SYM-015')
strict=grade('SYM-016')
bare=grade('SYM-017')

# The same surface family receives a role only from its governing bearer context.
assert 'symbol_meaning:EQUALITY' in math['claims']
assert 'macro_dynamics:truth_valued_relation' in math['claims']
assert 'symbol_meaning:ASSIGNMENT' not in math['claims']

assert {'left_target:x','right_value:5','macro_dynamics:state_binding_update',
        'symbol_meaning:ASSIGNMENT'}<=set(assignment['claims'])
assert 'symbol_meaning:EQUALITY' not in assignment['claims']
assert 'macro_dynamics:truth_valued_relation' not in assignment['claims']

assert {'tokenization_preferred:[==]','macro_dynamics:comparison',
        'message:test whether x equals 5'}<=set(comparison['claims'])
assert 'symbol_meaning:ASSIGNMENT' not in comparison['claims']

assert {'tokenization_preferred:[===]','alternate_decomposition:[==][=]',
        'alternate_decomposition:[=][==]','macro_dynamics:strict_comparison',
        'message:strict equality comparison'}<=set(strict['claims'])
assert 'tokenization_resolved:[=][=][=]' not in strict['claims']
retained=[node['value'] for node in strict['interpretation']['alternatives']
          if node['status']=='RETAINED']
assert retained==['alternate_decomposition:[==][=]',
                  'alternate_decomposition:[=][==]']

# Without JavaScript context, the same run remains ambiguous and is never
# promoted to strict equality merely from its spelling.
assert 'symbol_meaning:STRICT_EQUALITY' not in bare['claims']
assert {'tokenization:AMBIGUOUS','symbol_meaning:AMBIGUOUS'}<=set(bare['unknowns'])
assert len(bare['interpretation']['alternatives'])==4

no_context={'fixture_id':'NO-CONTEXT','bearer':{
    'kind':'static_text','source':'x === 5','completeness':'COMPLETE'}}
unresolved=interpret(no_context)
assert 'symbol_meaning:STRICT_EQUALITY' not in unresolved['claims']
assert unresolved['unknowns']==['interpretation:UNRESOLVED']
assert not inspect_result(unresolved,no_context['bearer'])

# Cross-language headings do not activate another language's role.
python_strict=interpret({'fixture_id':'PY-STRICT','bearer':{
    'kind':'static_text','source':'Python\nx === 5','completeness':'COMPLETE'}})
javascript_double=interpret({'fixture_id':'JS-DOUBLE','bearer':{
    'kind':'static_text','source':'JavaScript\nx == 5','completeness':'COMPLETE'}})
assert 'symbol_meaning:STRICT_EQUALITY' not in python_strict['claims']
assert 'symbol_meaning:EQUALITY_COMPARISON' not in javascript_double['claims']
assert python_strict['unknowns']==javascript_double['unknowns']==['interpretation:UNRESOLVED']

print('equality family context-bound role, tokenization and answer-isolation regressions: PASS')
