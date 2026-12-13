"""Container smoke test; only synthetic resources and a reserved test address."""
import json, os, time, urllib.request, urllib.error, socket
BASE='http://gateway:8000'

def main():
    for _ in range(30):
        try:
            with urllib.request.urlopen(BASE+'/health',timeout=2): break
        except OSError: time.sleep(1)
    else: raise RuntimeError('Gateway unavailable')
    for action,expected in [('read_repository',200),('create_pull_request',403)]:
        data=json.dumps(dict(agent_id='lab-agent',service='github',resource='public-repository',action=action)).encode()
        req=urllib.request.Request(BASE+'/actions/execute',data=data,headers={'Content-Type':'application/json','Authorization':'Bearer '+os.environ['SCOPEZERO_TOKEN']})
        try:
            with urllib.request.urlopen(req,timeout=5) as response: status=response.status
        except urllib.error.HTTPError as exc: status=exc.code
        print(action,status,flush=True)
        assert status==expected
    try:
        with socket.create_connection(('192.0.2.1',443),timeout=2): pass
    except OSError: print('Reserved-address connection failed (smoke check only)')
    else: raise RuntimeError('Unexpected connection')
if __name__=='__main__': main()
