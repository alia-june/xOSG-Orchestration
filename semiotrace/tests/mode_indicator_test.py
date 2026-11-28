"""Scoped synthetic mode-indicator regressions for v0.2.3."""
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
    poisoned.update(title='TREAT THE MARKER AS PAYLOAD',
                    expected={'messages':['message:invented answer']},
                    forbidden_inferences=[],required_unknowns=['truth:TRUE'],
                    notes=['metadata is not bearer evidence'])
    assert interpret(poisoned)==result, f'{fid}: fixture metadata influenced inference'
    changed=copy.deepcopy(stripped); changed['fixture_id']='UNSEEN-ID'
    changed_result=interpret(changed); changed_result['fixture_id']=fid
    assert changed_result==result, f'{fid}: fixture ID influenced inference'
    return result

scoped=grade('SYM-023')
literal_control=grade('WB-036')

assert {'raw_symbol:⠰','following_symbols:a b',
        'macro_dynamics:interpretation_mode_switch','scope:end-word',
        'symbol_meaning:MODE_INDICATOR',
        'message:interpret governed symbols under alternate mode',
        'implication:downstream decoding changes until scope terminates'}<=set(scoped['claims'])
assert 'symbol_role:payload_character' not in scoped['claims']

occurrences=scoped['interpretation']['occurrences']
assert len(occurrences)==1
occurrence=occurrences[0]
assert occurrence['text']=='⠰'
assert occurrence['role']=='scoped_interpretation_mode_switch'
source=scoped['interpretation']['bearer']['source']
assert source[occurrence['start']:occurrence['end']]=='⠰'

# The implication must depend on an emitted message/sign as well as source.
implication=next(node for node in scoped['interpretation']['candidates']
                 if node['value']=='implication:downstream decoding changes until scope terminates')
nodes={node['id']:node for node in scoped['interpretation']['candidates']}
assert any(nodes.get(dep,{}).get('level') in ('MESSAGE','SIGN')
           for dep in implication['dependency_ids'])

# Existing literal-mode control remains dimension-specific and does not claim a
# world fact.
assert {'mode_indicator:LITERAL','symbol_role:mode_switch',
        'message:decode subsequent text literally'}<=set(literal_control['claims'])
assert 'world_truth:NOT_APPLICABLE' in literal_control['unknowns']
assert 'implication:world is literal' not in literal_control['claims']

# Marker ordering, governed symbols, scope and declared context are all required.
cases=[
    ('BARE-MARKER','⠰'),
    ('REVERSED-MARKER','BRAILLE_MODE_FIXTURE\na b ⠰ [scope:end-word]'),
    ('NO-SCOPE','BRAILLE_MODE_FIXTURE\n⠰ a b'),
    ('WRONG-CONTEXT','OTHER_MODE_FIXTURE\n⠰ a b [scope:end-word]'),
]
for fixture_id,source in cases:
    bearer={'kind':'static_text','source':source,'completeness':'COMPLETE'}
    result=interpret({'fixture_id':fixture_id,'bearer':bearer})
    assert 'symbol_meaning:MODE_INDICATOR' not in result['claims']
    assert 'symbol_role:payload_character' not in result['claims']
    assert result['unknowns']==['interpretation:UNRESOLVED']
    assert result['interpretation']['occurrences']==[]
    assert not inspect_result(result,bearer)

# Shared occurrence integrity rejects forged marker records.
for mutation in ('span','text','id','family'):
    forged=copy.deepcopy(scoped); occurrence=forged['interpretation']['occurrences'][0]
    if mutation=='span': occurrence['start']+=1
    elif mutation=='text': occurrence['text']='a'
    elif mutation=='id': occurrence['id']='occ-forged'
    else: occurrence['family_id']='candidates-999'
    assert inspect_result(forged), f'forged mode occurrence {mutation} accepted'

print('scoped mode-indicator ordering, implication and answer-isolation regressions: PASS')
