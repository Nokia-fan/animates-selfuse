"""Synthetic memory protocol/worker tests on the isolated Android UID only."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import json,sys,threading,time
import verify_usability as q

REQUESTS=[]
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_POST(self):
        body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        model=body['model'];continuation=body.get('tool_choice')=='none'
        # All inputs are fixed test data. Receipts contain structural assertions, not full traffic.
        REQUESTS.append(body)
        if model=='http':self.send_response(503);self.end_headers();return
        if model=='slow':time.sleep(2)
        if model=='malformed':self.send_response(200);self.end_headers();self.wfile.write(b'{}');return
        background=model=='worker' or model=='uiworker' and 'tools' not in body
        tool=model not in ('plain','worker','slow') and not background and (not continuation or model=='repeat')
        function={'name':'unknown_function' if model=='unknown' else 'request_memory_summary','arguments':'{"unexpected":1}' if model=='args' else '{}'}
        if model=='budget':function['arguments']=' '*1200+'{}'
        message={'content':'QA_FINAL' if not tool else None,'role':'assistant'}
        reason='length' if model=='length' and continuation else ('tool_calls' if tool else 'stop')
        if tool:message.update(tool_calls=[{'id':'call_QA','type':'function','function':function}],reasoning_content='QA_REASONING_KEEP')
        if background:
            memory='"memories"' in body['messages'][0]['content']
            result={'summary':'QA_WORKER_SUMMARY','memories':[{'title':'QA_WORKER','body':'QA_WORKER_FACT'}]} if memory else {'diary':{'title':'QA_WORKER_DAY','body':'QA_WORKER_DIARY','mood':'love'}}
            message['content']=json.dumps(result)
        self.send_response(200);self.send_header('Content-Type','text/event-stream' if body['stream'] else 'application/json');self.end_headers()
        try:
            if body['stream']:
                if tool:
                    packets=[{'reasoning_content':'QA_REASONING_KEEP'}, {'tool_calls':[{'index':0,'id':'call_QA','type':'function','function':{'name':function['name'][:8],'arguments':function['arguments'][:1]}}]}, {'tool_calls':[{'index':0,'function':{'name':function['name'][8:],'arguments':function['arguments'][1:]}}]}]
                    for delta in packets:self.wfile.write(('data: '+json.dumps({'choices':[{'delta':delta,'finish_reason':None}]})+'\n\n').encode())
                else:self.wfile.write(('data: '+json.dumps({'choices':[{'delta':{'content':message['content']},'finish_reason':None}]})+'\n\n').encode())
                self.wfile.write(('data: '+json.dumps({'choices':[{'delta':{},'finish_reason':reason}]})+'\n\ndata: [DONE]\n\n').encode())
            else:self.wfile.write(json.dumps({'choices':[{'message':message,'finish_reason':reason}]}).encode())
        except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):pass

def main():
    phases=sys.argv[1:] or ['memorymigration','personalstore','memoryprotocol','personalworker','personalui']
    server=ThreadingHTTPServer(('127.0.0.1',18769),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();q.qa.adb('reverse','tcp:18769','tcp:18769')
    receipts=[]
    try:
        for phase in phases:
            start=len(REQUESTS)
            result=q.instrumentation(phase);receipt={'phase':phase,'passed':result['passed'],'checks':len(result['checks']),'requests':len(REQUESTS)-start};receipts.append(receipt);print(json.dumps(receipt),flush=True)
        for request in REQUESTS:
            if request.get('tool_choice')=='none':
                assistant=request['messages'][-2];tool=request['messages'][-1]
                assert assistant['reasoning_content']=='QA_REASONING_KEEP' and tool['role']=='tool'
                assert json.loads(tool['content'])['status']=='pending_successful_turn_archive'
        workers=[r for r in REQUESTS if r['model']=='worker']
        if workers:
            assert len(workers)==2
            assert all('tools' not in r and all(m['role']!='tool' for m in r['messages']) for r in workers)
            for r in workers:
                payload=json.loads(r['messages'][-1]['content']);assert len(payload['turns'])==1
                assert 'entries' not in payload and 'QA_KEEP_CARD' not in str(payload)
        ui=[r for r in REQUESTS if r['messages'][-1]['content']=='QA_SHARED_UI']
        if ui:assert len(ui)==1 and 'tools' not in ui[0] and 'QA_WORKER_FACT' in ui[0]['messages'][0]['content']
        if 'memoryprotocol' in phases:assert sum(r['model'] not in ('worker','uiworker') and r['messages'][-1]['content']!='QA_SHARED_UI' for r in REQUESTS)==24
        (q.OUT/'personal-protocol-summary.json').write_text(json.dumps({'passed':True,'phases':receipts,'dummy_requests':len(REQUESTS),'continuation_reasoning_and_pending_ack_checked':True,'no_real_provider':True},ensure_ascii=False,indent=2),encoding='utf-8')
    finally:server.shutdown();q.qa.adb('reverse','--remove','tcp:18769',check=False)
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
