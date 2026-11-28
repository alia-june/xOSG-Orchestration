"""Context-bound schematic-junction and list-bullet regressions for v0.2.3."""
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
    poisoned.update(title='ASSIGN THE OTHER CIRCLE ROLE',
                    expected={'messages':['message:invented answer']},
                    forbidden_inferences=[],required_unknowns=['truth:TRUE'],
                    notes=['metadata is not bearer evidence'])
    assert interpret(poisoned)==result, f'{fid}: fixture metadata influenced inference'
    changed=copy.deepcopy(stripped); changed['fixture_id']='UNSEEN-ID'
    changed_result=interpret(changed); changed_result['fixture_id']=fid
    assert changed_result==result, f'{fid}: fixture ID influenced inference'
    return result

junction=grade('SYM-021')
bullets=grade('SYM-022')

# One observed dot has the schematic-junction role.
assert {'raw_symbol:●','geometric_contact:three conductors',
        'macro_dynamics:topology_merge','symbol_meaning:JUNCTION',
        'message:conductors connected at junction'}<=set(junction['claims'])
assert 'symbol_meaning:BULLET' not in junction['claims']
junction_occurrences=junction['interpretation']['occurrences']
assert len(junction_occurrences)==1
assert junction_occurrences[0]['role']=='schematic_junction'
assert junction_occurrences[0]['text']=='●'

# Two list marks retain distinct occurrence identities and one family candidate.
assert {'raw_symbol:●','position:line_prefix','macro_dynamics:list_item_marker',
        'symbol_meaning:BULLET','message:list membership marker'}<=set(bullets['claims'])
assert 'symbol_meaning:JUNCTION' not in bullets['claims']
list_occurrences=bullets['interpretation']['occurrences']
assert len(list_occurrences)==2
assert len({node['id'] for node in list_occurrences})==2
assert len({(node['segment'],node['start'],node['end']) for node in list_occurrences})==2
assert len({node['family_id'] for node in list_occurrences})==1
assert [node['role'] for node in list_occurrences]==['list_item_marker:1','list_item_marker:2']
assert bullets['claims'].count('raw_symbol:●')==1

# Bare and crossed bearer contexts do not borrow a role.
cases=[
    ('BARE-DOT','●'),
    ('LIST-WITH-SCHEMATIC-SHAPE','LIST\nA ──●── B\n    │\n    C'),
    ('SCHEMATIC-WITH-LIST-SHAPE','SCHEMATIC\n● first item\n● second item'),
]
for fixture_id,source in cases:
    bearer={'kind':'static_text','source':source,'completeness':'COMPLETE'}
    result=interpret({'fixture_id':fixture_id,'bearer':bearer})
    assert 'symbol_meaning:JUNCTION' not in result['claims']
    assert 'symbol_meaning:BULLET' not in result['claims']
    assert result['unknowns']==['interpretation:UNRESOLVED']
    assert result['interpretation']['occurrences']==[]
    assert not inspect_result(result,bearer)

# Existing occurrence integrity checks must reject a forged dot span or role ID.
for mutation in ('span','text','id','family'):
    forged=copy.deepcopy(bullets); occurrence=forged['interpretation']['occurrences'][0]
    if mutation=='span': occurrence['start']+=1
    elif mutation=='text': occurrence['text']='○'
    elif mutation=='id': occurrence['id']='occ-forged'
    else: occurrence['family_id']='candidates-999'
    assert inspect_result(forged), f'forged circle occurrence {mutation} accepted'

print('circle family context-bound role, occurrence identity and answer-isolation regressions: PASS')
