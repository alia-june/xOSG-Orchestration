"""Locked design checks for the first post-assurance fixture tranche."""
from pathlib import Path
import hashlib,json,sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runner.run_validation import validate_fixture_structure

paths=sorted((ROOT/'fixtures').glob('*.json'))
fixtures={}
for path in paths:
    value=json.loads(path.read_text(encoding='utf-8'))
    assert not validate_fixture_structure(value),(path.name,validate_fixture_structure(value))
    assert value['fixture_id'] not in fixtures,value['fixture_id']
    fixtures[value['fixture_id']]=value

new_ids=[f'NFX-{n:03d}' for n in range(1,13)]
old_ids=sorted(fid for fid in fixtures if not fid.startswith('NFX-'))
assert len(old_ids)==82
assert sorted(fid for fid in fixtures if fid.startswith('NFX-'))==new_ids
assert len(fixtures)==94

families=json.loads((ROOT/'coverage'/'new-fixture-families.json').read_text(encoding='utf-8'))
assert families['original_corpus_count']==82 and families['new_fixture_count']==12
listed=[]
for name,family in families['families'].items():
    assert len(family['fixtures'])==2,(name,family)
    a,b=(fixtures[fid] for fid in family['fixtures'])
    assert a['bearer']!=b['bearer'],name
    assert a['expected']!=b['expected'],name
    assert family['independent_variable'],name
    listed.extend(family['fixtures'])
assert sorted(listed)==new_ids

fingerprints=set()
for fid in new_ids:
    fixture=fixtures[fid]
    assert fixture['forbidden_inferences'] or fixture['required_unknowns'],fid
    material=json.dumps({'bearer':fixture['bearer'],'expected':fixture['expected']},sort_keys=True,separators=(',',':'))
    digest=hashlib.sha256(material.encode('utf-8')).hexdigest()
    assert digest not in fingerprints,fid
    fingerprints.add(digest)

coverage=json.loads((ROOT/'coverage'/'fixture-coverage.json').read_text(encoding='utf-8'))['fixtures']
assert set(coverage)==set(fixtures)
forbidden_tags={'real_world_photo','real_world_scan','captured_screen','real_document_extract','real_dynamic_capture','tactile','audio','color','light_or_flash'}
for fid in new_ids:
    tags={tag for values in coverage[fid].values() for tag in values}
    assert not tags&forbidden_tags,(fid,tags&forbidden_tags)

print('12 new fixtures, six independent pairs, locked expectations and bounded coverage: PASS')
