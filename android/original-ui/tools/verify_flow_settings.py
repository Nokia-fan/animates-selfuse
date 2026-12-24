from pathlib import Path
import datetime,json,xml.etree.ElementTree as ET
from verify_business_blackbox import adb,tree,nav,tap,textnode,enter
from verify_voice_blackbox import seek
R=Path(__file__).resolve().parents[1]
def main():
 b=json.loads((R/'build/latest.json').read_text());out=R/'evidence'/('speech-flow-settings-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();checks=[];result={'passed':False,'source_sha256':b['sha256'],'checks':checks,'actual_UI':True}
 def check(ok,name):checks.append({'name':name,'passed':bool(ok)});assert ok,name
 def show():nav(tree());tap(seek('text','语音 TTS / STT API'))
 def values():return [seek('content-desc',k).get('text') for k in ['voice-reserve-ms','voice-wait-ms']]
 def stored():
  xml=ET.fromstring(adb('exec-out','run-as','inc.animation.animate.selfuse.validation','cat','shared_prefs/selfuse_voice.xml'))
  raw=json.loads(next(n.text for n in xml if n.get('name')=='current'));return [raw['audioReserveMs'],raw['audioWaitMs']]
 try:
  show();check(values()==['1200','900'],'defaults_match_EXE_audio_reserve')
  tap(seek('content-desc','voice-flow-immediate'));check(values()==['0','0'],'immediate_preset_fills_fields');tap(textnode(tree(),'保存'));check(stored()==[0,0],'immediate_settings_persist');nav(tree())
  show();check(values()==['0','0'],'reopen_restores_immediate_settings');tap(seek('content-desc','voice-flow-natural'));check(values()==['1200','900'],'natural_preset_fills_fields');tap(textnode(tree(),'保存'));check(stored()==[1200,900],'natural_settings_persist');nav(tree())
  show();seek('content-desc','voice-reserve-ms');enter('4000','voice-reserve-ms');tap(textnode(tree(),'保存'));check(any(n.get('text')=='自有语音 API' for n in tree().iter('node')),'out_of_range_keeps_dialog_open');check(stored()==[1200,900],'invalid_input_does_not_overwrite_profile');tap(textnode(tree(),'取消'));nav(tree());result['passed']=True
 except Exception as e:result['error']=type(e).__name__+': '+str(e)[:200]
 finally:(out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')}),flush=True);assert result['passed']
if __name__=='__main__':main()
