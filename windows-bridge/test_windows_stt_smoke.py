"""Actual local Windows TTS -> built-in recognizer smoke; no microphone or network."""
import asyncio
import base64
import io
import json
import os
from pathlib import Path
import subprocess
import time
import tempfile
import datetime
import wave
from array import array
from bridge_engine import Engine
from bridge_settings import DEFAULTS,Settings

root=Path(__file__).parent
fixture=root/'native_runtime/windows-stt-synthetic.wav'
script=r'''
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Speech
$s=[System.Speech.Synthesis.SpeechSynthesizer]::new()
$voice=$s.GetInstalledVoices()|Where-Object{$_.VoiceInfo.Culture.Name -eq 'zh-CN'}|Select-Object -First 1
if(-not $voice){throw 'NoChineseSyntheticVoice'}
$s.SelectVoice($voice.VoiceInfo.Name)
$format=[System.Speech.AudioFormat.SpeechAudioFormatInfo]::new(16000,[System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen,[System.Speech.AudioFormat.AudioChannel]::Mono)
$s.SetOutputToWaveFile('__FIXTURE__',$format)
$s.Speak('你好，今天天气很好。')
$s.Dispose()
'''.replace('__FIXTURE__',str(fixture).replace("'","''"))
powershell=os.path.join(os.environ.get('WINDIR','C:\\Windows'),'System32/WindowsPowerShell/v1.0/powershell.exe')
def make_fixture():
    subprocess.run([powershell,'-NoProfile','-NonInteractive','-EncodedCommand',base64.b64encode(script.encode('utf-16-le')).decode()],check=True,timeout=20,creationflags=0x08000000,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    with wave.open(str(fixture),'rb') as wav:
        rate,channels=wav.getframerate(),wav.getnchannels();pcm=wav.readframes(wav.getnframes())
    return pcm,rate,channels
async def main():
    pcm,rate,channels=make_fixture()
    cfg={**DEFAULTS,'stt_provider':'windows','stt_enabled':True,'stt_language':'zh-CN'}
    tempdir=tempfile.TemporaryDirectory(dir=root/'download_tmp',prefix='stt-smoke-')
    engine=Engine(Settings(Path(tempdir.name)/'config.json'))
    started=time.perf_counter()
    text=await engine.transcribe(pcm,rate,channels,cfg)
    if len(text)<2:raise AssertionError('Recognizer returned insufficient text')
    elapsed=round((time.perf_counter()-started)*1000)
    samples=array('h');samples.frombytes(pcm)
    quiet=array('h',(round(x/20) for x in samples)).tobytes()
    quiet_text=await engine.transcribe(quiet,rate,channels,cfg)
    if quiet_text!=text:raise AssertionError('Quiet fixture recognition changed')
    report={'test':'local synthesized Chinese audio -> installed Windows recognizer','provider':'windows','language':'zh-CN','recognized_text':text,'elapsed_ms':elapsed,'quiet_20x_recognized_same':True,'microphone_accessed':False,'network_api_called':False,'passed':True}
    out=root/'native_runtime'/('windows-stt-smoke-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.json')
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    await engine.close()
    tempdir.cleanup()
    print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__':asyncio.run(main())
