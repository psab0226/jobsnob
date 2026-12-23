"""Private tracker handoff. Stop all local writers before using this tool."""
import argparse, hashlib, io, json, os, sqlite3, tempfile, zipfile
from pathlib import Path, PureWindowsPath
from urllib import request, parse
from contextlib import closing
import jobs as j

LIMIT = 128 * 1024 * 1024
DIRS = ('Career','Applications','Packets','Changes')
META = '.storage.json'
def digest(data):
    return hashlib.sha256(data).hexdigest()

def atomic(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    try:
        os.replace(f.name,path)
    finally:
        Path(f.name).unlink(missing_ok=True)

def pack():
    buf = io.BytesIO()
    with tempfile.TemporaryDirectory(dir=j.P) as tmp, closing(j.open_db()) as db:
        copy = Path(tmp)/'Jobs.sqlite'
        with closing(sqlite3.connect(copy)) as dest:
            db.backup(dest)
            j.check(dest)
        with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
            z.write(copy,'Jobs.sqlite')
            for name in DIRS:
                root = j.P/name
                j.require(root.is_dir() and not root.is_symlink(),'Unsafe or missing private folder')
                for p in sorted(root.rglob('*')):
                    j.require(not p.is_symlink(),'Linked files cannot be transferred')
                    if p.is_file():
                        z.write(p,p.relative_to(j.P).as_posix())
    raw = buf.getvalue()
    data = b'JobSnob7 '+digest(raw).encode()+b'\n'+raw
    verify(data)
    return data

def verify(data, target=None):
    head, _, raw = data.partition(b'\n')
    j.require(len(data)<=LIMIT and head==b'JobSnob7 '+digest(raw).encode(),'Invalid or damaged snapshot')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names = set()
        j.require(sum(i.file_size for i in z.infolist())<=LIMIT,'Snapshot exceeds 128 MiB')
        for item in z.infolist():
            name = item.filename
            parts = name.split('/')
            j.require(name=='Jobs.sqlite' or (len(parts)>1 and parts[0] in DIRS),'Unknown file')
            j.require(name.casefold() not in names and all(p and not p.endswith((' ','.')) and
                      ':' not in p and '\\' not in p and not PureWindowsPath(p).is_reserved()
                      for p in parts),'Unsafe or duplicate name')
            names.add(name.casefold())
            value = z.read(item)
            if target:
                path = target/name
                path.parent.mkdir(parents=True,exist_ok=True)
                with path.open('xb') as out:
                    out.write(value)
        j.require('Jobs.sqlite' in z.namelist(),'Tracker missing')
    if target:
        for name in (*DIRS,'Backups'):
            (target/name).mkdir(exist_ok=True)
        with closing(sqlite3.connect((target/'Jobs.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
            db.execute('pragma trusted_schema=off')
            j.check(db)
            return j.rev(db)

class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None

def remote(url, data=None, parent=None):
    u=parse.urlsplit(url)
    j.require(u.path=='/tracker' and u.hostname and not (u.username or u.password or u.query or u.fragment)
              and (u.scheme=='https' or (u.scheme=='http' and u.hostname=='127.0.0.1')),'Use HTTPS /tracker')
    headers={'Authorization':'Bearer '+os.environ['JOBSNOB_TOKEN']}
    if data is not None:
        headers['If-Match']=parent or 'new'
    req=request.Request(url,data=data,headers=headers,method='PUT' if data is not None else 'GET')
    with request.build_opener(NoRedirect).open(req,timeout=30) as response:
        result=response.read(LIMIT+1)
        j.require(len(result)<=LIMIT,'Oversize response')
        return result

def transfer(action,location):
    hosted=location.startswith(('https://','http://'))
    if not hosted:
        path=Path(location).expanduser().absolute()
        j.require(not path.is_symlink() and path.suffix=='.js7' and
                  not path.resolve().is_relative_to(j.P.resolve()),'Choose an external .js7 file')
        location=str(path.resolve())
    key=digest(location.encode())
    def fetch():
        if hosted:
            return remote(location)
        j.require(path.stat().st_size<=LIMIT,'Oversize snapshot')
        return path.read_bytes()
    if action in ('restore','inspect'):
        data=fetch()
        j.P.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=j.P.parent) as tmp:
            stage=Path(tmp)/'Private'
            stage.mkdir()
            revision=verify(data,stage)
            if action=='restore':
                j.require(not j.P.exists() and not j.P.is_symlink(),'Restore before setup in a clean folder')
                atomic(stage/META,json.dumps({key:digest(data)}).encode())
                stage.rename(j.P)
        return dict(revision=revision,sha256=digest(data))
    meta=j.P/META
    j.require(not meta.is_symlink(),'Invalid metadata')
    state=json.loads(meta.read_text()) if meta.exists() else {}
    parent=state.get(key)
    data=pack()
    if hosted:
        remote(location,data,parent)
    else:
        lock=path.with_suffix('.js7.lock')
        lock.mkdir()
        try:
            if path.exists():
                old=fetch()
                verify(old)
                j.require(digest(old)==parent,'Conflict. Keep both copies and reconcile manually.')
            else:
                j.require(parent is None,'Missing previous snapshot')
            atomic(path,data)
        finally:
            lock.rmdir()
    j.require(fetch()==data,'Readback failed. Keep the local copy.')
    state[key]=digest(data)
    atomic(meta,json.dumps(state).encode())
    return dict(sha256=digest(data),bytes=len(data))

if __name__=='__main__':
    from jobsnob_home import cli_paths
    cli_paths()
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['save','restore','inspect'])
    parser.add_argument('location')
    args=parser.parse_args()
    print(json.dumps(transfer(args.action,args.location)))
