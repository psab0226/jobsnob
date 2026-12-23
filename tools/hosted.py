"""Single-applicant SQLite snapshot service. Bind only to loopback behind private TLS."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os, secrets, sqlite3, sys
from contextlib import closing
from storage import verify, digest, LIMIT

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def handle_tracker(self,write):
        if self.path!='/tracker':
            return self.send_error(404)
        token=self.headers.get('Authorization','').encode()
        can_write=secrets.compare_digest(token,self.server.writer)
        if not can_write and not secrets.compare_digest(token,self.server.reader):
            return self.send_error(401)
        if write and not can_write:
            return self.send_error(403)
        if write:
            try:
                size=int(self.headers['Content-Length'])
                if not 0<size<=LIMIT:
                    return self.send_error(413)
                data=self.rfile.read(size)
                if len(data)!=size:
                    return self.send_error(400)
                verify(data)
            except Exception:
                return self.send_error(400)
        with closing(sqlite3.connect(self.server.store,timeout=15)) as db:
            db.execute('begin immediate' if write else 'begin')
            row=db.execute('select sha,payload from versions order by id desc limit 1').fetchone()
            if write:
                if self.headers.get('If-Match')!=(row[0] if row else 'new'):
                    return self.send_error(409)
                db.execute('insert into versions(sha,payload) values(?,?)',(digest(data),data))
                db.commit()
                result=b''
            elif row:
                result=row[1]
            else:
                return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Length',str(len(result)))
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(result)

    def do_GET(self):
        self.handle_tracker(False)

    def do_PUT(self):
        self.handle_tracker(True)

def server(path,port,writer,reader):
    if min(len(writer),len(reader))<32 or writer==reader:
        raise ValueError('Provide distinct random reader and writer secrets')
    with closing(sqlite3.connect(path)) as db:
        db.execute('create table if not exists versions(id integer primary key,sha text,payload blob)')
    srv=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    srv.store=path
    srv.writer=('Bearer '+writer).encode()
    srv.reader=('Bearer '+reader).encode()
    return srv

if __name__=='__main__':
    with server(sys.argv[1],int(sys.argv[2]),os.environ['JOBSNOB_WRITE'],os.environ['JOBSNOB_READ']) as srv:
        srv.serve_forever()
