"""Optional local interactive view. No background installation, external calls or automatic acknowledgment."""
import secrets,webbrowser,time
from http.server import BaseHTTPRequestHandler,HTTPServer
from urllib.parse import parse_qs
def server(command,open_db,validate):
    session=secrets.token_urlsafe(32)
    path='/'+session+'/'
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def valid(self):
            return self.path==path and self.headers.get('Host')==addr
        def reply(self,code,body):
            b=body.encode('utf8');self.send_response(code)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(b)))
            self.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.send_header('Referrer-Policy','no-referrer')
            self.send_header('Cache-Control','no-store')
            self.end_headers();self.wfile.write(b)
        def do_GET(self):
            if not self.valid():return self.reply(404,'Not found')
            import notices
            d=open_db()
            try:
                d.execute('begin');validate(d)
                body=notices.render(d,session)
            finally:d.close()
            self.reply(200,'<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><title>JobSnob inbox</title><style>body{font:16px/1.55 system-ui;max-width:850px;margin:32px auto;padding:0 20px;color:#163a45;overflow-wrap:anywhere}strong,summary,a{color:#056557}button{font:inherit;background:#e4f4ef;color:#005448;border:1px solid #bdddd2;border-radius:6px;cursor:pointer}code{font-size:12px;color:#54666b}summary{font-weight:bold;cursor:pointer}</style><h1>JobSnob inbox</h1>'+body)
        def do_POST(self):
            if not self.valid() or self.headers.get('Origin')!='http://'+addr or self.headers.get_content_type()!='application/x-www-form-urlencoded':return self.reply(403,'Blocked')
            try:
                size=int(self.headers.get('Content-Length',0))
                if not 0<size<=1024:raise ValueError()
                form=parse_qs(self.rfile.read(size).decode('utf-8'),strict_parsing=True,max_num_fields=3)
                action=form['action'][0]
                if action not in ('read','keep','review'):raise ValueError()
                command(['notice',form['alert'][0],action,form['rev'][0]])
            except (KeyError,ValueError):return self.reply(409,'Refresh the inbox and review its current state before acting.')
            self.send_response(303);self.send_header('Location',path);self.send_header('Cache-Control','no-store');self.end_headers()
    http=HTTPServer(('127.0.0.1',0),Handler)
    addr='127.0.0.1:'+str(http.server_port)
    return http,'http://'+addr+path
def run(command,open_db,validate):
    http,url=server(command,open_db,validate)
    with http:
        http.timeout=1
        if not webbrowser.open(url):raise SystemExit('Could not open local browser. Use the notices and notice commands instead.')
        print('Inbox opened on this computer for 30 minutes. Press Ctrl+C to close early.',flush=True)
        end=time.monotonic()+1800
        while time.monotonic()<end:http.handle_request()
