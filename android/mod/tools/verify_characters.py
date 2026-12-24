"""Observe original native callbacks and local character history isolation."""
import datetime,json,re,time,sys
from pathlib import Path
import verify_runtime as v
ROOT=Path(__file__).resolve().parents[1]
def choose(name):
    v.click('selfuse-character')
    for n in v.dump().iter('node'):
        if n.get('text')==name:
            x1,y1,x2,y2=map(int,re.findall(r'\d+',n.get('bounds')));v.adb('shell','input','tap',(x1+x2)//2,(y1+y2)//2);return
    raise RuntimeError('Character option absent')
def wait_character(name):
    end=time.monotonic()+45
    while time.monotonic()<end:
        status=v.node('selfuse-engine').get('text','')
        if status=='角色已载入：'+name:return {'name':name,'loaded_callback_observed':True}
        if '失败' in status or '错误' in status:return {'name':name,'loaded_callback_observed':False,'status':status}
        time.sleep(1)
    return {'name':name,'loaded_callback_observed':False,'status':'timeout'}
def main():
    out=ROOT/'evidence'/datetime.datetime.now().strftime('characters-%Y%m%d-%H%M%S');out.mkdir(parents=True)
    count=len(v.stored());rows=[]
    choose('Nixie');rows.append(wait_character('Nixie'))
    isolated=not v.node('selfuse-chat').get('text','').strip()
    v.adb('shell','screencap','-p','/sdcard/selfuse-character.png');v.adb('pull','/sdcard/selfuse-character.png',out/'Nixie.png')
    choose('Yuki');rows.append(wait_character('Yuki'));restored=len(v.stored())==count
    v.adb('shell','screencap','-p','/sdcard/selfuse-character.png');v.adb('pull','/sdcard/selfuse-character.png',out/'Yuki.png')
    result={'characters':rows,'history_isolated':isolated,'yuki_history_restored':restored,'other_six_characters':'not runtime verified'}
    (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'evidence':str(out),**result},ensure_ascii=False))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
