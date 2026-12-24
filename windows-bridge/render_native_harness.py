"""Prepare an isolated offline layout fixture; it is not the running native app."""
from pathlib import Path
import json
from bridge_settings import DEFAULTS

root = Path(__file__).parent
folder = root / 'native_runtime/render'
folder.mkdir(parents=True, exist_ok=True)
css = (root / 'native-settings/local-settings.css').as_uri()
js = (root / 'native-settings/local-settings.js').as_uri()
config = {key: value for key, value in DEFAULTS.items() if key not in ('llm_api_key', 'tts_api_key')}
config.update(api_key_configured=False, tts_key_configured=False)
html = '''<!doctype html><html><head><meta charset="utf-8"><title>Native settings render fixture</title>
<style>:root{--color-bg-primary:#100d12;--color-label-primary:#fff;--color-label-secondary:#f1edf299;--color-lime:#d3ff34}body{margin:0;background:#2b2830;font-family:Segoe UI,Microsoft YaHei,sans-serif;color:#fff;display:flex;justify-content:center;padding-top:28px}#settings-chrome{position:relative;width:754px;height:600px;background:#100d12;border:1px solid #ffffff22;border-radius:24px;overflow:hidden}</style>
<link rel="stylesheet" href="__CSS__"></head><body><div id="settings-chrome"><div style="height:32px;text-align:right;padding-right:20px;color:#aaa">—　×</div><p style="padding:40px">原生设置区域</p></div>
<script>const fixtureConfig=__CONFIG__;window.animateHost={getCharacterId:async()=>"yuki_01",nativeApiFetch:async req=>({ok:true,status:200,body:JSON.stringify(req.path.includes('/prompts')?{prompts:[{name:'system',label:'全局系统提示词',content:'示例提示词',enabled:true}]}:req.path.includes('/entries/')?{entries:[],include_local_context:false}:fixtureConfig)})};</script>
<script src="__JS__"></script><script>window.AnimatesLocalSettings.activate(new URLSearchParams(location.search).get('tab')||'config').then(()=>document.documentElement.dataset.renderReady='true');</script></body></html>'''
html = html.replace('__CSS__', css).replace('__CONFIG__', json.dumps(config, ensure_ascii=False)).replace('__JS__', js)
(folder / 'fixture.html').write_text(html, encoding='utf-8')
print((folder / 'fixture.html').as_uri())
