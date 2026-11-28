"""Full 82-fixture integration test for the benchmark module and reports."""
from pathlib import Path
import hashlib
import json
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine import benchmark

production_paths=[ROOT/'engine'/'benchmark-report.json',ROOT/'engine'/'benchmark-report.md']
before={path:hashlib.sha256(path.read_bytes()).hexdigest() for path in production_paths}

# This regression owns the immutable original corpus. Post-assurance NFX
# fixtures have a separate cumulative integration test.
fixtures=sorted(path for path in (ROOT/'fixtures').glob('*.json')
                if not path.stem.startswith('nfx-'))
report=benchmark.build_report(fixtures)

assert report['engine']=='semantic-symbol-interpreter/0.2.4'
assert report['fixture_count']==82
assert report['passed']==82
assert report['failed']==0
assert report['pass_pct']==100.0
assert len(report['results'])==82
assert report['passed']+report['failed']==report['fixture_count']

files=[row['fixture_file'] for row in report['results']]
ids=[row['fixture_id'] for row in report['results']]
assert files==sorted(path.name for path in fixtures)
assert len(files)==len(set(files))==82
assert len(ids)==len(set(ids))==82

required={
    'document_type','fixture_id','fixture_file','pass','missing_required',
    'missing_required_claims','missing_required_provenance',
    'misclassified_required','forbidden_present','missing_required_unknowns',
    'invariant_failures','duplicate_input_values','verification','scores',
    'validator_exit_code',
}
for row in report['results']:
    assert required<=set(row),(row['fixture_id'],sorted(required-set(row)))
    assert row['pass'] is True,row
    assert row['validator_exit_code']==0,row['fixture_id']
    assert row['missing_required']==[],row['fixture_id']
    assert row['missing_required_claims']==[],row['fixture_id']
    assert row['missing_required_provenance']==[],row['fixture_id']
    assert row['misclassified_required']==[],row['fixture_id']
    assert row['forbidden_present']==[],row['fixture_id']
    assert row['missing_required_unknowns']==[],row['fixture_id']
    assert row['invariant_failures']==[],row['fixture_id']
    assert row['verification']['evidence_mode']=='structured_verified',row['fixture_id']
    assert row['verification']['structural_verification']=='PASS',row['fixture_id']

with tempfile.TemporaryDirectory() as td:
    json_path,md_path=benchmark.write_reports(report,td)
    written=json.loads(json_path.read_text(encoding='utf-8'))
    markdown=md_path.read_text(encoding='utf-8')
    assert written==report
    assert 'Fixtures: **82**' in markdown
    assert 'Passed: **82**' in markdown
    assert 'Failed: **0**' in markdown
    assert 'Pass rate: **100.0%**' in markdown
    assert 'No fixture failures recorded.' in markdown
    assert report['engine'] in markdown

assert benchmark.exit_code_for_report(report,False)==0
assert benchmark.exit_code_for_report(report,True)==0

after={path:hashlib.sha256(path.read_bytes()).hexdigest() for path in production_paths}
assert before==after,'temporary corpus benchmark modified production reports'

print('benchmark immutable 82-fixture corpus rows and report agreement: PASS')
