"""Offline workflow tests. Never use a real account or write to a real tracker."""
import tempfile
from datetime import datetime, timezone, timedelta
from pathlib import Path
import jobs as j, policy
from linkedin_sync import plan, record, sync
from test_install import batch, ins


def reject(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError('Expected refusal')


def test():
    original=j.P,j.DB
    with tempfile.TemporaryDirectory() as tmp:
        j.P=Path(tmp)/'Private'
        j.DB=j.P/'Jobs.sqlite'
        j.init()
        d=j.open_db()
        try:
            run(d)
        finally:
            d.close()
            j.P,j.DB=original


def run(d):
    config=policy.settings(d)
    config['sources']['li']=dict(kind='linkedin',label='owner',enabled=True,
        permission='stage',schedule='off',tested_on='2026-01-01')
    clock=lambda:datetime.now(timezone.utc).isoformat()
    obs=dict(posting_id='111',company='Test Co',title='Designer',saved=True,applied=False)
    x=dict(account='owner',source='li',observed=clock(),applied_checked=True,revision=0,items=[obs])
    reject(plan,d,x)
    ops=[dict(ins('preferences',name=policy.NAME,value=config),confirmed=True),
         ins('companies',id=1,name='Test Co')]
    for n,state in enumerate(['Rejected','Pending','Pending'],1):
        post=str(n)*3
        link='https://www.linkedin.com/jobs/view/'+post
        ops.extend([ins('jobs',id=n,company_id=1,title=['Designer','Editor','Producer'][n-1],
                  state=state,queue='deferred' if n==1 else 'pending',notes='fixture'),
                  ins('job_listings',job_id=n,provider='linkedin.com',external_id=post,
                      url=link,canonical=link,is_primary=1)])
    j.commit(d,batch(0,*ops))
    x.update(revision=1)
    reject(plan,d,dict(x,account='wrong'))
    reject(plan,d,dict(x,items=[obs,obs]))
    reject(plan,d,dict(x,observed=(datetime.now(timezone.utc)-timedelta(hours=1)).isoformat()))
    def action(item):
        return next(iter(plan(d,dict(x,items=[item],complete=False))['items'].values()))['action']
    assert action(obs)=='review'
    assert action(dict(obs,pass_confirmed='true'))=='review'
    obs['pass_confirmed']=True
    assert action(obs)=='unsave'
    assert action(dict(obs,applied=True))=='protect'
    assert action(dict(obs,title='Other'))=='review'
    assert action(dict(obs,posting_id='444'))=='review'
    assert action(dict(obs,saved=False))=='unchanged'
    x.update(complete=True,boundary_rechecked=True,saved_count=1)
    reject(plan,d,dict(x,saved_count=2))
    sync(d,x)
    reject(sync,d,x)
    x.update(revision=2,observed=clock())
    assert plan(d,dict(x,items=[],saved_count=0))['coverage']['missing_review']==['111']
    proposal=plan(d,x)
    proof=dict(account='owner',posting_id='111',action='unsave',permission=True,
        approval_reference='fixture',digest=proposal['digest'],saved=False,applied=False,
        observed=clock(),evidence='Checked item')
    reject(record,d,x,dict(proof,permission=False))
    reject(record,d,x,dict(proof,action='save'))
    record(d,x,proof)
    reject(record,d,x,proof)
    assert d.execute('select state from jobs where id=1').fetchone()[0]=='Rejected'
    j.commit(d,batch(3,ins('applications',id='example',job_id=2),
        ins('application_events',application_id='example',event_type='received',evidence='Receipt',source_type='manual'),
        dict(op='capture',table='application_snapshots',values=dict(application_id='example',origin='historical'))))
    item=dict(obs,title='Editor',posting_id='222',application_id='example')
    x.update(revision=4,observed=clock(),items=[item])
    assert action(dict(item,application_id='wrong'))=='protect'
    assert action(item)=='mark_applied'
    record(d,x,dict(proof,posting_id='222',action='mark_applied',applied=True,
        digest=plan(d,x)['digest'],observed=clock()))
    x.update(revision=5,observed=clock())
    assert action(item)=='protect'
    assert d.execute('select status from application_history').fetchone()[0]=='received'
    assert d.execute('select count(*) from linkedin_history').fetchone()[0]==1
    d.execute('begin')
    try:
        d.execute("update jobs set queue='main',state='Active' where id=3")
        candidate=dict(obs,title='Producer',posting_id='333',saved=False)
        assert action(candidate)=='review'
        assert action(dict(candidate,screened=True))=='save'
    finally:
        d.rollback()
    # Disconnect and keep the old application history without additional prompts.
    config['sources']['li'].update(enabled=False,schedule='off')
    from manage import up
    change=up(d,policy.NAME,config)
    change['confirmed']=True
    j.commit(d,batch(5,change))
    x.update(revision=6,observed=clock())
    reject(plan,d,x)
    reject(sync,d,x)
    reject(record,d,x,proof)
    j.dash(d)
    assert 'LinkedIn readbacks' not in (j.P/'Dashboard.html').read_text()
    assert d.execute('select count(*) from linkedin_history').fetchone()[0]==1
    assert d.execute('select count(*) from applications').fetchone()[0]==1
    print('PASS LinkedIn identity, save, unsave, Applied, stale or partial scans and repeat protection')


if __name__=='__main__':
    test()
