"""Probe the embedded Ani LLM with a fixed prompt using only the Python standard library."""
import argparse
import hashlib
import http.client
import json
from pathlib import Path
import sys
import time
from urllib.parse import urlsplit
import zipfile


def read_chat(apk):
    with zipfile.ZipFile(apk) as archive:
        chat = json.loads(archive.read('assets/selfuse/friend-api.json'))['chat']
    url = urlsplit(chat['base'].rstrip('/'))
    if (url.scheme != 'https' or not url.hostname or url.username or url.password
            or url.query or url.fragment or not chat['key'] or not chat['model']):
        raise ValueError('Invalid embedded configuration')
    if chat['protocol'] != 'deepseek' or chat['mode'] != 'off' or chat['stream'] is not True:
        raise ValueError('Unsupported chat profile')
    return chat, url


def probe(chat, url, index):
    code = f'ANI-{index:02d}'
    body = dict(model=chat['model'], messages=[
        {'role': 'system', 'content': '你是阿妮，请简短作答。'},
        {'role': 'user', 'content': '请只回复这串字符，保持原样：' + code}],
        stream=True, temperature=chat.get('temperature', 0.8),
        max_tokens=chat.get('maxTokens', 1024))
    if url.hostname == 'dashscope.aliyuncs.com':
        body['enable_thinking'] = False
    else:
        body['thinking'] = {'type': 'disabled'}
    path = url.path.removesuffix('/chat/completions') + '/chat/completions'
    conn = http.client.HTTPSConnection(url.hostname, url.port, timeout=15)
    start = time.monotonic()
    def ms():
        return round(1000 * (time.monotonic() - start))
    row = dict(round=index, ok=False, phase='connect')
    try:
        conn.connect()
        row.update(connectMs=ms(), phase='headers')
        conn.request('POST', path, json.dumps(body, ensure_ascii=False).encode(),
                     {'Authorization':'Bearer '+chat['key'], 'Content-Type':'application/json',
                      'Accept':'text/event-stream', 'Accept-Encoding':'identity'})
        reply = conn.getresponse()
        row.update(status=reply.status, headersMs=ms(), phase='stream')
        if reply.status != 200:
            row['error'] = 'HTTP_' + str(reply.status)
            return row
        if 'text/event-stream' not in reply.getheader('Content-Type',''):
            row['error'] = 'unexpected_response_type'
            return row
        chunks = []
        event = []
        for _ in range(4096):
            if ms() > 30000:
                raise TimeoutError()
            line = reply.readline(262145)
            if not line:
                break
            if len(line) > 262144:
                raise ValueError('Oversized response')
            if line.startswith(b'data:'):
                event.append(line[5:].strip())
            elif not line.strip() and event:
                raw = b'\n'.join(event)
                event.clear()
                if raw == b'[DONE]':
                    row['done'] = True
                    break
                item = json.loads(raw)
                if item.get('error'):
                    row['error'] = 'stream_error'
                    break
                for choice in item.get('choices') or []:
                    delta = choice.get('delta') or {}
                    if delta.get('reasoning_content'):
                        row.setdefault('firstReasoningMs', ms())
                    text = delta.get('content')
                    if isinstance(text, str) and text:
                        if text.strip():
                            row.setdefault('firstTextMs', ms())
                        chunks.append(text)
                    reason = choice.get('finish_reason')
                    if reason:
                        row['finish'] = reason if reason in ('stop','length','content_filter') else 'other'
        result = ''.join(chunks).strip()
        row.update(visibleChars=len(result), exact=result == code)
        if row['exact']:
            row['reply'] = code
        row['ok'] = bool(result and row.get('done') and row.get('finish','stop') == 'stop'
                         and 'error' not in row)
        if row['ok']:
            row['phase'] = 'complete'
        elif 'error' not in row:
            row['error'] = 'empty_reply' if not result else 'unfinished_stream'
    except (OSError, http.client.HTTPException, ValueError, TypeError, AttributeError) as error:
        row['error'] = type(error).__name__
    finally:
        conn.close()
        row['elapsedMs'] = ms()
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apk', type=Path, default=Path(__file__).with_name('阿妮体验版-697516.apk'))
    parser.add_argument('--rounds', type=int, default=1, choices=range(1,7))
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.output and args.output.exists():
        parser.error('Choose a new report filename')
    try:
        chat, url = read_chat(args.apk)
        with args.apk.open('rb') as f:
            digest = hashlib.file_digest(f, 'sha256').hexdigest()
    except (OSError, KeyError, ValueError, zipfile.BadZipFile) as error:
        print('无法读取安装包中的聊天配置', type(error).__name__)
        return 2
    rows = []
    for i in range(1, args.rounds + 1):
        row = probe(chat, url, i)
        rows.append(row)
        print(json.dumps(row), flush=True)
    passed = sum(row['ok'] for row in rows)
    print(f'收到完整回复 {passed}/{len(rows)}')
    if args.output:
        with args.output.open('x', encoding='utf8') as f:
            json.dump(dict(apkSha256=digest, model=chat['model'], rows=rows), f, indent=2)
    return 0 if passed == len(rows) else 1


if __name__ == '__main__':
    sys.exit(main())
