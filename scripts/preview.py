"""Dependency-free local UI preview. Uses the same service, not the Django adapter."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from pathlib import Path
import json
import secrets
from urllib.parse import urlsplit
from claimlens.service import Workspace

STATIC=Path(__file__).resolve().parents[1]/'claimlens'/'static'/'claimlens'


class Handler(BaseHTTPRequestHandler):
    def cookies(self):
        jar=SimpleCookie(); jar.load(self.headers.get('Cookie','')); return {k:v.value for k,v in jar.items()}

    def reply(self,status,payload,kind='application/json; charset=utf-8',cookies=()):
        body=json.dumps(payload,ensure_ascii=False).encode() if kind.startswith('application/json') else payload
        self.send_response(status); self.send_header('Content-Type',kind); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff')
        for cookie in cookies: self.send_header('Set-Cookie',cookie)
        self.end_headers(); self.wfile.write(body)

    def handle_api(self):
        path=urlsplit(self.path).path; jar=self.cookies(); owner=jar.get('preview_owner'); csrf=jar.get('csrftoken')
        if self.headers.get('Host','').split(':')[0] not in ('localhost','127.0.0.1'):
            return self.reply(403,{'error':'Local preview only'})
        if self.command=='GET' and path=='/':
            owner=owner or secrets.token_hex(24); csrf=csrf or secrets.token_hex(24)
            return self.reply(200,(STATIC/'index.html').read_bytes(),'text/html; charset=utf-8',[f'preview_owner={owner}; Path=/; HttpOnly; SameSite=Strict',f'csrftoken={csrf}; Path=/; SameSite=Strict'])
        assets={'/static/claimlens/styles.css':('styles.css','text/css'),'/static/claimlens/app.js':('app.js','text/javascript')}
        if self.command=='GET' and path in assets:
            file,kind=assets[path]; return self.reply(200,(STATIC/file).read_bytes(),kind)
        if not owner: return self.reply(403,{'error':'Open the workspace first'})
        if self.command!='GET' and (not csrf or self.headers.get('X-CSRFToken')!=csrf): return self.reply(403,{'error':'CSRF validation failed'})
        try:
            service=Workspace()
            if self.command=='GET' and path=='/api/claims/': result=service.queue()
            elif self.command=='GET' and path.startswith('/api/claims/'): result=service.detail(path.strip('/').split('/')[-1])
            elif self.command=='POST' and path in ('/api/ask/','/api/sessions/'):
                length=int(self.headers.get('Content-Length',0))
                if not 0<length<=16384: raise ValueError('Invalid request body size')
                data=json.loads(self.rfile.read(length)); claim=data['claim_id']
                result=service.start(owner,claim) if path=='/api/sessions/' else service.ask(owner,data['session_id'],claim,data['question'])
            elif self.command=='DELETE' and path.startswith('/api/sessions/'): result=service.close(owner,path.strip('/').split('/')[-1])
            else: return self.reply(404,{'error':'Not found'})
            self.reply(200,result)
        except (ValueError,KeyError,TypeError) as exc: self.reply(400,{'error':str(exc)})
        except Exception: self.reply(503,{'error':'Local configuration or service error'})

    do_GET=do_POST=do_DELETE=handle_api


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--port',type=int,default=8000); args=parser.parse_args()
    print(f'Local preview: http://127.0.0.1:{args.port}',flush=True)
    ThreadingHTTPServer(('127.0.0.1',args.port),Handler).serve_forever()
