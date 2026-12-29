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
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tests'))
    from test_application_gates import fixture
    import application_gates as g
    from resume import measure,process,read,ROOT
    draft=read(ROOT/'Templates/Resume.json')
    source=j.P/'Packets'/'fixture.json';source.write_text(json.dumps(draft),encoding='utf8')
    f=j.P/'Applications/sample.pdf';measured=measure(draft)
    src={'draft_sha256':measured['draft_sha256'],'size_pt':measured['suggested_size']}
    process('generate',draft,f,src['draft_sha256'],src['size_pt'])
    h=j.sha(f.read_bytes());stamp=j.now()
    run='sample-run';job=2
    ids=dict(job_id=job,run_id=run,base_version='v1',family='A',called_at=stamp,summary='test only',**src)
    a=dict(job_id=job,shown_at=stamp)
    payloads=fixture(motivation_required=False,salary_required=False,job=str(job),run=run,eligibility_ref="2")
    payloads['screening'].update(jd_sha256=j.sha('Example only'),base_sha256=j.sha(b'Synthetic'))
    for stage in ('eligibility_review','jd_review','company_research'):
        payloads[stage].update(jd_sha256=payloads['screening']['jd_sha256'],base_sha256=payloads['screening']['base_sha256'])
    payloads['form']['destination']='https://example.org/2'
    payloads['company_research']['form_sha256']=g.digest(payloads['form'])
    for stage in ('research_presented','compensation'):
        payloads[stage]['research_sha256']=g.digest(payloads['company_research'])
    send(batch(4,dict(op='update',table='preferences',key=dict(name='hold_v1.company.1'),values=dict(value={**hold,'active':False})),
        ins('jobs',id=job,title='Planner',company_id=1,notes='Example',state='Active',queue='main',req_id='R-2'),
        ins('job_listings',job_id=job,url='https://example.org/2',canonical='https://example.org/2',provider='example.org',is_primary=1),
        ins('job_descriptions',id=2,job_id=job,kind='full',body='Example only',as_of='2026-01-01'),
        ins('eligibility',id=2,job_id=job,finding='eligible',evidence=j.enc({'research_sha256':g.digest(payloads['eligibility_review'])}),as_of='2026-01-01'),
        ins('scores',id=2,job_id=job,base='A v1',as_of='2026-01-01',inputs=[8]*13,review={**review,'eligibility_id':2,'jd_review_sha256':g.digest(payloads['jd_review'])}),
        ins('documents',id=1,kind='resume',version=1,path='Applications/sample.pdf')))
    for k in ('draft','review','content_presented','content_approved','pdf_verified'):payloads[k].update(src)
    payloads['draft']['dispatch_ref']='writer-test';payloads['review']['dispatch_ref']='review-test'
    payloads['pdf_verified']['attachment_digests']=[h];payloads['pdf_verified']['verification_ref']='Packets/fixture.json'
    preview=payloads['submission_presented']['preview']
    preview.update(src,destination='https://example.org/2',attachment_digests=[h],attachments=[dict(name='sample.pdf',version=1,sha256=h)],gate_run=run,content_approval_id=1)
    for k in ('submission_approved','submission_started','submission_confirmed'):payloads[k]['preview_sha256']=g.digest(preview)
    payloads['recorded']['application_id']='B'
    def advance(stage):
        return dict(op='application_gate',job_id=job,run_id=run,stage=stage,evidence=payloads[stage])
    def tx(*ops):
        return send(batch(j.command(['check'])['rev'],*ops))
    def refused(*ops,message=None):
        before=j.command(['check'])['rev']
        try:tx(*ops)
        except (ValueError,sqlite3.IntegrityError,RuntimeError) as err:
            if message:assert message.casefold() in str(err).casefold(),str(err)
        else:raise AssertionError('Skipped mandatory gate')
        assert j.command(['check'])['rev']==before
    writer=ins('resume_agent_calls',agent='writer',step=1,result='DRAFT',call_id='writer-test',**ids)
    reviewer=ins('resume_agent_calls',agent='reviewer',step=2,result='PASS',call_id='review-test',**ids)
    refused(writer)
    tx(dict(op='application_gate',job_id=job,run_id=run,stage='start'))
    for stage in g.STAGES[:g.STAGES.index('draft')]:
        refused(writer)
        tx(advance(stage))
    refused(reviewer)
    tx(writer,advance('draft'),reviewer,advance('review'),advance('content_presented'))
    refused(ins('approvals',id=1,action='content',payload={**src,'gate_run':run},approved_at=stamp,user_evidence='fixture',**a))
    submit_approval=ins('approvals',id=2,action='submit',payload=preview,approved_at=stamp,user_evidence=payloads['submission_approved']['user_ref'],**a)
    ack=dict(op='update',table='approvals',key=dict(id=2),values=dict(used_at=j.now()))
    sendops=[ins('applications',id='B',job_id=job,base_sent='A v1',original_link='https://example.org/2'),ins('application_events',application_id='B',event_type='applied',source_type='fixture',evidence=payloads['submission_confirmed']['receipt_ref']),ins('application_documents',application_id='B',doc_id=1,usage='sent'),dict(op='capture',table='application_snapshots',values=dict(application_id='B',origin='submission',approval_id=2,review_call_id='review-test',jd_id=2,score_id=2,eligibility_id=2))]
    # A content acknowledgement in the ordered journal does not replace the required
    # actual content approval record. The attempted full transaction must roll back.
    refused(advance('content_approved'),advance('pdf_verified'),advance('submission_presented'),advance('submission_approved'),submit_approval,advance('submission_started'),advance('submission_confirmed'),ack,*sendops,message='content approval')
    tx(advance('content_approved'),ins('approvals',id=1,action='content',payload={**src,'gate_run':run},approved_at=stamp,user_evidence=payloads['content_approved']['user_ref'],**a))
    # File registration and a PDF header alone prove nothing about the document.
    fake=j.P/'Applications/fake.pdf';fake.write_bytes(b'%PDF-not-a-pdf')
    fake_stage=advance('pdf_verified');fake_stage['evidence']={**fake_stage['evidence'],'attachment_digests':[j.sha(fake.read_bytes())]}
    refused(ins('documents',id=9,kind='resume',version=1,path='Applications/fake.pdf'),fake_stage,message='Failed to open file')
    refused(ins('approvals',id=2,action='submit',payload=preview,approved_at=stamp,user_evidence='fixture',**a))
    tx(advance('pdf_verified'),advance('submission_presented'),advance('submission_approved'),submit_approval)
    refused(ack,*sendops)
    # A frozen PASS cannot be silently replaced and an opening closed before
    # dispatch cannot be used to complete the managed workflow.
    refused(ins('resume_agent_calls',agent='reviewer',step=3,result='REJECT',tags='changed',call_id='new-reject',**ids),message='Reviewed draft frozen')
    refused(dict(op='update',table='jobs',key=dict(id=job),values=dict(state='Closed',queue='deferred')),advance('submission_started'),message='Job is not currently active')
    # The durable dispatch claim is required before receipt confirmation. A matching
    # second approval row or another claim cannot authorize a duplicate transmission.
    duplicate={**submit_approval,'values':{**submit_approval['values'],'id':3}}
    refused(duplicate,message='Duplicate approval for gate run')
    refused(advance('submission_confirmed'),message='Next mandatory gate: submission_started')
    assert 'submission_started' not in j.command(['gate',str(job),run,'submission_approved'])['completed']
    tx(advance('submission_started'))
    refused(advance('submission_started'),message='Next mandatory gate: submission_confirmed')
    refused(duplicate,message='Duplicate approval for gate run')
    refused(ack,message='Mandatory gate pending: submission_confirmed')
    try:j.command(['gate',str(job),run,'submission_approved'])
    except ValueError as err:assert 'Submission already started' in str(err),str(err)
    else:raise AssertionError('An uncertain started submission permits a retry')
    tx(advance('submission_confirmed'))
    refused(ack,duplicate,message='Duplicate approval for gate run')
    refused(*sendops)
    # Required resume identity and exact Applied receipt cannot be bypassed by
    # omitting base_sent or substituting an unrelated application outcome.
    no_base={**sendops[0],'values':{k:v for k,v in sendops[0]['values'].items() if k!='base_sent'}}
    refused(ack,no_base,*sendops[1:],message='Required resume version missing')
    rejection={**sendops[1],'values':{**sendops[1]['values'],'event_type':'rejected','evidence':''}}
    refused(ack,sendops[0],rejection,*sendops[2:],message='Missing exact submission receipt event')
    tx(ack,*sendops)
    tx(advance('recorded'))
    assert j.command(['checkpoint'])['rev']>7
    print('PASS: separate approvals, review version, document reference, company holds on new jobs and frozen evidence.')
    print('PASS: initialization, revision conflicts, rollback, receipts, search, scoring, holds, evidence, outcomes, backup readback and dashboard.')
if __name__=='__main__':main()
