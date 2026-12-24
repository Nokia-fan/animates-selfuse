"""Run the approved synthetic LDPlayer comparison through a metered loopback relay."""
import argparse
import hmac
import http.client
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import secrets
import sqlite3
import subprocess
import threading
import time

import bench_android_voice_latency as bench
from qa_model_budget import init, reserve


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--smoke', action='store_true')
    p.add_argument('--direct', action='store_true', help='Ten turns from the budget-guarded Android build')
    args = p.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    ledger = bench.ROOT / 'evidence/latency-optimization-697476/bailian-approved-20261203.sqlite'
    if not ledger.exists():
        init(ledger)
    if args.direct:
        build = json.loads(args.record.read_text('utf8'))
        if args.smoke or build.get('modelBudgetGuard') != 'loopback-reserve-v1':
            raise ValueError('Direct testing requires the guarded QA build')
        with sqlite3.connect(ledger) as db:
            if db.execute('SELECT count(*) FROM reservations').fetchone()[0] > 69:
                raise ValueError('Insufficient remaining request allowance')
    baseline = bench.configurations()
    token = secrets.token_urlsafe(32)
    provider_key = baseline['tts']['key']
    events = args.output.with_suffix('.requests.jsonl')
    events.touch(exist_ok=False)
    log_lock = threading.Lock()
    rejected = threading.Event()

    def log(**fields):
        with log_lock, events.open('a', encoding='utf8') as f:
            print(json.dumps(fields), file=f)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_HEAD(self):
            self.send_response(204)
            self.end_headers()

        def do_POST(self):
            if args.direct:
                if (self.path != '/reserve' or self.headers.get('X-Ani-QA') != 'model-budget-v1'):
                    self.send_error(403)
                    return
                try:
                    length = int(self.headers['Content-Length'])
                    if not 0 < length <= 60000:
                        raise ValueError()
                    number, ceiling = reserve(ledger, json.loads(self.rfile.read(length)))
                    log(request=number,reservedMicroYuan=ceiling,directAndroid=True)
                except (TypeError, ValueError, KeyError):
                    self.send_error(400)
                    return
                self.send_response(204)
                self.end_headers()
                return
            if self.path != '/chat/completions' or not hmac.compare_digest(
                    self.headers.get('Authorization', ''), 'Bearer ' + token):
                self.send_error(403)
                return
            if rejected.is_set():
                self.send_error(503)
                return
            try:
                length = int(self.headers['Content-Length'])
                if not 0 < length <= 60000:
                    raise ValueError()
                payload = json.loads(self.rfile.read(length))
                if payload.pop('thinking', None) != {'type':'disabled'}:
                    raise ValueError()
                payload['enable_thinking'] = False
                data = json.dumps(payload, ensure_ascii=False).encode('utf8')
                number, ceiling = reserve(ledger, payload)
            except (TypeError, ValueError, KeyError):
                log(refusedLocally=True)
                self.send_error(400)
                return
            conn = http.client.HTTPSConnection('dashscope.aliyuncs.com', timeout=15)
            sent_headers = False
            start = time.monotonic()
            try:
                conn.request('POST','/compatible-mode/v1/chat/completions',data,
                             {'Authorization':'Bearer '+provider_key,'Content-Type':'application/json'})
                upstream = conn.getresponse()
                log(request=number, reservedMicroYuan=ceiling, status=upstream.status,
                    headersMs=round((time.monotonic()-start)*1000))
                if upstream.status != 200:
                    try:
                        code = json.loads(upstream.read(4096)).get('error',{}).get('code','')
                    except (ValueError, AttributeError):
                        code = ''
                    log(request=number, providerCode=str(code)[:80])
                    if upstream.status in (400,401,403,404,402,429):
                        rejected.set()
                    self.send_error(upstream.status)
                    return
                self.send_response(200)
                self.send_header('Content-Type','text/event-stream')
                self.end_headers()
                sent_headers = True
                while chunk := upstream.read1(8192):
                    self.wfile.write(chunk)
                    self.wfile.flush()
            except (OSError,http.client.HTTPException) as exc:
                log(request=number, transportError=type(exc).__name__)
                if not sent_headers:
                    self.send_error(502)
            finally:
                conn.close()

    serial = '127.0.0.1:5557'
    adb = [bench.TOOLS/'sdk/platform-tools/adb.exe','-s',serial,'reverse']
    with ThreadingHTTPServer(('127.0.0.1', 28763 if args.direct else 0), Handler) as server:
        address = 'tcp:'+str(server.server_port)
        subprocess.run(adb+['--no-rebind',address,address],check=True,capture_output=True)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            chat = baseline['chat']
            if args.direct:
                chat.update(base='https://dashscope.aliyuncs.com/compatible-mode/v1',key=provider_key)
            else:
                chat.update(base='http://127.0.0.1:'+str(server.server_port),key=token)
            chat.update(maxTokens=256,temperature=.8)
            bench.configurations = lambda: baseline
            opts = argparse.Namespace(serial=serial, windows=1 if args.smoke or args.direct else 3,
                turns=1 if args.smoke else 10, gap=60, idle_seconds=0 if args.smoke else 60,
                record=args.record, install_mode='stream', asr_loopback_port=0, model_loopback_port=0,
                model_max_tokens=256, model_temperature=.8, audio_reserve_ms=None, native_warm_ms=[360],
                onset_probe=True, conversation_probe=not args.smoke, output=args.output,
                **{k:False for k in ['native_warm_probe','duplex_probe','audio_gap_probe','persona_probe',
                                     'pcm_prefix_probe','pcm_reserve_probe','entry_only_probe','legacy_pending_probe']})
            return bench.run(opts)
        finally:
            server.shutdown()
            subprocess.run(adb+['--remove',address],check=True,capture_output=True)


if __name__ == '__main__':
    raise SystemExit(main())
