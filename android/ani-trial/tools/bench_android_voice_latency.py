"""Measure Ani on a loopback/emulator ADB device only, using disposable app and test UIDs."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import statistics
import subprocess
import tempfile
import time
import zipfile

from bench_voice_latency import ROOT, WORK, TOOLS, configurations, convert

APP = 'inc.animation.animate.selfuse.anitrial.validation'
TEST = 'local.animates.latencyqa'
RUNNER = 'local.animates.trialqa.VoiceLatencyAndroid'


def timed_log(log):
    events = []
    for line in log.splitlines():
        stamp = re.match(r'\s*(\d+\.\d+)\s+', line)
        if stamp is not None:
            events.append((round(float(stamp.group(1))*1000), line))
    return events


def trace_entry(log, marker):
    events = timed_log(log)
    starts = [i for i, (_, line) in enumerate(events) if line.endswith(f'entry_start {marker}')]
    ends = [i for i, (_, line) in enumerate(events) if line.endswith(f'entry_ready {marker}')]
    if not starts or not ends or starts[-1]>=ends[-1]:
        return {}
    section = events[starts[-1]:ends[-1]+1]
    shown = next((stamp for stamp,line in section if line.endswith('cover_shown')),None)
    released = next(((stamp,line.split('cover_released=',1)[1])
                     for stamp,line in section if 'cover_released=' in line),None)
    entry = {'launchToInteractiveMs':section[-1][0]-section[0][0]}
    if shown is not None and released is not None:
        entry.update(coverVisibleMs=released[0]-shown,coverReleasedReason=released[1],
                     coverToInteractiveMs=section[-1][0]-released[0])
    engine_ready = next((stamp for stamp,line in section if line.endswith('SelfUseNative: 角色引擎已启动')),None)
    role_start = next((stamp for stamp,line in section if line.endswith('SelfUseNative: 正在载入角色：Ani')),None)
    role_loaded = next((stamp for stamp,line in section if line.endswith('SelfUseNative: 角色已载入：Ani')),None)
    if engine_ready is not None:
        entry['launchToEngineReadyMs']=engine_ready-section[0][0]
    if role_start is not None and role_loaded is not None:
        entry['aniRoleLoadMs']=role_loaded-role_start
    return entry


def trace_turns(log, window, rows):
    events = timed_log(log)
    for row in rows:
        marker = f'{window}:{row["turn"]}'
        starts = [i for i, (_, line) in enumerate(events) if line.endswith(f'turn_start {marker}')]
        ends = [i for i, (_, line) in enumerate(events) if line.endswith(f'turn_end {marker}')]
        if not starts or not ends or starts[-1] >= ends[-1]:
            row['traceMissing'] = True
            continue
        sequence = events[starts[-1]:ends[-1]+1]
        stages = ('asr_socket_open', 'asr_session_ready', 'asr_prepared_reused', 'asr_open_retry', 'caption_preview', 'asr_finish_sent',
                  'asr_question_finalize','asr_question_continued',
                  'asr_finish_sent_without_start', 'asr_finish_timeout', 'asr_final_item', 'asr_session_finished',
                  'asr_manual_commit_retry', 'asr_live_reconnect', 'model_empty_stream_retry', 'model_stream_closed_early', 'model_reasoning_only_limit',
                  'recognition_complete', 'model_transport_probe_failed', 'model_transport_probe_retry', 'model_pre_body_retry',
                  'model_turn_started', 'model_request_body_sent', 'model_first_reasoning',
                  'model_first_content_wire', 'model_first_text_transport_error',
                  'model_first_visible_text', 'model_turn_completed', 'model_incomplete_voice_archived',
                  'legacy_pending_voice_archived', 'tts_short_opening_sentence',
                  'tts_first_pcm', 'tts_slow_start_reserve', 'pcm_released', 'native_first_pcm_callback', 'scene_audio_sync_timeout',
                  'track_ready', 'track_started', f'first_audible_frame {marker}',
                  f'first_played_frame {marker}')
        marks = {s: next((stamp for stamp, line in sequence if line.endswith(s)), None) for s in stages}
        commit, tail = next(((stamp, re.search(r' tail_ms=(\d+)$',line))
                             for stamp, line in sequence if ' speech_committed' in line), (None,None))
        played = marks[stages[-1]]
        if commit is not None:
            if tail: row['endpointTailMs'] = int(tail.group(1))
            row['msFromCommit'] = {name: time-commit for name, time in marks.items() if time is not None}
            cut = next((int(match.group(1)) for _,line in sequence
                        if (match := re.search(r' leading_pcm_trimmed_frames=(\d+)$',line))),0)
            if cut:
                row['initialSilentFramesRemoved'] = cut
            supply = next((match for _,line in sequence if (match := re.search(
                r' native_input_frames=(\d+) prefill=(\d+)$',line))),None)
            if supply:
                row.update(nativeInputFramesAtStart=int(supply[1]),requestedPrefillFrames=int(supply[2]))
            retries = [stamp-commit for stamp, line in sequence if line.endswith('model_request_body_sent')]
            if len(retries)>1:
                row['modelRequestStartsMs'] = retries
            headers = [{'msFromCommit': stamp-commit, 'status': int(match.group(1))} for stamp, line in sequence
                       if (match := re.search(r' model_http_headers status=(\d{3})$',line))]
            if headers:
                row['modelResponseHeaders'] = headers
            deadlines = [{'msFromCommit': stamp-commit, 'phase': match.group(1)} for stamp, line in sequence
                         if (match := re.search(r' model_first_text_timeout phase=(no_signal|reasoning_only)$',line))]
            if deadlines:
                row['modelFirstTextTimeouts'] = deadlines
            transport_errors = [{'msFromCommit': stamp-commit, 'phase': match[1], 'timeout': match[2]=='true'}
                                for stamp, line in sequence if (match := re.search(
                                    r' model_voice_transport_error phase=(connection|body_write|response_headers|body_read) timeout=(true|false)$',line))]
            if transport_errors:
                row['modelVoiceTransportErrors'] = transport_errors
        if commit is not None and played is not None:
            if tail is not None:
                row['endToPlayedMs'] = played-commit+int(tail.group(1))
                audible = marks[f'first_audible_frame {marker}']
                if audible is not None:
                    row['endToAudibleMs'] = audible-commit+int(tail.group(1))
            else:
                row['endToPlayedLowerBoundMs'] = played-commit+500
        drains = [match for _,line in sequence
                  if (match := re.search(r' track_drained written=(\d+) played=(\d+) underruns=(\d+)$',line))]
        if len(drains) == 1:
            written,finished,raw_underruns = map(int,drains[0].groups())
            padding=sum(int(match.group(1)) for _,line in sequence
                        if (match:=re.search(r' track_tail_padding_frames=(\d+)$',line)))
            row['trackTailPaddingFrames']=padding
            row['trackTotalWrittenFrames']=written+padding
            if written>0 and finished>=written:
                observed=row.get('underrunEvents',[])
                raw_underruns=max(raw_underruns,row.get('audioTrackUnderruns',0))
                # Instrumentation can miss the final sample when the track is released.
                # Require a close pair of writer observations after all audio was written.
                tail_samples = [match for _,line in sequence if (match := re.search(
                    r' track_tail_sample previous=(\d+) count=(\d+) interval_us=(\d+) head=(\d+) count=(\d+)$',line))]
                if len(tail_samples)==1:
                    before,previous,interval,head,count=map(int,tail_samples[0].groups())
                    row['writerTailSample'] = dict(previousHead=before,previousCount=previous,
                                                   intervalUs=interval,head=head,count=count)
                    if (not observed and previous==0 and count==raw_underruns==1 and 0<interval<=4000
                        and 0<before<written==head==finished and written-before<=960):
                        observed=[dict(headFrames=head,delta=1,source='writer_tail')]
                        row['underrunEvents']=observed
                terminal=min(raw_underruns,sum(event.get('delta',0) for event in observed
                                               if event.get('headFrames',-1)>=written))
                unlocated=max(0,raw_underruns-sum(event.get('delta',0) for event in observed))
                row.update(trackWrittenFrames=written,trackFinalPlayedFrames=finished,
                           audioTrackUnderruns=raw_underruns,
                           speechUnderruns=max(0,raw_underruns-terminal-unlocated),
                           terminalUnderruns=terminal,unlocatedUnderruns=unlocated)


def score(windows, expected_windows=3, turns_per_window=10, require_audible=False):
    rows = [row for window in windows for row in window.get('rows', [])]
    metric = 'endToAudibleMs' if require_audible else 'endToPlayedMs'
    measured = sorted(row[metric] for row in rows if metric in row)
    targets = {'p50': (.50, 3500), 'p90': (.90, 5000), 'p95': (.95, 6000), 'max': (1.0, 8000)}
    scores = {name: measured[math.ceil(len(measured)*quantile)-1]
              for name, (quantile, _) in targets.items()} if measured else {}
    median_ms = statistics.median(measured) if measured else None
    invalid = sum(not (row.get('complete') and row.get('exactlyOnePair') and not row.get('archiveMarkedIncomplete')
                       and ('conversationSample' not in row or row.get('transcriptMatches') is True)
                       and row.get('transcriptMatches', True) is True
                       and row.get('speechUnderruns',row.get('audioTrackUnderruns')) == 0 and row.get(metric, 0) > 0
                       and row.get('unlocatedUnderruns',0)==0
                       and 'scene_audio_sync_timeout' not in row.get('msFromCommit', {})
                       and ('sceneInputFrames' not in row.get('nativePcmOnset', {}) or
                            row['nativePcmOnset']['sceneInputFrames'] == row['nativePcmOnset']['deliveredFrames']
                            == row.get('trackWrittenFrames'))
                       and row.get('trackWrittenFrames',0)>0
                       and row.get('trackFinalPlayedFrames',0)>=row.get('trackWrittenFrames',1)
                       and row.get('trackFinalPlayedFrames',0)<=row.get('trackTotalWrittenFrames',float('inf'))
                       and row.get('msFromCommit', {}).get('caption_preview') is not None)
                  for row in rows)
    passed = (len(rows) >= 30 and len(windows) >= 3 and len(windows)==expected_windows
              and invalid == 0 and len(rows) == len(measured)
              and all(len(window.get('rows',[]))==turns_per_window and not window.get('failure')
                      and window.get('initialChatRows')==0 for window in windows)
              and any(row.get('idleBeforeMs', 0) >= 60000 for row in rows)
              and median_ms <= targets['p50'][1]
              and all(scores[name] <= limit for name, (_, limit) in targets.items()))
    return {'attempts': len(rows), 'windows': len(windows), 'invalid': invalid,
            'startMetric': metric, 'measuredMs': scores, 'medianMs': median_ms,
            'automaticLatencyChecksPassed': passed}


def save_receipt(path, receipt):
    temporary=path.with_suffix(path.suffix+'.tmp')
    temporary.write_text(json.dumps(receipt,indent=2)+'\n','utf8')
    temporary.replace(path)


def run(args):
    if not re.fullmatch(r'(?:emulator-\d+|127\.0\.0\.1:\d+)', args.serial):
        raise ValueError('Only named emulator or loopback transport is allowed')
    validation = json.loads(args.record.read_text('utf8'))
    if validation['package'] != APP or not validation['debuggable'] or not validation['native_payload']:
        raise ValueError('The isolated native validation build is required')
    for kind in ('src_sha256','engine_sources_sha256'):
        for name,digest in validation[kind].items():
            if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != digest:
                raise ValueError('Validation build and current Java sources must match')
    if args.output.exists(): raise FileExistsError(args.output)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    tools = TOOLS/'sdk/platform-tools/adb.exe'
    jdk, bt = TOOLS/'jdk/bin', TOOLS/'sdk/build-tools/36.1.0'
    jar = TOOLS/'sdk/platforms/android-36/android.jar'
    private = WORK/'android_mod/private'
    provisions = ()
    if not (args.native_warm_probe or args.audio_gap_probe or args.pcm_prefix_probe or args.pcm_reserve_probe or args.entry_only_probe):
        config = configurations()
        if args.model_loopback_port:
            config['chat'].update(base=f'http://127.0.0.1:{args.model_loopback_port}', key='latency-qa-fixture')
        if args.model_max_tokens is not None:
            config['chat']['maxTokens']=args.model_max_tokens
        if args.model_temperature is not None:
            config['chat']['temperature']=args.model_temperature
        tts, stt = config['tts'], config['stt']
        if tts['key'] != stt['key']:
            raise ValueError('Current isolated provisioning supports a shared TTS/STT key')
        provision = {'provider': 'aliyun_bailian', 'api_key': tts['key'],
                     'tts': {k: tts[k] for k in ('base', 'model', 'voice')},
                     'stt': {k: stt[k] for k in ('base', 'model')}}
        provisions = (('selfuse-private.json',config['chat']),('speech-private.json',provision))

    def adb(*parts, data=None, timeout=45):
        try:
            process = subprocess.run([tools,'-s',args.serial,*map(str,parts)], input=data,
                                     capture_output=True, timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(f'ADB operation timed out: {parts[0]} ({timeout}s)') from exc
        if process.returncode:
            errors = re.findall(rb'\b(?:INSTALL|DELETE)_FAILED_[A-Z_]+\b', process.stdout+process.stderr)
            detail = errors[0].decode('ascii') if errors else f'exit {process.returncode}'
            raise RuntimeError(f'ADB operation failed: {parts[0]} ({detail})')
        return process.stdout

    def cli(*parts):
        subprocess.run(list(map(str,parts)), check=True, capture_output=True)

    def installed(package):
        found = adb('shell','pm','list','packages','--user','0',package).decode('utf8','replace').splitlines()
        return f'package:{package}' in found

    def verify_private_file(name, digest):
        received = adb('shell','run-as',APP,'sha256sum','files/'+name).split()
        if not received or received[0].decode('ascii') != digest:
            raise RuntimeError('Isolated device file failed byte verification: '+name)

    if adb('shell','getprop','sys.boot_completed').strip() != b'1':
        raise RuntimeError('Android guest boot is incomplete')
    if any(installed(name) for name in (APP,TEST)):
        raise RuntimeError('A matching app/test UID already exists; choose a fresh test instance')
    owned = []
    run_marker = str(time.time_ns())
    scope = ('LDPlayer independent cold native scene launches without cloud credentials' if args.entry_only_probe
             else 'LDPlayer native feeding-reserve comparison using fixed PCM and no cloud credentials' if args.pcm_reserve_probe
             else 'LDPlayer synthetic PCM through reply buffering, native inference and AudioTrack' if args.pcm_prefix_probe
             else 'LDPlayer timing and waveform prefix statistics for real native PCM' if args.onset_probe
             else 'LDPlayer verification of default and custom persona forwarding to a loopback model' if args.persona_probe
             else 'LDPlayer measured AudioTrack over an injected native PCM gap, no cloud credentials' if args.audio_gap_probe
             else 'LDPlayer simulated ASR callbacks during real A voice playback' if args.duplex_probe
             else 'LDPlayer native PCM callback, no recognition, model or TTS credentials' if args.native_warm_probe
             else 'LDPlayer, injected model SSE faults, real ASR and TTS, synthetic PCM' if args.model_loopback_port
             else 'LDPlayer, injected partial-only ASR service, real chat and TTS, synthetic PCM' if args.asr_loopback_port
             else 'LDPlayer, real release-equivalent app path, synthetic microphone PCM')
    receipt = {'scope': scope,
               'version': validation['version_code'], 'validationSha256': validation['sha256'],
               'installMode': args.install_mode,'expectedTurns':args.windows*args.turns,'windows': []}
    if provisions:
        receipt['modelMaxTokens']=config['chat']['maxTokens']
        receipt['modelTemperature']=config['chat'].get('temperature',0.8)
    if args.audio_reserve_ms is not None:
        receipt['audioReserveOverrideMs']=args.audio_reserve_ms
    with tempfile.TemporaryDirectory(dir=WORK/'download_tmp',prefix='ani-device-latency-') as stage:
        stage=Path(stage)
        try:
            classes=stage/'classes';classes.mkdir()
            dex=stage/'dex';dex.mkdir()
            cli(jdk/'javac.exe','-encoding','UTF-8','--release','11','-cp',
                os.pathsep.join(map(str,[jar,Path(validation['apk']).parent/'classes'])),
                '-d',classes,ROOT/'tests/VoiceLatencyAndroid.java')
            cli(jdk/'java.exe','-cp',bt/'lib/d8.jar','com.android.tools.r8.D8','--min-api','30','--lib',jar,
                '--output',dex,*classes.rglob('*.class'))
            manifest=stage/'AndroidManifest.xml'
            manifest.write_text(f'<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="{TEST}">'
                f'<uses-sdk android:minSdkVersion="30" android:targetSdkVersion="36"/><application/>'
                f'<instrumentation android:name="{RUNNER}" android:targetPackage="{APP}"/></manifest>','utf8')
            unsigned=stage/'qa-unsigned.apk'
            cli(bt/'aapt2.exe','link','-I',jar,'--manifest',manifest,'-o',unsigned)
            with zipfile.ZipFile(unsigned,'a') as target:target.write(dex/'classes.dex','classes.dex')
            qa=stage/'qa.apk'
            cli(jdk/'java.exe','-jar',bt/'lib/apksigner.jar','sign','--ks',private/'selfuse.p12',
                '--ks-pass','file:'+str(private/'signing-password.txt'),'--ks-key-alias','selfuse','--out',qa,unsigned)
            for package,apk in ((APP,validation['apk']),(TEST,qa)):
                owned.append(package)
                option='--streaming' if args.install_mode=='stream' else '--no-streaming'
                if b'Success' not in adb('install',option,apk,timeout=250):raise RuntimeError('APK install was not confirmed')
            app_path=adb('shell','pm','path',APP).decode().removeprefix('package:').strip()
            if adb('shell','sha256sum',app_path).decode().split()[0]!=validation['sha256']:
                raise RuntimeError('Installed validation APK differs from expected build')
            adb('shell','run-as',APP,'mkdir','-p','files')
            for name, payload in provisions:
                data = json.dumps(payload,ensure_ascii=True).encode('ascii')
                adb('exec-in','run-as',APP,'tee','files/'+name,data=data)
                verify_private_file(name, hashlib.sha256(data).hexdigest())
            receipt['audioFixtures'] = []
            fixtures = () if args.entry_only_probe else (
                ('latency-input.pcm',ROOT/'resources/ani-base.wav'),
                ('latency-alternate.pcm',ROOT/'evidence/duplex-prosody-697475/朗读标点.wav'))
            if args.conversation_probe:
                corpus = ROOT/'evidence/latency-optimization-697476/conversation-input'
                manifest = (corpus/'manifest.json').read_bytes()
                digest = hashlib.sha256(manifest).hexdigest()
                if digest != 'f69e019e6d858455386f10d5015f6959d61f3f1a9034c8aa2f8c59b03b275bd9':
                    raise ValueError('Expected the fixed eight-question synthetic corpus')
                receipt['conversationCorpusSha256'] = digest
                for index, sample in enumerate(json.loads(manifest)):
                    wav = corpus/f'spoken-{index}.wav'
                    if hashlib.sha256(wav.read_bytes()).hexdigest() != sample['sha256']:
                        raise ValueError('Unexpected synthetic conversation audio')
                    fixtures += ((f'spoken-{index}.pcm',wav),)
                adb('exec-in','run-as',APP,'tee','files/conversation.json',data=manifest)
                verify_private_file('conversation.json',digest)
            for name, wav in fixtures:
                pcm=stage/name;convert(wav,pcm)
                data = pcm.read_bytes()
                remote = f'/data/local/tmp/ani-latency-{run_marker}-{name}'
                try:
                    # Only public synthetic PCM uses remote staging. The ADB shell stdin can truncate binary data on Windows.
                    adb('push',pcm,remote)
                    adb('shell','run-as',APP,'cp',remote,'files/'+name)
                    verify_private_file(name, hashlib.sha256(data).hexdigest())
                finally:
                    adb('shell','rm','-f',remote)
                receipt['audioFixtures'].append({'name':name,'verifiedBytes':len(data)})
            for window in range(1,args.windows+1):
                adb('shell','am','force-stop',APP)
                marker=f'{run_marker}:{window}'
                raw=adb('shell','am','instrument','-w','-r','-e','turns',args.turns,'-e','window',marker,
                        '-e','conversation_position',4*((window-1)%3) if args.conversation_probe else -1,
                        '-e','idle',args.idle_seconds,'-e','asr_loopback_port',args.asr_loopback_port,
                        '-e','native_warm_probe',int(args.native_warm_probe),
                        '-e','native_warm_ms',','.join(map(str,args.native_warm_ms)),
                        '-e','duplex_probe',int(args.duplex_probe),'-e','audio_gap_probe',int(args.audio_gap_probe),
                        '-e','persona_probe',int(args.persona_probe),'-e','onset_probe',int(args.onset_probe),
                        '-e','pcm_prefix_probe',int(args.pcm_prefix_probe),
                        '-e','pcm_reserve_probe',int(args.pcm_reserve_probe),
                        '-e','entry_only_probe',int(args.entry_only_probe),
                        '-e','audio_reserve_ms',args.audio_reserve_ms if args.audio_reserve_ms is not None else -1,
                        '-e','legacy_pending_probe',int(args.legacy_pending_probe),TEST+'/'+RUNNER,
                        timeout=100+128*args.turns+args.idle_seconds).decode('utf8','replace')
                if f'INSTRUMENTATION_RESULT: bench_window={marker}' not in raw.splitlines():
                    raise RuntimeError('Device did not confirm the completed window')
                current=json.loads(adb('exec-out','run-as',APP,'cat','files/latency-results.json'))
                if current.get('traceWindow')!=marker:
                    raise RuntimeError('Device receipt belongs to a different window')
                log=adb('logcat','-d','-v','epoch','-s','AniLatencyQA','AniVoiceTiming','AniLiveMic','AniEntry','SelfUseNative').decode('utf8','replace')
                trace_turns(log,marker,current.get('rows',[]))
                current['entry']=trace_entry(log,marker)
                receipt['windows'].append(current)
                receipt['score']=score(receipt['windows'],args.windows,args.turns,
                                       require_audible=validation['version_code']>=697483)
                save_receipt(args.output,receipt)
                print(json.dumps({'window':window,'score':receipt['score']}),flush=True)
                if window<args.windows:time.sleep(args.gap)
        except RuntimeError as error:
            receipt['failure']=str(error)
            raise
        finally:
            cleanup_errors=[]
            for package in reversed(owned):
                try:
                    if installed(package):adb('uninstall',package,timeout=100)
                except RuntimeError as error:
                    cleanup_errors.append(str(error))
            try:
                receipt['isolatedUidsRemoved']=all(not installed(name) for name in (APP,TEST))
            except RuntimeError as error:
                cleanup_errors.append(str(error))
                receipt['isolatedUidsRemoved']=False
            if cleanup_errors:receipt['cleanupErrors']=cleanup_errors
            save_receipt(args.output,receipt)
    if not receipt['isolatedUidsRemoved']:
        return 3
    if args.windows>=3 and args.windows*args.turns>=30:
        return 0 if receipt['score']['automaticLatencyChecksPassed'] and receipt['isolatedUidsRemoved'] else 2
    return 0


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--serial',required=True)
    p.add_argument('--windows',type=int,default=3)
    p.add_argument('--turns',type=int,default=10)
    p.add_argument('--gap',type=int,default=60)
    p.add_argument('--idle-seconds',type=int,default=60)
    p.add_argument('--record',type=Path,default=ROOT/'build/validation-latest.json')
    p.add_argument('--install-mode',choices=('stream','push'),default='stream')
    p.add_argument('--asr-loopback-port',type=int,default=0)
    p.add_argument('--model-loopback-port',type=int,default=0)
    p.add_argument('--model-max-tokens',type=int)
    p.add_argument('--model-temperature',type=float)
    p.add_argument('--audio-reserve-ms',type=int)
    p.add_argument('--native-warm-probe',action='store_true')
    p.add_argument('--native-warm-ms',type=int,nargs='+',default=[360])
    p.add_argument('--duplex-probe',action='store_true')
    p.add_argument('--audio-gap-probe',action='store_true')
    p.add_argument('--persona-probe',action='store_true')
    p.add_argument('--onset-probe',action='store_true')
    p.add_argument('--conversation-probe',action='store_true')
    p.add_argument('--pcm-prefix-probe',action='store_true')
    p.add_argument('--pcm-reserve-probe',action='store_true')
    p.add_argument('--entry-only-probe',action='store_true')
    p.add_argument('--legacy-pending-probe',action='store_true')
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    if args.conversation_probe and (not args.onset_probe or args.turns!=10):
        p.error('Mixed conversation testing requires the audible probe and ten turns')
    if not 1<=args.windows<=6 or not 1<=args.turns<=20 or not 0<=args.gap<=1800 or not 0<=args.idle_seconds<=1800:
        p.error('Invalid run bounds')
    if args.asr_loopback_port and (args.windows!=1 or args.turns!=1 or not 1024<=args.asr_loopback_port<=65535):
        p.error('A loopback ASR fault fixture is limited to a single diagnostic turn')
    if args.model_loopback_port and (args.asr_loopback_port or args.windows!=1 or args.turns>4 or not 1024<=args.model_loopback_port<=65535):
        p.error('A loopback model fault fixture is limited to one diagnostic window with real ASR')
    if args.model_temperature is not None and (not 0<=args.model_temperature<=1 or args.model_max_tokens is None):
        p.error('Set a live model token limit and temperature between 0 and 1')
    if args.model_max_tokens is not None and (not 256<=args.model_max_tokens<=1024 or args.model_loopback_port
        or args.asr_loopback_port or args.native_warm_probe or args.audio_gap_probe or args.pcm_prefix_probe
        or args.pcm_reserve_probe or args.entry_only_probe):
        p.error('The token limit override is only for isolated live-route diagnostics')
    if args.audio_reserve_ms is not None and (not 0<=args.audio_reserve_ms<=700 or not args.onset_probe
        or args.entry_only_probe or args.pcm_prefix_probe or args.pcm_reserve_probe):
        p.error('The audio reserve override requires a real-route waveform diagnostic')
    if args.native_warm_probe and (args.asr_loopback_port or args.model_loopback_port or args.windows!=1 or args.turns!=1):
        p.error('The native callback diagnostic uses one window and provisions no cloud credentials')
    if len(args.native_warm_ms)>2 or any(not 250<=ms<=1250 for ms in args.native_warm_ms):
        p.error('Use one or two native test warm-up lengths from 250 to 1250 ms')
    if args.duplex_probe and (not args.model_loopback_port or args.windows!=1 or args.turns!=1):
        p.error('The duplex callback diagnostic requires one loopback model test window')
    if args.audio_gap_probe and (args.native_warm_probe or args.asr_loopback_port or args.model_loopback_port or args.windows!=1 or args.turns!=1):
        p.error('The initial PCM gap diagnostic uses one isolated window and provisions no cloud credentials')
    if args.persona_probe and (not args.model_loopback_port or args.duplex_probe or args.windows!=1 or args.turns!=2):
        p.error('The persona diagnostic uses exactly two rounds with a loopback model')
    if args.onset_probe and (args.asr_loopback_port or args.model_loopback_port or args.native_warm_probe
                             or args.audio_gap_probe or args.duplex_probe or args.persona_probe):
        p.error('The waveform onset diagnostic uses the complete live route')
    if args.pcm_prefix_probe and (args.native_warm_probe or args.audio_gap_probe or args.onset_probe
        or args.asr_loopback_port or args.model_loopback_port or args.windows!=1 or args.turns!=1):
        p.error('The PCM prefix diagnostic uses one isolated window and no cloud credentials')
    if args.pcm_reserve_probe and (args.pcm_prefix_probe or args.native_warm_probe or args.audio_gap_probe
        or args.onset_probe or args.asr_loopback_port or args.model_loopback_port or args.windows!=1 or args.turns!=1):
        p.error('The PCM reserve diagnostic uses one isolated window and no cloud credentials')
    if args.entry_only_probe and (args.pcm_prefix_probe or args.pcm_reserve_probe or args.native_warm_probe or args.audio_gap_probe
        or args.onset_probe or args.asr_loopback_port or args.model_loopback_port or args.duplex_probe or args.turns!=1):
        p.error('The entry-only diagnostic uses isolated scene launches and no cloud credentials')
    if args.legacy_pending_probe and (not args.model_loopback_port or args.duplex_probe or args.persona_probe
        or args.windows!=1 or args.turns!=1):
        p.error('The stored-pending diagnostic uses one isolated window and a loopback model')
    raise SystemExit(run(args))
