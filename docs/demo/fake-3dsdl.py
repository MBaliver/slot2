import json,zlib,threading,time,sys,urllib.parse
from http.server import *
S=dict(access='none',state='idle',result='',resultOk=False,resultSeq=0); F={}; L=[]
MODE=sys.argv[1]
class H(BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def out(s,o,c=200):
        b=json.dumps(o).encode(); s.send_response(c); s.send_header('Content-Length',len(b)); s.end_headers(); s.wfile.write(b)
    def do_GET(s):
        if 'status' in s.path: return s.out(S)
        def allow(): time.sleep(2); S['access']='denied' if MODE=='deny' else 'allowed'
        threading.Thread(target=allow).start(); s.out({},403)
    def do_PUT(s):
        p=urllib.parse.parse_qs(s.path.split('?')[1])['path'][0]; F[p]=s.rfile.read(int(s.headers['Content-Length'])); L.append(('put',p)); s.out({})
    def do_POST(s):
        q={k:v[0] for k,v in urllib.parse.parse_qs(s.rfile.read(int(s.headers['Content-Length'])).decode()).items()}; L.append((s.path,q)); print(s.path,q,flush=True)
        if 'hash' in s.path: return s.out({'hashes':{q['names']:'%08x'%zlib.crc32(F[q['path']+'/'+q['names']])}})
        if 'folder' in s.path: return s.out({'error':'exists'},409)
        if 'install' in s.path:
            def run(): S['state']='installing'; time.sleep(3); S.update(state='idle',result='No space' if MODE=='fail' else 'Installed',resultOk=MODE!='fail',resultSeq=S['resultSeq']+1)
            threading.Thread(target=run).start(); return s.out({'count':1})
        s.out({})
ThreadingHTTPServer(('127.0.0.1',8700),H).serve_forever()
