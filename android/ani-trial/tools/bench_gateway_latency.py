"""Measure the configured model gateway without sending personal conversation data."""
import argparse
import http.client
import json
from pathlib import Path
import re
import time
from urllib.parse import urlsplit

from bench_voice_latency import WORK

FIXTURES = (
    '你好阿妮，你在忙什么？',
    '今天下雨了，陪我聊两句吧。',
    '我想散散步，你有什么想法？',
    '今晚吃什么好？说两个简单的选择。',
)


def attempt(base, key, model, prompt, max_tokens, warm_head, thinking_profile, *, system=None, on_delta=None, history=(), temperature=None, include_usage=False):
    target = urlsplit(base.rstrip('/'))
    if (target.scheme != 'https' or not target.hostname or target.username or target.password
            or target.query or target.fragment):
        raise ValueError('Expected a configured HTTPS gateway without credentials in the URL')
    use_responses = thinking_profile == 'responses'
    path = target.path.removesuffix('/chat/completions')+('/responses' if use_responses else '/chat/completions')
    if system is None:
        system = '你是阿妮。像朋友当面说话，用自然短句，第一句先回应对方。'
    messages = [*history, {'role':'user','content':prompt}]
    if use_responses:
        body = {'model': model, 'instructions': system, 'input': messages,
                'stream': True, 'store': False, 'max_output_tokens': max_tokens, 'reasoning': {'effort':'none'}}
    else:
        body = {'model': model, 'messages': [{'role':'system','content':system},*messages],
                'stream': True, 'max_tokens': max_tokens}
        if temperature is not None:
            body['temperature'] = temperature
        if include_usage:
            body['stream_options'] = {'include_usage': True}
    if thinking_profile in ('deepseek','both'):
        body['thinking'] = {'type': 'disabled'}
    if thinking_profile in ('effort','both'):
        body['reasoning_effort'] = 'none'
    if thinking_profile == 'low':
        body['reasoning_effort'] = 'low'
    if thinking_profile == 'enable_thinking':
        body['enable_thinking'] = False
    if thinking_profile == 'template':
        body['chat_template_kwargs'] = {'thinking': False, 'enable_thinking': False}
    started = time.perf_counter()
    elapsed = lambda: round((time.perf_counter()-started)*1000)
    connection = http.client.HTTPSConnection(target.hostname, target.port, timeout=16)
    row = {'connectMs': None, 'headersMs': None, 'firstTextMs': None, 'doneMs': None,
           'finishReason': None, 'httpStatus': None, 'failure': None, 'reasoningChars': 0,
           'firstReasoningMs': None, 'reasoningTokens': None, 'reasoningItemSeen': False,
           'headStatus': None, 'headFinishedMs': None, 'headReusedSocket': False, 'postStartedMs': None}
    try:
        connection.connect()
        row['connectMs'] = elapsed()
        if warm_head:
            socket = connection.sock
            connection.request('HEAD', path, headers={'Authorization': 'Bearer '+key})
            probe = connection.getresponse()
            row['headStatus'] = probe.status
            probe.read()
            row['headFinishedMs'] = elapsed()
            row['headReusedSocket'] = connection.sock is socket
        row['postStartedMs'] = elapsed()
        connection.request('POST', path, body=json.dumps(body).encode('utf8'), headers={
            'Content-Type': 'application/json', 'Authorization': 'Bearer '+key,
            'Accept': 'text/event-stream', 'Accept-Encoding': 'identity'})
        response = connection.getresponse()
        row['httpStatus'], row['headersMs'] = response.status, elapsed()
        if response.status != 200 or 'text/event-stream' not in (response.getheader('Content-Type') or ''):
            row['failure'] = 'unexpected_http_response'
            return row
        event = []
        for _ in range(4000):
            line = response.readline(262145)
            if not line:
                break
            if len(line) > 262144:
                raise ValueError('Oversized gateway event')
            if line.startswith(b'data:'):
                event.append(line[5:].strip())
            elif not line.strip() and event:
                payload = b'\n'.join(event)
                event.clear()
                if payload == b'[DONE]':
                    row['doneMs'] = elapsed()
                    break
                decoded = json.loads(payload)
                if include_usage and isinstance(decoded.get('usage'), dict):
                    usage=decoded['usage']
                    details=usage.get('prompt_tokens_details')
                    details=details if isinstance(details,dict) else {}
                    for field,value in (
                        ('promptTokens',usage.get('prompt_tokens')),
                        ('promptCacheHitTokens',usage.get('prompt_cache_hit_tokens',details.get('cached_tokens'))),
                        ('promptCacheMissTokens',usage.get('prompt_cache_miss_tokens')),
                    ):
                        if type(value) is int and value>=0:row[field]=value
                returned_model = decoded.get('model')
                if isinstance(returned_model,str) and re.fullmatch(r'[-A-Za-z0-9_.:/]{1,100}',returned_model):
                    row.setdefault('responseModel',returned_model)
                if use_responses:
                    record_response_event(decoded,row,elapsed())
                    if row['doneMs'] is not None:
                        break
                    continue
                choices = decoded.get('choices') or []
                if choices:
                    delta = choices[0].get('delta') or {}
                    content = delta.get('content')
                    reasoning = delta.get('reasoning_content')
                    if isinstance(reasoning,str):
                        row['reasoningChars'] += len(reasoning)
                        if reasoning and row['firstReasoningMs'] is None:
                            row['firstReasoningMs'] = elapsed()
                    if row['firstTextMs'] is None and isinstance(content,str) and content.strip():
                        row['firstTextMs'] = elapsed()
                    if on_delta is not None and isinstance(content,str) and content:
                        on_delta(content,elapsed())
                    finish = choices[0].get('finish_reason')
                    if finish in ('stop', 'length', 'content_filter'):
                        row['finishReason'] = finish
        if use_responses and row['finishReason'] != 'response.completed':
            row['failure'] = 'response_not_completed'
        elif row['firstTextMs'] is None:
            row['failure'] = 'no_visible_text'
        elif row['doneMs'] is None and row['finishReason'] is None:
            row['failure'] = 'sse_not_complete'
    except (OSError, ValueError, http.client.HTTPException) as error:
        row['failure'] = type(error).__name__
    finally:
        connection.close()
    return row


def record_response_event(event, row, now_ms):
    kind = event.get('type')
    if kind == 'response.output_text.delta' and row['firstTextMs'] is None:
        delta = event.get('delta')
        if isinstance(delta,str) and delta.strip():
            row['firstTextMs'] = now_ms
    if kind == 'response.output_item.added' and (event.get('item') or {}).get('type') == 'reasoning':
        row['reasoningItemSeen'] = True
        if row['firstReasoningMs'] is None:
            row['firstReasoningMs'] = now_ms
    if kind in ('response.completed','response.incomplete','response.failed'):
        final = event.get('response') or {}
        row['finishReason'] = kind
        row['doneMs'] = now_ms
        row['reasoningTokens'] = (((final.get('usage') or {}).get('output_tokens_details')) or {}).get('reasoning_tokens')
        row['reasoningItemSeen'] |= any(item.get('type') == 'reasoning' for item in (final.get('output') or []))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--windows', type=int, default=3)
    parser.add_argument('--gap', type=int, default=45)
    parser.add_argument('--max-tokens', type=int, default=128)
    variant = parser.add_mutually_exclusive_group()
    variant.add_argument('--paired-head', action='store_true')
    variant.add_argument('--thinking-ab', action='store_true')
    variant.add_argument('--responses-ab', action='store_true')
    variant.add_argument('--native-thinking-ab', action='store_true')
    args = parser.parse_args()
    if (args.output.exists() or not 1 <= args.windows <= 6 or not 0 <= args.gap <= 1800
            or not 32 <= args.max_tokens <= 1024):
        parser.error('Choose a new output and valid sampling bounds')
    config = json.loads((WORK/'bridge_config.json').read_text('utf-8-sig'))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = {'scope': 'Windows fixed short text, separate DNS/TCP/TLS timing, no user messages',
              'model': config['llm_model'], 'windows': args.windows, 'gapSeconds': args.gap,
              'maxTokens': args.max_tokens, 'pairedHead': args.paired_head, 'thinkingAb': args.thinking_ab,
              'responsesAb': args.responses_ab, 'nativeThinkingAb': args.native_thinking_ab, 'rows': []}
    for window in range(1,args.windows+1):
        if args.thinking_ab or args.native_thinking_ab:
            profiles = ('deepseek','effort','both') if args.thinking_ab else ('deepseek','enable_thinking','template')
            cases = [(prompt, profiles[(window+item+index)%3])
                     for item,prompt in enumerate(FIXTURES[:2]) for index in range(3)]
        elif args.responses_ab:
            profiles = ('deepseek','responses')
            cases = [(prompt,profiles[(window+item+index)%2])
                     for item,prompt in enumerate(FIXTURES[:2]) for index in range(2)]
        else:
            prompts = [prompt for prompt in FIXTURES[:2] for _ in range(2)] if args.paired_head else FIXTURES
            cases = [(prompt,'deepseek') for prompt in prompts]
        for turn, (prompt, profile) in enumerate(cases,1):
            warm_head = args.paired_head and (window+turn+(turn-1)//2)%2 != 0
            row = attempt(config['llm_api_base'],config['llm_api_key'],config['llm_model'],prompt,args.max_tokens,warm_head,profile)
            row.update(window=window,turn=turn,warmHead=warm_head,thinkingProfile=profile)
            result['rows'].append(row)
            args.output.write_text(json.dumps(result,indent=2)+'\n','utf8')
            print(json.dumps(row),flush=True)
        if window < args.windows:
            time.sleep(args.gap)


if __name__ == '__main__':
    main()
