"""Summarize the authorized comparison from the retained LDPlayer receipts."""
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import statistics

from bench_android_voice_latency import ROOT, score

EVIDENCE = ROOT/'evidence/latency-optimization-697476'


def timings(values):
    values = sorted(values)
    if not values:
        return {}
    return dict(median=statistics.median(values),p90=values[math.ceil(.9*len(values))-1],
                p95=values[math.ceil(.95*len(values))-1],max=values[-1])


def summarize(windows):
    rows = [r for w in windows for r in w['rows']]
    events = [r.get('msFromCommit',{}) for r in rows]
    voice = [r['endToAudibleMs'] for r in rows if r.get('endToAudibleMs',0)>0]
    model = [e['model_first_content_wire']-e['model_request_body_sent'] for e in events
             if 'model_first_content_wire' in e and 'model_request_body_sent' in e]
    first_pcm = [e['tts_first_pcm']-e['model_first_content_wire'] for e in events
                 if 'tts_first_pcm' in e and 'model_first_content_wire' in e]
    return dict(utterances=len(rows),audible=len(voice),endToAudibleMs=timings(voice),
                modelToContentMs=timings(model),contentToPcmMs=timings(first_pcm),
                fullTranscript=sum(r.get('transcriptMatches') is True for r in rows),
                liveCaption=sum('caption_preview' in e for e in events),
                archivedOnce=sum(r.get('exactlyOnePair') is True and not r.get('archiveMarkedIncomplete') for r in rows),
                reasoningEvents=sum('model_first_reasoning' in e for e in events),
                rawUnderruns=sum(r.get('audioTrackUnderruns',0) for r in rows),
                pendingAtDrain=sum(r.get('nativeFramesPendingAtDrain',0) for r in rows),
                coldEntryMs=[w.get('entry',{}).get('launchToInteractiveMs') for w in windows],
                coverReleased=[w.get('entry',{}).get('coverReleasedReason') for w in windows],
                criteria=score(windows,len(windows),10,True))


def main():
    sources = {}
    def read(name):
        data=(EVIDENCE/name).read_bytes()
        sources[name]=hashlib.sha256(data).hexdigest()
        j=json.loads(data)
        assert j['isolatedUidsRemoved'] and not j.get('cleanupErrors')
        return j
    original = [read(f'ldplayer-dialogue-{s}697515.json') for s in ('','repeat-')]
    relay = [read(f'bailian-697515-{s}.json') for s in ('a','b')]
    direct = read('bailian-697516-direct.json')
    idle = read('bailian-697516-idle-entry.json')
    groups = {}
    for label,batches,token_cap in [('original',original,1024),('relay',relay,256),('direct',[direct],256)]:
        assert all(j['modelMaxTokens']==token_cap and j['modelTemperature']==.8 for j in batches)
        for j in batches:
            assert all(len(w['rows'])==10 for w in j['windows'])
            assert summarize(j['windows'])['criteria']==j['score']
        groups[label]=dict(batches=[summarize(j['windows']) for j in batches],
                           combined=summarize([w for j in batches for w in j['windows']]))
    with sqlite3.connect((EVIDENCE/'bailian-approved-20261203.sqlite').as_uri()+'?mode=ro',uri=True) as db:
        count,reserved=db.execute('SELECT count(*),sum(micros) FROM reservations').fetchone()
    assert count<=80 and reserved<=900000
    report=dict(groups=groups,requestsReserved=count,reservedMicroYuan=reserved,
                bothRelayBatchesPass=all(b['criteria']['automaticLatencyChecksPassed'] for b in groups['relay']['batches']),
                independentOfflineLaunches=[w.get('entry',{}) for w in idle['windows']],sourceSha256=sources)
    with (EVIDENCE/'bailian-comparison-summary-20261203.json').open('x',encoding='utf8') as f:
        json.dump(report,f,indent=2)


if __name__=='__main__':
    main()
