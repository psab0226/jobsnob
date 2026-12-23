"""Optional local read-only MCP stdio bridge."""
import json,sys,sqlite3
from contextlib import closing
import jobs as j

QUERIES={'tracker_status':'select rev from live_state where id=1',
         'preview_next':'select * from next_jobs where queue=\'main\' order by rank limit 1'}
def answer(msg):
    method=msg.get('method')
    if 'id' not in msg:
        return
    out=dict(jsonrpc='2.0',id=msg['id'])
    if method=='initialize':
        out['result']=dict(protocolVersion='2025-06-18',capabilities={'tools':{}},serverInfo=dict(name='jobsnob',version='7'))
    elif method=='ping':
        out['result']={}
    elif method=='tools/list':
        out['result']=dict(tools=[dict(name=k,description=k.replace('_',' '),inputSchema=dict(type='object',properties={},additionalProperties=False),annotations=dict(readOnlyHint=True)) for k in QUERIES])
    elif method=='tools/call':
        try:
            params=msg['params']
            sql=QUERIES[params['name']]
            j.require(not params.get('arguments') and not j.P.is_symlink() and not j.DB.is_symlink(),'Invalid request')
            with closing(sqlite3.connect(j.DB.as_uri()+'?mode=ro',uri=True)) as db:
                db.row_factory=sqlite3.Row
                data=j.rows(db,sql)
            out['result']=dict(content=[dict(type='text',text=j.enc(data))])
        except Exception:
            out['error']=dict(code=-32602,message='Check tool name, arguments and local tracker')
    else:
        out['error']=dict(code=-32601,message='Unknown method')
    return out

if __name__=='__main__':
    for line in sys.stdin:
        try:
            result=answer(json.loads(line))
        except Exception:
            result=dict(jsonrpc='2.0',id=None,error=dict(code=-32700,message='Invalid message'))
        if result:
            print(json.dumps(result),flush=True)
