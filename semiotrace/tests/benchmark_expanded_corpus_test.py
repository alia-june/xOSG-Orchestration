"""Expanded 94-fixture integration agrees with the locked diagnostic baseline."""
from pathlib import Path
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine import benchmark

fixtures=sorted((ROOT/'fixtures').glob('*.json'))
original=[path for path in fixtures if not path.stem.startswith('nfx-')]
new=[path for path in fixtures if path.stem.startswith('nfx-')]
assert len(original)==82 and len(new)==12 and len(fixtures)==94

report=benchmark.build_report(fixtures)
assert report['fixture_count']==94
assert len(report['results'])==94
assert len({row['fixture_id'] for row in report['results']})==94
assert len({row['fixture_file'] for row in report['results']})==94

by_id={row['fixture_id']:row for row in report['results']}
original_ids={json.loads(path.read_text(encoding='utf-8'))['fixture_id'] for path in original}
new_ids={f'NFX-{number:03d}' for number in range(1,13)}
assert set(by_id)==original_ids|new_ids
assert all(by_id[fid]['pass'] is True for fid in original_ids)
assert sum(by_id[fid]['pass'] is True for fid in original_ids)==82

baseline=json.loads((ROOT/'validation'/'new-fixture-baseline.json').read_text(encoding='utf-8'))
locked=baseline['new_fixture_baseline']
actual_new=[row for row in report['results'] if row['fixture_id'] in new_ids]
assert locked['fixture_count']==12 and locked['passed']==0 and locked['failed']==12
assert actual_new==locked['results']
assert all(row['pass'] is False for row in actual_new)
assert all(row['failure_stage']=='grading' for row in actual_new)
assert all(row['failure_kind']=='semantic_failure' for row in actual_new)

markdown=(ROOT/'validation'/'new-fixture-baseline.md').read_text(encoding='utf-8')
assert 'Original corpus: **82/82 PASS**' in markdown
assert 'New fixtures: **0/12 PASS**' in markdown
assert 'Expectations were locked before this run.' in markdown

print('expanded 94-fixture identities and locked 0/12 diagnostic baseline: PASS')
