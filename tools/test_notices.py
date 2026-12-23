"""Isolated notification checks. No real application data or external websites."""
import tempfile,uuid,json,threading,http.client,os
from pathlib import Path
from urllib.parse import urlsplit,urlencode
import jobs as j,notices,inbox
from test_install import ins,batch
def main():
 with tempfile.TemporaryDirectory() as tmp:
    j.P=Path(tmp)/'Private';j.DB=j.P/'Jobs.sqlite'
    j.command(['init'])
    state=lambda:j.command(['notices'])
    def send(*ops):
        b=batch(state()['rev'],*ops)
        path=j.P/'Changes'/'test.json';path.write_text(json.dumps(b))
        receipt=j.command(['commit',str(path)])
        assert receipt==j.command(['commit',str(path)])
        return receipt['notifications']['new']
    def post(i,title='Test',state='Pending'):
        u='https://example.org/'+str(i)
        return [ins('jobs',id=i,title=title,company_id=1,notes='Sample',state=state,queue='pending',req_id=str(i)),ins('job_listings',job_id=i,url=u,canonical=u,provider='example.org',is_primary=1)]
    def event(k):return ins('application_events',application_id='A',event_type=k,source_type='demo',evidence='test')
    send(ins('companies',id=1,name='Example & Company'),*post(1))
    send(ins('applications',id='A',job_id=1,original_link='https://example.org/first'),event('applied'),dict(op='capture',table='application_snapshots',values=dict(application_id='A',origin='reported')))
    send(event('received'));send(event('rejected'));send(event('note'))
    assert len(state()['items'])==3
    assert {n['kind'] for n in state()['items']}=={'applied','received','rejected'}
    send(ins('favorites',company_id=1))
    added=send(*post(2))
    assert len(added)==2
    repost=next(n for n in state()['items'] if n['kind']=='repost')
    assert repost['prior']=='https://example.org/first' and repost['url'].endswith('/2')
    assert state()['summary']['unread']==5
    send(*post(3,'Second'))
    rule=dict(scope='role',target_id=3,active=True,reason='portal_issue',review_trigger='Try after maintenance',review_date='2001-01-01')
    key='hold_v1.role.3'
    initial=send(ins('preferences',name=key,value=rule))[0]
    due=initial+':due'
    assert state()['summary']['due']==[due]
    revision=state()['rev']
    if os.environ.get('JOB_APPS_TEST_HTTP')=='1':
        srv,url=inbox.server(j.command,j.open_db,j.validate)
        t=threading.Thread(target=srv.serve_forever,daemon=True);t.start()
        try:
            u=urlsplit(url)
            def browse(verb,origin=None):
                c=http.client.HTTPConnection(u.hostname,u.port,timeout=4)
                payload=urlencode(dict(alert=initial,rev=revision,action='read'))
                c.request(verb,u.path,body=payload if verb=='POST' else None,headers={'Origin':origin or 'http://'+u.netloc,'Content-Type':'application/x-www-form-urlencoded'})
                x=c.getresponse();data=x.read().decode();c.close()
                if verb=='GET':assert 'Request review' in data and 'Keep on hold' in data and 'Earlier posting' in data
                return x.status
            assert browse('GET')==200 and state()['rev']==revision
            assert browse('POST','https://example.org')==403
            assert browse('POST')==303 and browse('POST')==409
        finally:srv.shutdown();srv.server_close();t.join()
    else:j.command(['notice',initial,'read',str(revision)])
    assert state()['summary']['unread']==7 and state()['summary']['due']==[due]
    def ack(id_,choice,why=''):
        j.command(['notice',id_,choice,str(state()['rev']),why])
    ack(due,'review')
    assert state()['summary']['requested']==[due]
    assert len(j.command(['holds'])['jobs'])==2
    ack(due,'resolve','Confirmed still unavailable')
    assert not state()['summary']['requested']
    ack(initial,'keep')
    assert len(j.command(['holds'])['jobs'])==2
    assert j.command(['check'])['notifications']==state()['summary']
    change=lambda:dict(op='update',table='preferences',key=dict(name=key),values=dict(value=rule))
    assert not send(change())
    rule.update(review_trigger='Check after renewal',review_date='2099-01-01')
    assert len(send(change()))==1
    assert not state()['summary']['due']
    archived=next(n for n in state()['items'] if n['id']==initial)
    assert archived['ended'] and len(archived['history'])==5
    rule.update(active=False)
    send(change(),dict(op='update',table='jobs',key=dict(id=3),values=dict(state='Pending',queue='pending')))
    assert not any(n['job']==3 and n.get('rule') and not n.get('ended') for n in state()['items'])
    assert j.command(['read','SELECT status FROM application_history'])[0]['status']=='rejected'
    assert all(n['alert'] in (j.P/'Dashboard.html').read_text(encoding='utf8') for n in state()['items'])
    print('PASS: holds, changed rules, repost links, favorites, application events, separate due alerts, review and resolution, history, receipt replay and dashboard.')
if __name__=='__main__':main()
