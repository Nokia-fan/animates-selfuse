"""Deterministic identical-stream replay; all timing beyond ready is simulated."""
import datetime
import argparse
import importlib.util
import json
from pathlib import Path
import re
import statistics
import time
from conversation_text import plain_text
from speech_buffer import SpeechBuffer
from speech_words import warmup,safe_boundary

WORK=Path(__file__).resolve().parent
CORPUS=[('short_clause','我觉得，我们可以先看今天的天气，再决定是否去散步。',['天气','散步']),
    ('greeting','好的。我们先看看今天的天气，再决定是否出去走走。',['天气','出去']),
    ('burst','你好呀。今天的天气不错。我们可以出去散步。',['天气','散步']),
    ('weather_cut','补充说明'*19+'今天的天气不错我们可以先去附近的公园散步再决定下一步的安排。',['天气','公园','散步']),
    ('unit_cut','补充说明'*18+'延迟为1200毫秒然后继续输出原有内容而不是切断单位。',['1200毫秒']),
    ('ascii_cut','参数说明'*18+'response.audio.delta 是音频事件名称请保留完整的参数名称。',['response.audio.delta']),
    ('unpunctuated','这是一段没有标点的连续说明我们需要保留完整词语同时避免等到全部内容生成以后才开始朗读所以需要一小段预读窗口来判断当前位置是不是适合发声的边界',['完整','词语','预读','窗口','边界']),
    ('markup','这里有**重要的提醒**，可以查看[具体说明](https://example.com/doc)以后再继续今天的天气话题。',['天气'])]
POLICIES={'baseline':('legacy',.45,0),'fixed_delay':('legacy',1.0,0),'word_lookahead':('words',.45,0),'hybrid':('hybrid',.9,1200)}


def replay(buffer,text,rate,stall,burst=False):
    at=.2;last=0;segments=[]
    packets=[text] if burst else list(text)
    for i,packet in enumerate(packets):
        if i==4:at+=stall
        while last+.45<at:
            last+=.45
            segments.extend({'ready':round(last,5),'text':p} for p in buffer.feed('',expired=True))
        segments.extend({'ready':round(at,5),'text':p} for p in buffer.feed(packet))
        last=at;at+=1/rate
    segments.extend({'ready':round(last+.01,5),'text':p} for p in buffer.feed('',final=True))
    assert re.sub(r'\s','',text)==re.sub(r'\s','',''.join(p['text'] for p in segments))
    return segments


def simulation(segments,wait,reserve):
    # Illustrative serial synthesis model, calibrated only approximately from
    # the real fixed clips. Not a billing, speaker or real LLM measurement.
    ready=[];clock=0
    for segment in segments:
        n=len(plain_text(segment['text'],speech=True))
        if not n:continue
        clock=max(clock,segment['ready'])+.60+.018*n
        ready.append((clock,n/5+.20))
    first=ready[0][0];start=min(first+wait,ready[-1][0])
    if reserve:
        accumulated=0
        for at,duration in ready:
            accumulated+=duration*1000
            if accumulated>=reserve:start=min(start,at);break
    playing=start;gaps=[]
    for at,duration in ready:
        gap=max(0,at-playing)
        if gap>.04:gaps.append(gap)
        playing=max(playing,at)+duration
    return {'first_audio_ms':round(start*1000),'gap_ms':round(sum(gaps)*1000),'max_gap_ms':round(max(gaps,default=0)*1000),
        'tts_segments':len(ready),'tiny_segments':sum(len(plain_text(s['text'],speech=True))<=6 for s in segments)}


def main():
    warmup()
    parser=argparse.ArgumentParser();parser.add_argument('--baseline',type=Path);args=parser.parse_args()
    source=args.baseline or Path((WORK/'native_runtime/speech-flow-backup-path.txt').read_text(encoding='utf-8'))/'speech_buffer.py'
    spec=importlib.util.spec_from_file_location('baseline_speech_buffer',source);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    rows=[]
    for name,text,terms in CORPUS:
        spans=[m.span() for term in terms for m in re.finditer(re.escape(term),text)]
        for rate in (10,30,80):
            for stall in (0,.65,1.8):
                expected=replay(module.SpeechBuffer(14,50),text,rate,stall,name=='burst')
                for policy,(mode,wait,reserve) in POLICIES.items():
                    segments=replay(SpeechBuffer(14,50,mode),text,rate,stall,name=='burst')
                    if mode=='legacy':assert segments==expected
                    offset=0;cuts=0
                    for segment in segments[:-1]:
                        offset+=len(segment['text'])
                        # Whitespace is absent in the annotated boundary cases.
                        cuts+=sum(a<offset<b for a,b in spans)
                    row={'case':name,'rate':rate,'stall_ms':round(stall*1000),'policy':policy,'word_cuts':cuts,
                        'segments':segments,**simulation(segments,wait,reserve)}
                    rows.append(row)
    summary={}
    for policy in POLICIES:
        sample=[r for r in rows if r['policy']==policy]
        summary[policy]={'cases':len(sample),'word_cuts':sum(r['word_cuts'] for r in sample),
            'mean_first_audio_ms':round(statistics.mean(r['first_audio_ms'] for r in sample)),
            'mean_gap_ms':round(statistics.mean(r['gap_ms'] for r in sample)),
            'max_gap_ms':max(r['max_gap_ms'] for r in sample),'tts_segments':sum(r['tts_segments'] for r in sample),
            'tiny_segments':sum(r['tiny_segments'] for r in sample)}
    started=time.perf_counter()
    for _ in range(1000):safe_boundary(CORPUS[3][1],80)
    result={'scope':'72 fixed stream cases per algorithm; exact original baseline parity; serial synth/play timing simulation, not real LLM/audio listening',
        'summary':summary,'local_boundary_mean_ms':round((time.perf_counter()-started),3),
        'text_integrity_all_cases':True,'old_baseline_all_cases_equal':True,'rows':rows}
    stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
    folder=WORK/('speech-planner-experiment-'+stamp);folder.mkdir()
    (folder/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (WORK/'native_runtime/speech-planner-experiment-path.txt').write_text(str(folder),encoding='utf-8')
    print(json.dumps({'folder':str(folder),**{k:v for k,v in result.items() if k!='rows'}},ensure_ascii=False))


if __name__=='__main__':main()
