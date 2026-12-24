"""Single real API request through installed release UI; record failures honestly."""
import datetime,json,re,time,sys
from pathlib import Path
import verify_runtime as v
def main():
    v.submit('Reply_only_with_RELEASE_API_OK');end=time.monotonic()+100;result={'passed':False,'synthetic_only':True}
    while time.monotonic()<end:
        status=v.node('selfuse-status').get('text','')
        if '文字回复完成' in status:result['passed']='RELEASE_API_OK' in v.node('selfuse-chat').get('text','');break
        error=re.search(r'HTTP (\d{3})',status)
        if error:result['http_status']=int(error.group(1));break
        if '鉴权失败' in status:result['http_status']=401;break
        time.sleep(1)
    out=Path(__file__).resolve().parents[1]/'evidence'/datetime.datetime.now().strftime('release-api-%Y%m%d-%H%M%S');out.mkdir()
    (out/'results.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    v.adb('shell','screencap','-p','/sdcard/selfuse-release.png');v.adb('pull','/sdcard/selfuse-release.png',out/'screen.png')
    print(json.dumps({'evidence':str(out),**result}))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
