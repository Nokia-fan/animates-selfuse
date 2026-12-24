"""Two CosyVoice protocol responses for the cold first-audio recovery check."""
import json
from threading import Thread
from websockets.sync.server import serve

class RetryFixture:
    def __init__(self, pcm):
        self.pcm=pcm
        self.requests=0
        self.text=""
        self.server=serve(self.handle,"127.0.0.1",0)
        self.port=self.server.socket.getsockname()[1]
        Thread(target=self.server.serve_forever,daemon=True).start()
    def handle(self,ws):
        assert not ws.request.headers.get("Authorization")
        header=json.loads(ws.recv())["header"]
        assert header["action"]=="run-task"
        def event(name):
            ws.send(json.dumps({"header":{"event":name,"task_id":header["task_id"]},"payload":{}}))
        self.requests+=1
        if self.requests==1:
            event("task-failed")
            return
        event("task-started")
        for raw in ws:
            msg=json.loads(raw)
            if msg["header"]["action"]=="continue-task":
                self.text+=msg["payload"]["input"]["text"]
            elif msg["header"]["action"]=="finish-task":
                for i in range(0,len(self.pcm),4800):ws.send(self.pcm[i:i+4800])
                event("task-finished")
                return
    def close(self):
        self.server.shutdown()
