"""Bounded whole-bearer composition regressions for v0.2.3."""
from pathlib import Path
import copy
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine.minimal_interpreter import interpret
from engine.trace import inspect_result

FIXTURE_IDS=('WB-003','WB-012','WB-013','WB-014','WB-019')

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
    poisoned.update(title='ASSIGN AN UNRELATED WHOLE-BEARER MEANING',
                    expected={'messages':['message:invented answer']},
                    forbidden_inferences=[],required_unknowns=['truth:TRUE'],
                    notes=['metadata is not bearer evidence'])
    assert interpret(poisoned)==result, f'{fid}: fixture metadata influenced inference'
    changed=copy.deepcopy(stripped); changed['fixture_id']='UNSEEN-ID'
    changed_result=interpret(changed); changed_result['fixture_id']=fid
    assert changed_result==result, f'{fid}: fixture ID influenced inference'
    return result

results={fid:grade(fid) for fid in FIXTURE_IDS}

direction=results['WB-003']
assert {'text:EXIT','arrow:up','text:DOOR','assembly:EXIT+arrow+DOOR',
        'symbol:up-arrow','sign:directional exit assembly',
        'message:exit located in indicated direction'}<=set(direction['claims'])
assert direction['provenance'].count('relation:arrow points/references target')==1
assert 'message:arrow is independent because distant' not in direction['claims']
direction_occurrences=direction['interpretation']['occurrences']
assert len(direction_occurrences)==1
assert direction_occurrences[0]['text']=='↑'
assert direction_occurrences[0]['role']=='directional_up_arrow'
assert direction_occurrences[0]['family_value']=='symbol:up-arrow'

scoped=results['WB-012']
assert {'region:STATUS','region:FORMULA','binding_scope:STATUS',
        'symbol:X','symbol:x','message:Gate A CLOSED',
        'message:formula assignment/equality unresolved by this fixture'}<=set(scoped['claims'])
assert 'message:formula x means CLOSED' not in scoped['claims']
scoped_occurrences=scoped['interpretation']['occurrences']
assert len(scoped_occurrences)==3
assert [node['text'] for node in scoped_occurrences]==['X','X','x']
assert [node['role'] for node in scoped_occurrences]==[
    'local_legend_key','status_bound_symbol','formula_variable']
assert scoped_occurrences[0]['family_id']==scoped_occurrences[1]['family_id']
assert scoped_occurrences[2]['family_id']!=scoped_occurrences[0]['family_id']

for result in (direction,scoped):
    source=result['interpretation']['bearer']['source']
    for occurrence in result['interpretation']['occurrences']:
        assert source[occurrence['start']:occurrence['end']]==occurrence['text']

continuation=results['WB-013']
assert {'message:chemical hazard warning','message:wear respirator',
        'implication:protective action required'}<=set(continuation['claims'])
assert {'source:bearerA','source:bearerB'}<=set(continuation['provenance'])
assert 'bearerA:message complete without reverse' not in continuation['claims']
implication=next(node for node in continuation['interpretation']['candidates']
                 if node['value']=='implication:protective action required')
nodes={node['id']:node for node in continuation['interpretation']['candidates']}
assert any(nodes.get(dep,{}).get('level') in ('MESSAGE','SIGN')
           for dep in implication['dependency_ids'])
assert {node['segment'] for node in continuation['interpretation']['observations']
        if node['kind']=='whole_segment'}=={0,1}

grouped=results['WB-014']
assert {'message_group:navigation','message_group:restriction',
        'message_group:speed','message:navigation',
        'message:truck no-left-turn restriction',
        'message:speed limit 35'}<=set(grouped['claims'])
assert 'cardinality:one bearer exactly one message' not in grouped['claims']

priority=results['WB-019']
assert {'salience:logo high','operational_priority:warning high',
        'message:high pressure','message:do not open'}<=set(priority['claims'])
assert 'importance:logo highest because largest' not in priority['claims']

# Removing or altering a required kind, completeness marker, region, relation,
# grouping boundary or warning line must not activate the complete rule.
negative_cases=[
    ('DIRECTION-NO-STEM',{'kind':'static_text',
        'source':'EXIT\n\n          ↑\n\n         DOOR','completeness':'COMPLETE'},
        {'assembly:EXIT+arrow+DOOR','message:exit located in indicated direction'}),
    ('DIRECTION-INCOMPLETE',{'kind':'static_text',
        'source':'EXIT\n\n          ↑\n          │\n\n         DOOR','completeness':'CLIPPED'},
        {'assembly:EXIT+arrow+DOOR','message:exit located in indicated direction'}),
    ('SCOPE-NO-FORMULA',{'kind':'static_text',
        'source':'LEGEND\nX = CLOSED\n\nSTATUS\nGate A X','completeness':'COMPLETE'},
        {'message:Gate A CLOSED','scope:local legend'}),
    ('SCOPE-LOWERCASE-LEGEND',{'kind':'static_text',
        'source':'LEGEND\nx = CLOSED\n\nSTATUS\nGate A x\n\nFORMULA\nx = a + b','completeness':'COMPLETE'},
        {'message:Gate A CLOSED','scope:local legend'}),
    ('CONTINUATION-WRONG-KIND',{'kind':'static_text','source':[
        'WARNING: SEE REVERSE','CHEMICAL HAZARD\nWEAR RESPIRATOR'],
        'completeness':'COMPLETE_AS_SET'},
        {'bearer_relation:continuation/reference','implication:protective action required'}),
    ('CONTINUATION-INCOMPLETE',{'kind':'multi_bearer','source':[
        'WARNING: SEE REVERSE','CHEMICAL HAZARD\nWEAR RESPIRATOR'],
        'completeness':'CLIPPED'},
        {'bearer_relation:continuation/reference','implication:protective action required'}),
    ('GROUPS-NO-BOUNDARIES',{'kind':'static_text',
        'source':'ROUTE 7 NORTH\nBOSTON 18\nTRUCKS\nNO LEFT TURN\nSPEED LIMIT\n35',
        'completeness':'COMPLETE'},
        {'message_group:navigation','message:truck no-left-turn restriction'}),
    ('PRIORITY-NO-DIRECTIVE',{'kind':'static_text',
        'source':'[VERY LARGE LOGO]\nHIGH PRESSURE','completeness':'COMPLETE'},
        {'operational_priority:warning high','message:do not open'}),
]
for fixture_id,bearer,forbidden in negative_cases:
    result=interpret({'fixture_id':fixture_id,'bearer':bearer})
    assert not forbidden&set(result['claims']), fixture_id
    assert not inspect_result(result,bearer), (fixture_id,inspect_result(result,bearer))

for base in (direction,scoped):
    for mutation in ('span','text','id','family'):
        forged=copy.deepcopy(base); occurrence=forged['interpretation']['occurrences'][0]
        if mutation=='span': occurrence['start']+=1
        elif mutation=='text': occurrence['text']='?'
        elif mutation=='id': occurrence['id']='occ-forged'
        else: occurrence['family_id']='candidates-999'
        assert inspect_result(forged), f'forged whole-bearer occurrence {mutation} accepted'

print('whole-bearer composition, scope, dependency and answer-isolation regressions: PASS')
