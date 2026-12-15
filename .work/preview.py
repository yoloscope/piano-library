from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from pathlib import Path
import time,sys
root=Path(__file__).resolve().parent
sources={'/test':root/'playertest.html','/':root.parent/'巴拉莱卡-跟弹练习.html'}
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        p=sources.get(urlsplit(self.path).path)
        if not p or not p.exists():self.send_error(404);return
        data=p.read_bytes()
        self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Cache-Control','no-store')
        self.send_header('Referrer-Policy','strict-origin-when-cross-origin')
        self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),Handler);server.timeout=1
print('http://127.0.0.1:%d'%server.server_port,flush=True)
end=time.time()+3600
while time.time()<end and not (root/'preview.stop').exists():server.handle_request()
server.server_close()
