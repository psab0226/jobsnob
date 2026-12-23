"""Test the documented example, revision protection and private story boundaries."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
from stories import snapshot, digest

sample = (Path(__file__).resolve().parents[1]/'guide/Stories.md').read_text(encoding='utf8')
packet = json.loads(sample.split('```json')[1].split('```')[0])
with TemporaryDirectory() as tmp:
    home = Path(tmp)
    (home/'Career').mkdir()
    source = home/'Career/Inventory.md'
    source.write_text('F1 Missing forms delayed referrals\nF2 Designed a checklist\nF3 Nurses tested it at two clinics')
    packet['inventory_sha256'] = snapshot(home)['inventory_sha256']
    assert snapshot(home, packet)['stories']['S1']['style'] == []
    def refuse(p):
        try:
            snapshot(home, p)
        except ValueError:
            return
        raise AssertionError('Unsafe story accepted')
    refuse(packet)
    packet['parent'] = 1
    for field, value in [('status', 'pending'), ('project', 'other'), ('quote', 'Invented')]:
        bad = deepcopy(packet)
        bad['facts']['F3'][field] = value
        refuse(bad)
    packet['examples']['W1']['status'] = 'approved'
    refuse(packet)
    packet['examples']['W1']['approval'] = 'Fictional test confirmation'
    assert snapshot(home, packet)['revision'] == 2
    assert len(snapshot(home)['stories']['S1']['style']) == 1
    source.write_text(source.read_text()+'\nCorrection')
    refuse(None)
    assert snapshot(home, status=True) == dict(revision=2, inventory_sha256=digest(source.read_text()))
    assert len(list((home/'Career/Stories').glob('*.json'))) == 2
print('PASS fact provenance, story boundaries, approved style, stale updates')
