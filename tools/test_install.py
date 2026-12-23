"""All synthetic data stays inside an isolated temporary folder."""
import jobs as j, tempfile,uuid,json,os,sys,shutil,sqlite3,subprocess
from pathlib import Path
def ins(t,**kw):return dict(op='insert',table=t,values=kw)
def batch(r,*op):return dict(rev=r,request_id=str(uuid.uuid4()),reason='test',ops=op)
def main():
 with tempfile.TemporaryDirectory() as tmp:
    j.P=Path(tmp)/'Private';j.DB=j.P/'Jobs.sqlite'
    assert j.command(['init'])['rev']==0
    def send(b):
        f=j.P/'Changes/test.json';f.write_text(json.dumps(b),encoding='utf-8')
        return j.command(['commit',str(f)])
    (j.P/'Career/a.md').write_text('Synthetic')
    review=dict(jd_sha256=j.sha('Example only'),eligibility_id=1,initial=[8]*5,independent=[8]*5,mandatory=[dict(clause='none',evidence='fixture',initial='none',independent='none',final='none')],decision='eligible',match='Direct',reason='Relevant sample',reconciliation='same',problem='test',gap='test',inventory='v1',evidence='fixture',reviewer_findings='fixture')
    b=batch(0,ins('documents',id=8,kind='base',version=1,path='Career/a.md'),ins('bases',family='A',version='v1',doc_id=8,active=1),ins('companies',id=1,name='Example <firm>'),ins('jobs',id=1,title='Editor',company_id=1,notes='Test',state='Active',queue='main',req_id='R-1'),ins('job_listings',job_id=1,url='https://example.org/1',canonical='https://example.org/1',provider='example.org',is_primary=1),ins('job_descriptions',job_id=1,kind='full',body='Example only',as_of='2026-01-01'),ins('eligibility',job_id=1,finding='checked',evidence='test',as_of='2026-01-01'),ins('scores',job_id=1,base='A v1',as_of='2026-01-01',inputs=[8]*13,review=review))
    assert send(b)==send(b) and j.command(['next'])['priority']==8
    assert '&lt;firm&gt;' in (j.P/'Dashboard.html').read_text(encoding='utf-8')
    assert j.command(['search','editor'])
    for stale in [batch(0,ins('companies',name='Old')),batch(1,ins('companies',name='New'),ins('companies',name='New'))]:
        try:send(stale)
        except (ValueError,sqlite3.IntegrityError):pass
        else:raise AssertionError('Invalid update')
    assert len(j.command(['read','SELECT * from companies']))==1
    hold=dict(scope='company',target_id=1,active=True,review_date=None,reason='portal_issue',review_trigger='Verify')
    send(batch(1,ins('preferences',name='hold_v1.company.1',value=hold)))
    assert not j.command(['next']) and len(j.command(['holds'])['jobs'])==1
    send(batch(2,ins('applications',id='A',job_id=1),ins('application_events',application_id='A',event_type='applied',source_type='user',evidence='demo'),dict(op='capture',table='application_snapshots',values=dict(application_id='A',origin='reported'))))
    send(batch(3,ins('application_events',application_id='A',event_type='rejected',source_type='user',evidence='demo')))
    assert j.command(['read','SELECT status FROM application_history'])[0]['status']=='rejected'
    assert j.command(['next']) is None
    assert j.command(['checkpoint'])['rev']==4
    assert j.command(['checkpoint'])['rev']==4
    assert j.command(['init'])['rev']==4
    assert 'rejected' in (j.P/'Dashboard.html').read_text(encoding='utf-8')
    f=j.P/'Applications/sample.txt';f.write_text('sample')
    h=j.sha(f.read_bytes());stamp=j.now()
    src={'draft_sha256':'d'*64,'size_pt':10.5}
    ids=dict(job_id=2,run_id='sample-run',base_version='v1',family='Sample',called_at=stamp,summary='test only',**src)
    a=dict(job_id=2,shown_at=stamp,approved_at=stamp,user_evidence='fixture')
    send(batch(4,ins('jobs',id=2,title='Planner',company_id=1,notes='Example',state='Pending',queue='pending',req_id='R-2'),
        ins('job_listings',job_id=2,url='https://example.org/2',canonical='https://example.org/2',provider='example.org',is_primary=1),
        ins('documents',id=1,kind='resume',version=1,path='Applications/sample.txt'),
        ins('resume_agent_calls',agent='writer',step=1,result='DRAFT',call_id='writer-test',**ids),
        ins('resume_agent_calls',agent='reviewer',step=2,result='PASS',call_id='review-test',**ids),
        ins('approvals',id=1,action='content',payload=src,**a),
        ins('approvals',id=2,action='submit',payload=dict(destination='https://example.org/2',attachment_digests=[h],content_approval_id=1,**src),**a)))
    assert len(j.command(['holds'])['jobs'])==1
    send(batch(5,dict(op='update',table='preferences',key=dict(name='hold_v1.company.1'),values=dict(value={**hold,'active':False})),dict(op='update',table='jobs',key=dict(id=2),values=dict(state='Pending',queue='pending'))))
    ack=dict(op='update',table='approvals',key=dict(id=2),values=dict(used_at=j.now()))
    sendops=[ins('applications',id='B',job_id=2,base_sent='Sample v1',original_link='https://example.org/2'),ins('application_events',application_id='B',event_type='applied',source_type='fixture',evidence='test'),ins('application_documents',application_id='B',doc_id=1,usage='sent'),dict(op='capture',table='application_snapshots',values=dict(application_id='B',origin='submission',approval_id=2,review_call_id='review-test'))]
    try:send(batch(6,*sendops))
    except ValueError as e:assert 'approval' in str(e)
    else:raise AssertionError('Accepted an unused approval')
    assert send(batch(6,ack,*sendops))['rev']==7
    assert j.command(['checkpoint'])['rev']==7
    print('PASS: separate approvals, review version, document reference, company holds on new jobs and frozen evidence.')
    print('PASS: initialization, revision conflicts, rollback, receipts, search, scoring, holds, evidence, outcomes, backup readback and dashboard.')
if __name__=='__main__':main()
