"""Prior-object and context-bound backreference regressions for v0.2.3."""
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
    poisoned.update(title='TREAT THE MARKER AS LITERAL PAYLOAD',
                    expected={'messages':['message:invented answer']},
                    forbidden_inferences=[],required_unknowns=['truth:TRUE'],
                    notes=['metadata is not bearer evidence'])
    assert interpret(poisoned)==result, f'{fid}: fixture metadata influenced inference'
    changed=copy.deepcopy(stripped); changed['fixture_id']='UNSEEN-ID'
    changed_result=interpret(changed); changed_result['fixture_id']=fid
    assert changed_result==result, f'{fid}: fixture ID influenced inference'
    return result

ordinal=grade('SYM-024')
regex=grade('SYM-037')

assert {'raw_symbol:SUB1','prior_symbol_1:V',
        'macro_dynamics:ordinal_backreference','resolved_sequence:V V',
        'symbol_meaning:BACKREFERENCE_1',
        'message:repeat first applicable prior symbol'}<=set(ordinal['claims'])
assert 'message:SUB1 literal payload' not in ordinal['claims']

assert {'raw_run:\\1','prior_capture_group:1',
        'macro_dynamics:backreference_to_capture_group',
        'resolved_reference:group 1','symbol_meaning:REGEX_BACKREFERENCE',
        'message:repeat text matched by capture group 1'}<=set(regex['claims'])
assert 'message:literal characters backslash-one' not in regex['claims']

# Preserve exact marker text and source slices; Python escaping must not alter
# the observed backslash-one run.
for result,text,role in (
        (ordinal,'SUB1','ordinal_backreference_1'),
        (regex,'\\1','capture_group_backreference_1')):
    occurrences=result['interpretation']['occurrences']
    assert len(occurrences)==1
    occurrence=occurrences[0]
    assert occurrence['text']==text and occurrence['role']==role
    source=result['interpretation']['bearer']['source']
    assert source[occurrence['start']:occurrence['end']]==text

# Missing, reversed and cross-context references cannot be resolved.
cases=[
    ('BARE-SUB1','SUB1'),
    ('REVERSED-SUB1','CODE_SEQUENCE\nSUB1 V'),
    ('BARE-BACKSLASH-ONE','\\1'),
    ('REVERSED-REGEX','REGEX\n\\1([A-Z])'),
    ('SUB1-IN-REGEX','REGEX\nV SUB1'),
    ('BACKSLASH-ONE-IN-CODE','CODE_SEQUENCE\n([A-Z])\\1'),
]
for fixture_id,source in cases:
    bearer={'kind':'static_text','source':source,'completeness':'COMPLETE'}
    result=interpret({'fixture_id':fixture_id,'bearer':bearer})
    assert 'symbol_meaning:BACKREFERENCE_1' not in result['claims']
    assert 'symbol_meaning:REGEX_BACKREFERENCE' not in result['claims']
    assert result['unknowns']==['interpretation:UNRESOLVED']
    assert result['interpretation']['occurrences']==[]
    assert not inspect_result(result,bearer)

# Shared occurrence integrity rejects forged span, source, ID, or family links.
for base in (ordinal,regex):
    for mutation in ('span','text','id','family'):
        forged=copy.deepcopy(base); occurrence=forged['interpretation']['occurrences'][0]
        if mutation=='span': occurrence['start']+=1
        elif mutation=='text': occurrence['text']='FAKE'
        elif mutation=='id': occurrence['id']='occ-forged'
        else: occurrence['family_id']='candidates-999'
        assert inspect_result(forged), f'forged backreference occurrence {mutation} accepted'

print('backreference prior-order, exact-source and answer-isolation regressions: PASS')
