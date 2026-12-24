"""Replay fixed PCM through the current Java clients. Host results never qualify a release."""
import argparse
import array
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import wave

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT.parent
TOOLS = WORK / 'android_toolchain'


def convert(source, target):
    with wave.open(str(source), 'rb') as wav:
        if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) != (1, 2, 24000):
            raise ValueError('Expected a mono 24 kHz PCM16 WAV fixture')
        samples = array.array('h', wav.readframes(wav.getnframes()))
    converted = array.array('h', (samples[i * 3 // 2] for i in range(len(samples)*2//3)))
    active = [i for i in range(0, len(converted), 320)
              if sum(s*s for s in converted[i:i+320]) > 320*200**2]
    if not active:
        raise ValueError('No audible input in fixture')
    last = active[-1] + 320
    voiced = converted[:last].tobytes()
    target.write_bytes(voiced.ljust(last*2, b'\0') + bytes(25*640))
    return last // 16


def configurations():
    cfg = json.loads((WORK/'bridge_config.json').read_text('utf-8-sig'))
    voice = cfg['tts_voice_profiles']['ani']['default']
    return {
        'chat': {'base': cfg['llm_api_base'], 'model': cfg['llm_model'], 'key': cfg['llm_api_key'],
                 'protocol': 'deepseek', 'mode': 'off', 'stream': True, 'maxTokens': 256},
        'stt': {'base': 'wss://dashscope.aliyuncs.com/api-ws/v1/realtime',
                'model': 'qwen3-asr-flash-realtime', 'key': cfg.get('stt_api_key') or cfg['tts_api_key']},
        'tts': {'base': 'wss://dashscope.aliyuncs.com/api-ws/v1/inference', 'key': cfg['tts_api_key'],
                **{name: voice[name] for name in ('model', 'voice', 'pitch', 'rate')}},
    }


def run(args):
    record = json.loads(args.record.read_text('utf8'))
    classes = Path(record['apk']).parent/'classes'
    for relative, digest in record['engine_sources_sha256'].items():
        if hashlib.sha256((ROOT/relative).read_bytes()).hexdigest() != digest:
            raise ValueError('Current engine source differs from compiled release base')
    cp = [WORK/'download_cache/ani-protocol-check/json-20240303.jar',
          *sorted((ROOT/'dependencies').glob('*.jar')), classes,
          TOOLS/'sdk/platforms/android-36/android.jar']
    if not all(p.exists() for p in cp):
        raise FileNotFoundError('Host benchmark requires the existing Android and JSON test libraries')
    jdk = TOOLS/'jdk/bin'
    fixtures = [ROOT/'resources/ani-base.wav',
                ROOT/'evidence/duplex-prosody-697475/朗读标点.wav']
    args.output.parent.mkdir(parents=True, exist_ok=True)
    tts_only = args.tts_clauses or args.tts_short_sentences
    scope = ('host CosyVoice short, complete first-sentence dispatch and PCM; no AudioTrack' if args.tts_short_sentences
             else 'host CosyVoice first-clause dispatch and PCM; no AudioTrack' if args.tts_clauses
             else 'host Java production clients and PCM reserve; neither native inference nor AudioTrack')
    result = {'scope': scope,
              'version': record['version_code'], 'baseSha256': record['sha256'], 'rows': [],
              'expectedTurns': args.windows*args.turns, 'gapSeconds': args.gap, 'prepareMs': args.prepare_ms,
              'paired': args.paired,'modelHeadAb': args.model_head_ab}
    config = configurations()
    with tempfile.TemporaryDirectory(dir=WORK/'download_tmp', prefix='voice-bench-') as scratch:
        scratch = Path(scratch)
        pcm_args = []
        if not tts_only:
            for index, source in enumerate(fixtures):
                target = scratch/f'fixture-{index}.pcm'
                end = convert(source, target)
                pcm_args.extend((str(target), str(end)))
        log = scratch/'Log.java'
        log.write_text('package android.util; public class Log { public static int i(String t,String s){return 0;} }', 'utf8')
        base = scratch/'Base64.java'
        base.write_text('''package android.util; public class Base64 {
            public static final int DEFAULT=0, NO_WRAP=2;
            public static byte[] decode(String s,int flags){return java.util.Base64.getDecoder().decode(s);}
            public static String encodeToString(byte[] b,int flags){return java.util.Base64.getEncoder().encodeToString(b);}
        }''', 'utf8')
        entry = 'VoiceClauseLatency' if tts_only else 'VoiceLatencyBench'
        subprocess.run([jdk/'javac.exe', '-encoding','UTF-8', '-cp', os.pathsep.join(map(str, cp)),
                        '-d', scratch, log, base, ROOT/'tests'/f'{entry}.java'], check=True)
        command = [jdk/'java.exe', '-cp', os.pathsep.join(map(str, [scratch,*cp])), entry,
                   str(args.windows), str(args.turns), str(args.gap)]
        if args.tts_short_sentences:
            command.append('short-sentence')
        elif not tts_only:
            command.extend((*pcm_args, str(args.prepare_ms), str(args.paired), str(args.model_head_ab)))
        with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                              text=True, encoding='utf8') as process:
            process.stdin.write(json.dumps(config)+'\n')
            process.stdin.close()
            for line in process.stdout:
                row = json.loads(line)
                result['rows'].append(row)
                args.output.write_text(json.dumps(result, indent=2)+'\n', 'utf8')
                print(json.dumps(row), flush=True)
            result['complete'] = process.wait() == 0 and len(result['rows']) == result['expectedTurns']
    args.output.write_text(json.dumps(result, indent=2)+'\n', 'utf8')
    return 0 if result['complete'] else 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--windows', type=int, default=3)
    parser.add_argument('--turns', type=int, default=4)
    parser.add_argument('--gap', type=int, default=55)
    parser.add_argument('--record', type=Path, default=ROOT/'build/latest.json')
    parser.add_argument('--prepare-ms', type=int, default=0)
    parser.add_argument('--paired', action='store_true')
    parser.add_argument('--tts-clauses', action='store_true')
    parser.add_argument('--tts-short-sentences', action='store_true')
    parser.add_argument('--model-head-ab', action='store_true')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not 1 <= args.windows <= 12 or not 1 <= args.turns <= 20 or not 0 <= args.gap <= 1800 or not 0 <= args.prepare_ms <= 10000:
        parser.error('Invalid bounds for replay run')
    if args.output.exists(): parser.error('Choose a new evidence path')
    if args.paired and (args.prepare_ms == 0 or args.turns % 4 != 0):
        parser.error('Paired comparison needs a preparation interval and four turns per pair of clips')
    if args.tts_clauses and args.tts_short_sentences:
        parser.error('Choose one TTS phrase comparison')
    if (args.tts_clauses or args.tts_short_sentences) and (args.paired or args.model_head_ab or args.prepare_ms or args.turns % 4 != 0):
        parser.error('TTS clause comparison needs a multiple of four turns and no ASR preconnection options')
    if args.model_head_ab and (args.paired or args.turns % 4 != 0):
        parser.error('Model preconnection needs four-turn groups and a fixed ASR setup')
    raise SystemExit(run(args))
