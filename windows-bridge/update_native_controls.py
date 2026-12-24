from pathlib import Path
p = Path(__file__).parent / 'native-settings/local-settings.js'
s = p.read_text(encoding='utf-8')
s = s.replace("function check(id,", "function choose(id,label,options,value){const wrap=document.createElement('div');wrap.className='local-field';const lab=document.createElement('label');lab.textContent=label;const el=document.createElement('select');el.id=id;for(const [v,t]of options){const o=document.createElement('option');o.value=v;o.textContent=t;el.append(o)}el.value=value;wrap.append(lab,el);return wrap}\nfunction windowAction(action){if(!window.chrome?.webview)throw Error('需要原应用窗口');window.chrome.webview.postMessage({channel:'local-window-'+action,args:[]})}\nfunction check(id,")
needle = "c.append(check('stream','流式接收模型并分句生成声音',config.stream));"
s = s.replace(needle, needle + """
const key=()=>($('llm_api_base').value.trim().replace(/\\/$/,'')+'\\n'+$('llm_model').value.trim());
const rc=card();rc.append(choose('reasoning_protocol','思考协议（按接口地址和模型分别保存）',[['default','默认兼容：不发送思考参数'],['deepseek','DeepSeek Chat Completions'],['openai','OpenAI reasoning_effort 兼容模型']], 'default'),choose('reasoning_mode','思考开关',[['default','供应商默认'],['off','关闭'],['on','启用']], 'default'),choose('reasoning_effort','思考强度',[['default','供应商默认']], 'default'));
function efforts(value='default'){const el=$('reasoning_effort');el.replaceChildren();const values=$('reasoning_protocol').value==='deepseek'?['default','low','high','max']:['default','minimal','low','medium','high','xhigh'];for(const v of values){const o=document.createElement('option');o.value=v;o.textContent=v==='default'?'供应商默认':v;el.append(o)}el.value=values.includes(value)?value:'default'}
function loadProfile(){const p=config.reasoning_profiles?.[key()]||{protocol:'default',mode:'default',effort:'default'};$('reasoning_protocol').value=p.protocol;$('reasoning_mode').value=p.mode;efforts(p.effort)}
$('reasoning_protocol').onchange=()=>efforts();$('llm_model').addEventListener('change',loadProfile);$('llm_api_base').addEventListener('change',loadProfile);loadProfile();
const hint=document.createElement('p');hint.className='local-note';hint.textContent='兼容网关不一定支持上游所有参数。DeepSeek 使用 thinking.type；OpenAI 思考协议使用 reasoning_effort，关闭仅适用于支持 none 的模型。思考与最终正文共用输出预算；只思考不回答时请提高 Tokens 或关闭思考。';rc.append(hint);
""")
needle = "actions(tc,button('保存配置'"
s = s.replace(needle, """
for(const [prefix,label]of[['vision','视觉接口'],['stt','语音识别接口']]){const m=card();m.append(check(prefix+'_enabled','启用'+label+'（需要先填好接口）',config[prefix+'_enabled']));for(const[suffix,desc,type]of[['_api_base','API 基础地址','url'],['_api_key','密钥（留空保留）','password'],['_model','模型名称','text']])m.append(field(prefix+suffix,label+' · '+desc,type,config[prefix+suffix]??''));const hint=document.createElement('p');hint.className='local-note';hint.textContent=prefix==='vision'?'仅在启用后，将原相机/屏幕入口提交的帧随下一轮请求发给视觉接口；不自动打开摄像头。':'支持 /audio/transcriptions，按住说话结束后识别；未配置时请使用文字输入。连续语音模式尚未接通。';m.append(hint)}
""" + needle)
s = s.replace("data[id]=$(id).checked;config=await api('config',data);", "data[id]=$(id).checked;data.reasoning_profiles={...config.reasoning_profiles,[key()]:{protocol:$('reasoning_protocol').value,mode:$('reasoning_mode').value,effort:$('reasoning_effort').value}};for(const prefix of['vision','stt']){data[prefix+'_enabled']=$(prefix+'_enabled').checked;for(const suffix of['_api_base','_api_key','_model'])data[prefix+suffix]=$(prefix+suffix).value}config=await api('config',data);for(const prefix of['vision','stt'])$(prefix+'_api_key').value='';")
s = s.replace("s.last_turn.stage+'\\n模型首字", "s.last_turn.stage+'\\n提示：'+(s.last_turn.error||'无')+'\\n模型首字")
needle = "chrome.append(pane,nav)"
s = s.replace(needle, """chrome.append(pane,nav);const controls=chrome.querySelector('.flex.items-stretch.h-8');if(controls){const old=controls.querySelectorAll('button');if(old.length>=3){old[0].onclick=()=>windowAction('minimize');old[0].title='收起设置；右键角色→设置可重新打开';old[1].disabled=false;old[1].onclick=()=>{windowAction('maximize');chrome.classList.toggle('local-expanded')};old[1].title='最大化 / 还原'}}const sizes=document.createElement('div');sizes.className='local-window-tools';sizes.append(button('人物 −',()=>windowAction('character-smaller'),true),button('人物 ＋',()=>windowAction('character-larger'),true),button('收起人物',()=>windowAction('character-minimize'),true));chrome.append(sizes);window.animateHost?.on?.('local-window-result',message=>note(message));""")
p.write_text(s, encoding='utf-8')
print('Native controls and provider-specific configuration updated')
