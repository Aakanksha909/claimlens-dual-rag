"""Verify the stdlib preview HTTP contract, cookies and CSRF without a browser."""
import http.cookiejar
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request


def run():
    with tempfile.TemporaryDirectory() as runtime:
        process=subprocess.Popen([sys.executable,'-m','scripts.preview','--port','8766'],env={**os.environ,'CLAIMLENS_RUNTIME':runtime,'CLAIMLENS_MODE':'offline'},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            jar=http.cookiejar.CookieJar(); client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar)); base='http://127.0.0.1:8766'
            for _ in range(50):
                try:
                    with client.open(base+'/',timeout=1) as r: assert b'ClaimLens' in r.read(); break
                except OSError: time.sleep(.2)
            else: raise RuntimeError('Preview did not start')
            token=next(c.value for c in jar if c.name=='csrftoken')
            def call(path,method='GET',data=None,csrf=True):
                headers={'Content-Type':'application/json'}
                if csrf: headers['X-CSRFToken']=token
                req=urllib.request.Request(base+path,data=json.dumps(data).encode() if data is not None else None,method=method,headers=headers)
                try:
                    with client.open(req) as res: return res.status,json.loads(res.read())
                except urllib.error.HTTPError as exc: return exc.code,json.loads(exc.read())
            for path in ['/static/claimlens/styles.css','/static/claimlens/app.js']:
                with client.open(base+path) as r: assert r.status==200 and len(r.read())>500
            status,queue=call('/api/claims/'); assert status==200 and len(queue)==12
            cid=queue[0]['id']; assert call('/api/claims/'+cid+'/')[1]['policy']['id']=='MOT-STD-01'
            assert call('/api/sessions/','POST',{'claim_id':cid},False)[0]==403
            status,body=call('/api/sessions/','POST',{'claim_id':cid}); assert status==200; sid=body['session_id']
            status,body=call('/api/ask/','POST',{'claim_id':cid,'session_id':sid,'question':'Which required documents are missing?'}); assert status==200 and 'incident photos' in body['findings'][0]['text']
            assert call('/api/ask/','POST',{'claim_id':cid,'session_id':sid,'question':'What about that again?'})[1]['diagnostics']['history_used']
            assert call('/api/ask/','POST',{'claim_id':'CLM-2026-0002','session_id':sid,'question':'Review'})[0]==400
            assert call('/api/sessions/'+sid+'/','DELETE')[1]['closed']
            assert call('/api/ask/','POST',{'claim_id':cid,'session_id':sid,'question':'Review'})[0]==400
            assert call('/api/claims/not-a-claim/')[0]==400
        finally:
            process.terminate(); process.wait(timeout=10)
    print('Preview HTTP smoke passed: page, assets, claims, CSRF, session, review, memory, isolation, close, invalid claim')


if __name__=='__main__': run()
