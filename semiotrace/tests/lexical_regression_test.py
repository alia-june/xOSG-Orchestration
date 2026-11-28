"""Lock the inherited corpus boundary and successor engine identity."""
from pathlib import Path
from hashlib import sha256
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from engine import benchmark
from engine.minimal_interpreter import RULE_VERSION

FIXTURES=ROOT/'fixtures'
files=sorted(FIXTURES.glob('*.json'),key=lambda path:path.name)
assert len(files)==94
assert len(list(FIXTURES.glob('sym-*.json')))==38
assert len(list(FIXTURES.glob('wb-*.json')))==44
assert len(list(FIXTURES.glob('nfx-*.json')))==12
rows=[f'{path.name}|{sha256(path.read_bytes()).hexdigest()}' for path in files]
aggregate=sha256('\n'.join(rows).encode('utf-8')).hexdigest()
assert aggregate=='2f20fd2f442783b49dc794f5e2a877a23f1c776273dc2ce5be5b70a56391c95a'
assert RULE_VERSION=='0.2.4'
assert benchmark.ENGINE_LABEL=='semantic-symbol-interpreter/0.2.4'

integration_cases=sorted((ROOT/'integration-fixtures').glob('lexint-*'))
assert len(integration_cases)==8
assert not any(path.name.startswith('lexint-') for path in files)
for case in integration_cases:
    fixture=json.loads((case/'fixture.json').read_text(encoding='utf-8'))
    assert set(fixture).isdisjoint({'expected','forbidden_inferences','required_unknowns'})

print('94-fixture byte boundary, separate integration corpus and v0.2.4 identity: PASS')
