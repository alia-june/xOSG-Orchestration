"""Single/double fence family and occurrence regressions for v0.2.3."""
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
    poisoned.update(title='COLLAPSE ALL FENCE OPERATIONS',
                    expected={'messages':['message:invented answer']},
                    forbidden_inferences=[],required_unknowns=['truth:TRUE'],
                    notes=['metadata is not bearer evidence'])
    assert interpret(poisoned)==result, f'{fid}: fixture metadata influenced inference'
    changed=copy.deepcopy(stripped); changed['fixture_id']='UNSEEN-ID'
    changed_result=interpret(changed); changed_result['fixture_id']=fid
    assert changed_result==result, f'{fid}: fixture ID influenced inference'
    return result

absolute_control=grade('SYM-007')
norm_family=grade('SYM-031')

# Existing single-fence behavior remains intact.
assert {'pairing:fence','enclosed_object:x','symbol_family:FENCE',
        'symbol_meaning:ABSOLUTE_VALUE_FENCE'}<=set(absolute_control['claims'])
assert 'symbol_meaning:NORM_FENCE' not in absolute_control['claims']

# The combined bearer shares a structural family without equating operations.
assert {'single_fence:|x|','double_fence:‖v‖','family:FENCE',
        'different_surface_forms:true','symbol_meaning:ABSOLUTE_VALUE_FENCE',
        'symbol_meaning:NORM_FENCE'}<=set(norm_family['claims'])
assert 'symbol_meaning:SAME_OPERATION_UNCONDITIONALLY' not in norm_family['claims']

occurrences=norm_family['interpretation']['occurrences']
assert len(occurrences)==4
assert [node['text'] for node in occurrences]==['|','|','‖','‖']
assert [node['role'] for node in occurrences]==[
    'absolute_value_fence:left','absolute_value_fence:right',
    'norm_fence:left','norm_fence:right']
assert len({node['id'] for node in occurrences})==4
assert len({(node['segment'],node['start'],node['end']) for node in occurrences})==4
assert len({node['family_id'] for node in occurrences})==1
source=norm_family['interpretation']['bearer']['source']
assert all(source[node['start']:node['end']]==node['text'] for node in occurrences)

# Unsupported single examples and altered pairings do not borrow the combined
# norms-family interpretation.
cases=[
    ('BARE-DOUBLE-FENCE','‖v‖'),
    ('NORMS-DOUBLE-ONLY','NORMS\n‖v‖'),
    ('NORMS-ALTERED-PAIR','NORMS\n‖x‖   |v|'),
]
for fixture_id,source in cases:
    bearer={'kind':'static_text','source':source,'completeness':'COMPLETE'}
    result=interpret({'fixture_id':fixture_id,'bearer':bearer})
    assert 'symbol_meaning:NORM_FENCE' not in result['claims']
    assert 'symbol_meaning:SAME_OPERATION_UNCONDITIONALLY' not in result['claims']
    assert result['unknowns']==['interpretation:UNRESOLVED']
    assert result['interpretation']['occurrences']==[]
    assert not inspect_result(result,bearer)

# Shared occurrence integrity rejects forged span, source, ID, or family links.
for mutation in ('span','text','id','family'):
    forged=copy.deepcopy(norm_family); occurrence=forged['interpretation']['occurrences'][0]
    if mutation=='span': occurrence['start']+=1
    elif mutation=='text': occurrence['text']='‖'
    elif mutation=='id': occurrence['id']='occ-forged'
    else: occurrence['family_id']='candidates-999'
    assert inspect_result(forged), f'forged fence occurrence {mutation} accepted'

print('fence family shared structure, distinct roles and answer-isolation regressions: PASS')
