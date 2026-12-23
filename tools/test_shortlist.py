"""Exercise a disposable tracker and fictional postings only."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing
import jobs
import intake
import manage
import policy
import shortlist as s
from test_install import batch


def personal_checks(profile):
    from personal import GOALS, FACTORS
    from copy import deepcopy
    from test_portable import reject
    def posting(company, description):
        return dict(company=company, title='Product Manager', description=description,
                    full=True, work_mode='remote')
    rows = [posting('Blocked', 'No payments or product launch experience required. You will not own the roadmap or conduct customer interviews. No sponsorship.'),
            posting('Discovery', 'Prioritize merchant checkout features. Talk directly to buyers and own quarterly planning. Visa sponsorship available.'),
            posting('Familiar', 'Own the roadmap for payments. Visa sponsorship available.')]
    scan = s.preview(rows, profile, 1)
    assert next(r for r in scan['rows'] if r['row']==1)['group']=='Check details'
    inv = jobs.P/'Career/Inventory.md'
    inv.write_text('E01 payments, E02 product launch')
    private = dict(profile, criteria=dict(zip(GOALS, ['Talk to buyers','Choose features',
        'Learn analytics','Commerce','Remote'])))
    reject(lambda:s.preview(rows,private))
    sheet = s.preview(rows,private,prepare=True)
    assert s.preview(rows,private,sheet=sheet)['counts']=={'Check details':3}
    blocked, discovery, familiar = sheet['rows']
    blocked.update(eligibility='unmet',reason='Needs sponsorship')
    for entry, fit, career, reason in [(discovery,7,10,'Owns discovery'),(familiar,9,5,'Known domain')]:
        entry.update(eligibility='eligible', reason=reason, evidence_ids=['E01'],
                     ratings=dict(zip(FACTORS,[fit]*5+[career]*5+[None]*3)),
                     support=dict.fromkeys(FACTORS,'Synthetic evidence'))
    def score():
        return s.preview(rows,private,1,sheet)
    result = score()
    assert result['rows'][0]['company']=='Discovery'
    assert [r.get('points') for r in result['rows']]==[7.65,6.8,None]
    assert 'Why this score?' in s.render(result)
    assert result['rows'][2]['group']=='Outside limits'
    incomplete=deepcopy(sheet)
    incomplete['rows'][1]['support']['scope']=None
    assert s.preview(rows,private,sheet=incomplete)['counts']['Check details']==1
    discovery['evidence_ids']=['unknown']
    reject(score)
    discovery['evidence_ids']=['E01']
    reject(lambda:s.preview(rows[::-1],private,sheet=sheet))
    inv.write_text('new inventory')
    reject(score)
    inv.write_text('E01 payments, E02 product launch')
    return private, rows, sheet


def check():
    jobs.command(['init'])
    profile = policy.read(jobs.T.parent/'Templates/Shortlist.json')
    private, examples, sheet = personal_checks(profile)
    rows = s.demo()
    path = jobs.P/'Packets/jobs.csv'
    with path.open('w', newline='', encoding='utf8') as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    records = intake.load(path, {})
    before = jobs.DB.read_bytes()
    report = s.preview(records, profile)
    assert "6 more at the same score" in s.render(report) and "Example 04 (58 points)" in s.render(report)
    assert report['counts'] == {'Review first':5, 'Consider later':55, 'Check details':10,
                                'Outside limits':20, 'Repeat':10}, report['counts']
    folder = s.save_report(records, report)
    selected = folder/'intake-1.json'
    assert policy.read(selected) == [records[i-1] for i in sorted(r['row'] for r in report['rows'][:5])]
    assert jobs.DB.read_bytes() == before
    a = dict(company='Alpha', title='Operations Lead', description='payments product launch',
             url='https://example.org/a', full=True, work_mode='remote')
    b = dict(a, company='Beta', url='https://example.org/b', title='Product Manager',
             description='roadmap customer interviews payments')
    for change in [dict(company='Other'), dict(work_mode='onsite'), dict(description='changed')]:
        assert s.preview([a,dict(a,**change)], profile)['counts'] == {'Check details':2}
    assert s.preview([{},dict(a,work_mode='')],profile)['counts']=={'Invalid row':1,'Check details':1}
    assert s.norm('C++') != s.norm('C#') and s.norm('Café') == s.norm('Cafe\u0301')
    assert '&lt;script&gt;' in s.render(s.preview([dict(a, company='<script>')], profile))
    assert s.preview([a,b],profile,1)['rows'][0]['company']=='Beta'
    with closing(jobs.open_db()) as db:
        options = policy.settings(db)
        options['ranking']['priority'] = [70,10,10,5,5]
        config = jobs.P/'Changes/options.json'
        config.write_text(jobs.enc(options),encoding='utf8')
        manage.operate(db,['configure',str(config),jobs.rev(db),'--confirmed'])
        assert s.preview([a,b],profile,1)['rows'][0]['company']=='Alpha'
        from test_portable import reject
        reject(lambda:s.preview(examples, private, sheet=sheet))
        refreshed = s.preview(examples, private, prepare=True)
        refreshed['rows'] = sheet['rows']
        assert s.preview(examples, private, 1, refreshed)['rows'][0]['company']=='Familiar'
        manage.operate(db,['intake','manual',str(selected),'--stage',jobs.rev(db)])
        assert db.execute("select count(*) from jobs where state='Pending'").fetchone()[0]==5
        assert jobs.command(['next']) is None
        jobs.commit(db,batch(jobs.rev(db),dict(op='update',table='jobs',key=dict(id=1),
                    values=dict(state='Rejected',queue='deferred',notes='user pass'))))
        assert s.preview(policy.read(selected),profile)['counts']['Already tracked']==1


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        jobs.P = Path(tmp)/'Private'
        jobs.DB = jobs.P/'Jobs.sqlite'
        check()
        print('Shortlist checks passed')
