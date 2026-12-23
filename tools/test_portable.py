"""Entirely synthetic. No account, applicant file, schedule or remote site needed."""
from pathlib import Path
import tempfile,datetime as dt,json,copy,sqlite3,os,sys
import jobs as j,manage,policy as p,intake
from test_install import batch,ins
def reject(f):
    try:f()
    except (ValueError,sqlite3.IntegrityError):return
    raise AssertionError('Expected refusal')
def main():
 old=j.P,j.DB
 with tempfile.TemporaryDirectory() as tmp:
    j.P=Path(tmp)/'Private';j.DB=j.P/'Jobs.sqlite'
    assert j.command(['init'])['rev']==0
    d=j.open_db()
    def run(*args):return manage.operate(d,args)
    def file(obj):
        path=j.P/'Changes'/'test.json';path.write_text(j.enc(obj),encoding='utf8');return str(path)
    def cfg(s):return run('configure',file(s),j.rev(d),'--confirmed')
    def push(*ops):return j.commit(d,batch(j.rev(d),*ops))
    def add(s,z):return run('intake',s,file(z),'--stage',j.rev(d))
    def n(table):return d.execute('select count(*) from '+table).fetchone()[0]
    try:
        s=p.settings(d);assert set(s['sources'])=={'manual'}
        assert not run('health')['bases']
        row=p.read(p.ROOT/'Examples/Posting.json')
        assert run('intake','manual',file(row))['dry_run'] and not n('jobs')
        add('manual',row);add('manual',row)
        assert n('jobs')==1 and n('job_listings')==1 and n('job_descriptions')==1
        s['sources']['old']=dict(kind='linkedin',enabled=True,permission='stage',schedule='off',tested_on='2026-01-01')
        cfg(s);add('old',{**row,'url':'https://www.linkedin.com/jobs/view/743/?trk=x'})
        s['sources']['old']['enabled']=False
        s['sources']['jobs']=dict(kind='website',enabled=True,permission='read',schedule='off',tested_on='2026-01-01')
        cfg(s);reject(lambda:add('old',row));reject(lambda:add('jobs',row))
        s['sources']['jobs']['permission']='stage'
        s['ranking']['priority']=[50,20,10,10,10]
        cfg(s)
        add('jobs',{**row,'url':'https://example.com/open/7'})
        assert n('job_listings')==3 and n('jobs')==1
        print('PASS manual setup, duplicate, source switch, alternate URL, disabled and read-only access.')
        (j.P/'Career/Original.txt').write_text('Example only')
        push(ins('documents',id=1,kind='base',version=1,path='Career/Original.txt'),ins('bases',family='Learning',version='v1',active=1,doc_id=1),ins('eligibility',id=1,job_id=1,as_of='2026-01-01',finding='verified',evidence='Synthetic'))
        a=p.read(p.ROOT/'Examples/Review.json');a.update(jd_sha256=j.sha(row['description']),inventory='synthetic v1')
        v=a['initial']+[5]*8
        score=ins('scores',job_id=1,as_of='2026-01-01',base='Learning v1',inputs=v,review=a)
        promote=dict(op='update',table='jobs',key={'id':1},values=dict(queue='main',state='Active',notes='Confirmed'))
        reject(lambda:push({**score,'values':{**score['values'],'review':None}}))
        b=copy.deepcopy(score);b['values']['review']['mandatory'][0]['final']='unclear';reject(lambda:push(b))
        push(score,promote)
        exp=run('explain',1);assert exp['priority']==6.65 and round(exp['review']['reviewer_fit'],2)==8.05
        assert d.execute('select priority from next_jobs').fetchone()[0]==6.65
        j.dash(d);assert 'Direct experience' in (j.P/'Dashboard.html').read_text(encoding='utf8')
        changed=copy.deepcopy(s);changed['ranking']['priority']=[100,0,0,0,0]
        assert run('preview',file(changed))['comparison_only'][0]['proposed']==8.3
        demo=[{'title':'A','eligibility':'eligible','inputs':v},{'title':'B','eligibility':'eligible','inputs':[9]*13},{'title':'C','eligibility':'unclear'}]
        assert [x['title'] for x in run('calibrate',file(demo))]==['B','A','C']
        cfg(changed);assert not n('next_jobs') and n('scores')==1
        push(score,promote);assert d.execute('select priority from next_jobs').fetchone()[0]==8.3
        add('jobs',{**row,'description':row['description']+' New responsibilities.'})
        assert not n('next_jobs') and n('scores')==2
        reject(lambda:push(score))
        print('PASS scoring weights, comparison, blinded-review fields, hard gates, stale score and JD protection.')
        key='xx-test-en'
        assert run('guide','check',key)['due']
        rule=dict(checked=dt.date.today().isoformat(),market=key,sources=[dict(url='https://example.org',publisher='Sample',finding='test')],guidance=['sample'],layout=dict(paper='Letter',max_pages=1),changes='test',confidence='fixture')
        run('guide','propose',key,file(rule),j.rev(d))
        assert not run('guide','check',key)['active']
        run('guide','approve',key,j.rev(d),'--confirmed')
        assert not run('guide','check',key)['due']
        assert run('layout',key)['layout']['paper']=='Letter' and run('layout','yy-test-en')['layout']['paper']=='A4'
        assert run('layout',key)['layout']['max_pages']==1
        assert run('reserve','test',file(dict(agent_calls=14)),j.rev(d))['allowed']
        assert not run('reserve','test',file(dict(agent_calls=3)),j.rev(d))['allowed']
        changed['limits'].update(max_cost=5,currency='USD')
        assert not p.budget(changed,{})['allowed']
        assert p.budget(changed,{'cost':4,'currency':'USD'})['allowed']
        for name,obj in [('lever',dict(text='Role',hostedUrl='https://example.org',company='Firm',descriptionPlain='A')),('greenhouse',dict(title='Role',absolute_url='https://example.org',company='Firm',content='<b>A</b>'))]:
            assert intake.normalize(obj,'test',dict(kind=name))['description']=='A'
        assert intake.normalize(dict(company='X',title='Y',description='Z'),'manual',s['sources']['manual'])['url'].startswith('local:')
        assert intake.normalize(dict(Org='X',Role='Y',Link='https://example.org/1'),'board',dict(kind='file',fields=dict(company='Org',title='Role',url='Link')))['company']=='X'
        staged=copy.deepcopy(rule);staged['layout']['paper']='A4'
        run('guide','propose',key,file(staged),j.rev(d))
        assert run('layout',key)['layout']['paper']=='Letter' and run('layout',key)['pending_change']
        push(dict(op='update',table='jobs',key={'id':1},values=dict(state='Rejected',queue='deferred')))
        assert 'protected' in add('jobs',row)['results'][0]['action']
        reject(lambda:push(promote))
        print('PASS rejection and unapproved market changes preserved.')
        print('PASS market refresh, explicit adoption, budget, no-link fallback, field mapping, Greenhouse and Lever normalization.')
    finally:d.close();j.P,j.DB=old
if __name__=='__main__':main()
