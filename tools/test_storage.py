import tempfile, os, threading, secrets, json
from pathlib import Path
from urllib.error import HTTPError
import jobs as j, storage as st, hosted, bridge, test_install

def reject(f,code=None):
    try:f()
    except HTTPError as e:assert code==e.code
    except ValueError:assert code is None
    else:raise AssertionError('Expected rejection')

def run(root):
    def switch(name):
        j.P=root/name/'Private'
        j.P.parent.mkdir(exist_ok=True)
        j.DB=j.P/'Jobs.sqlite'
    switch('first')
    j.command(['init'])
    file=j.P/'Career/example.md'
    file.write_text('synthetic')
    j.command(['commit', str(write_batch())])
    def save():return st.transfer('save',location)
    def restore():return st.transfer('restore',location)
    location=str(root/'cloud.js7')
    save()
    reject(restore)
    switch('second')
    assert restore()['revision']==1
    assert (j.P/'Career/example.md').read_text()=='synthetic'
    (j.P/'Career/example.md').write_text('second')
    save()
    switch('first')
    reject(save)
    raw=Path(location).read_bytes()
    reject(lambda:st.verify(raw[:-7]))
    switch('second')
    writer,reader=secrets.token_hex(32),secrets.token_hex(32)
    with hosted.server(root/'store.sqlite',0,writer,reader) as srv:
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        location='http://127.0.0.1:%d/tracker'%srv.server_port
        os.environ['JOBSNOB_TOKEN']=writer
        save()
        switch('third')
        os.environ['JOBSNOB_TOKEN']='wrong'
        reject(restore,401)
        os.environ['JOBSNOB_TOKEN']=reader
        restore()
        reject(save,403)
        os.environ['JOBSNOB_TOKEN']=writer
        assert j.command(['read','select name from companies'])[0]['name']=='Example'
        (j.P/'Career/example.md').write_text('third')
        save()
        switch('second')
        reject(save,409)
        srv.shutdown()
    for name in bridge.QUERIES:
        assert 'result' in bridge.answer(dict(id=1,method='tools/call',params=dict(name=name)))
    print('PASS transfers, conflicts, integrity, authorization, read-only tools')

def write_batch():
    p=j.P/'Changes/test.json'
    p.write_text(json.dumps(test_install.batch(0,test_install.ins('companies',id=1,name='Example'))))
    return p
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as t:run(Path(t))
