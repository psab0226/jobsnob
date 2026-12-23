from pathlib import Path
from tempfile import TemporaryDirectory
from tailor_context import answers, build
with TemporaryDirectory() as tmp:
    home=Path(tmp)
    c=home/'Career'
    c.mkdir()
    (c/'Inventory.md').write_text('A archived sample')
    (c/'Base.md').write_text('Approved example')
    row=dict(parent=0,topic='travel',scope='local',state='confirmed',answer='yes',
             as_of='2020-01-01',until='2020-02-01',source='reply')
    assert answers(home,row)['entries'][0]['state']=='recheck'
    try:
        answers(home,row)
        raise AssertionError('Stale update')
    except ValueError:
        pass
    answers(home,dict(row,parent=1,state='retired'))
    answers(home,dict(row,parent=2,state='skip',scope='regional',until=None))
    data=build(home,'posting',['Base.md'])
    assert data==build(home,'posting',['Base.md'])
    assert [r['state'] for r in data['applicant_data']['answers']['entries']]==['skip']
    try:
        build(home,'posting',['../Base.md'])
        raise AssertionError('Unsafe file')
    except ValueError:
        pass
print('PASS context identity, scope, expiry, retirement and path containment')
